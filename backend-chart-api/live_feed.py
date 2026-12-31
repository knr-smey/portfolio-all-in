"""
live_feed.py - Real-time prices, one WebSocket connection per source:

    Binance  BTCUSD  free public stream, no key needed
    Finnhub  XAUUSD  needs FINNHUB_API_KEY in .env (free key from finnhub.io)

Every trade is folded into a 1-minute candle and written to live_store a few
times a second. That also wakes up live_stream.py, which pushes the price to
the open charts, so the last candle moves like on TradingView.

Started by worker.py in a background thread. Can also run alone:
    python live_feed.py

Finnhub's free plan allows one connection per key: run only ONE feed per key
(not on your laptop and on the server at the same time). Binance has no such limit.
"""
import asyncio
import json
import logging
import threading
import time

import websockets

import config
from assets import ASSETS
from live_store import LiveStore, get_store

log = logging.getLogger("live_feed")

BINANCE_WS_URL = "wss://data-stream.binance.vision/stream?streams={streams}"   # market data only
FINNHUB_WS_URL = "wss://ws.finnhub.io?token={key}"
FLUSH_SECONDS = 0.25
HEARTBEAT_SECONDS = 10
SILENT_RECONNECT_SECONDS = 30    # Bitcoin trades every second on both: silence = broken connection


class CandleBuilder:
    """Folds ticks into 1-minute candles; remembers which candles changed."""

    def __init__(self, store: LiveStore):
        self.store = store
        self.bars: dict[str, dict[int, list]] = {}    # symbol -> {minute: [o, h, l, c, n]}
        self.dirty: dict[str, set[int]] = {}
        self.last: dict[str, tuple[float, int]] = {}  # symbol -> (price, tick_ms)

    def seed(self, symbol: str) -> None:
        """After a restart, continue the candle of the current minute instead of starting it over."""
        last = self.store.last(symbol)
        if last and last["t"] >= int(time.time()) // 60 * 60:
            self.bars.setdefault(symbol, {})[last["t"]] = [
                last["open"], last["high"], last["low"], last["close"], 0]

    def add(self, symbol: str, price: float, tick_ms: int) -> None:
        minute = tick_ms // 60000 * 60
        bars = self.bars.setdefault(symbol, {})
        bar = bars.get(minute)
        if bar is None:
            bars[minute] = [price, price, price, price, 1]
            for old in sorted(bars)[:-3]:                 # keep the last 3 minutes in memory
                del bars[old]
        else:
            bar[1] = max(bar[1], price)
            bar[2] = min(bar[2], price)
            bar[3] = price
            bar[4] += 1
        self.dirty.setdefault(symbol, set()).add(minute)
        if symbol not in self.last or tick_ms >= self.last[symbol][1]:
            self.last[symbol] = (price, tick_ms)

    def flush(self) -> None:
        for symbol, minutes in list(self.dirty.items()):
            if not minutes:
                continue
            bars = self.bars.get(symbol, {})
            rows = [(m, *bars[m]) for m in sorted(minutes) if m in bars]
            price, tick_ms = self.last[symbol]
            try:
                self.store.save(symbol, rows, price, tick_ms)
                minutes.clear()
            except Exception as exc:          # database busy: try again next flush
                log.warning("Could not save live candles for %s: %s", symbol, exc)


class BinanceSource:
    """Every asset with a Binance pair (Bitcoin)."""
    name = "Binance"

    def __init__(self):
        self.symbols = {a.binance: a.symbol for a in ASSETS.values() if a.binance}
        self.url = BINANCE_WS_URL.format(streams="/".join(f"{pair.lower()}@aggTrade" for pair in self.symbols))
        self.subscribe: list[dict] = []          # the address already says what we want

    def ticks(self, msg: dict) -> list[tuple[str, float, int]]:
        """(symbol, price, time in ms) of every trade in a message."""
        trade = msg.get("data") or {}
        symbol = self.symbols.get(trade.get("s"))
        if trade.get("e") != "aggTrade" or symbol is None:
            return []
        return [(symbol, float(trade["p"]), int(trade["T"]))]


class FinnhubSource:
    """The other assets (gold)."""
    name = "Finnhub"

    def __init__(self, key: str):
        self.symbols = {a.live: a.symbol for a in ASSETS.values() if not a.binance}
        self.url = FINNHUB_WS_URL.format(key=key)
        # Bitcoin too, only as a sign of life: gold is silent on weekends
        self.subscribe = [{"type": "subscribe", "symbol": a.live} for a in ASSETS.values()]

    def ticks(self, msg: dict) -> list[tuple[str, float, int]]:
        if msg.get("type") == "error":
            log.warning("Finnhub error: %s", msg.get("msg"))
        if msg.get("type") != "trade":
            return []
        return [(self.symbols[t["s"]], float(t["p"]), int(t["t"]))
                for t in msg.get("data") or []
                if t.get("s") in self.symbols and t.get("p") and t.get("t")]


def _heartbeat(source, store: LiveStore) -> None:
    try:
        store.heartbeat(list(source.symbols.values()))
    except Exception as exc:
        log.warning("Could not save the %s heartbeat: %s", source.name, exc)


async def _run_connection(source, builder: CandleBuilder, stop: threading.Event) -> None:
    async with websockets.connect(source.url, open_timeout=15, ping_interval=20, ping_timeout=20) as ws:
        for message in source.subscribe:
            await ws.send(json.dumps(message))
        log.info("Connected to %s for %s", source.name, ", ".join(source.symbols.values()))
        last_message = time.monotonic()
        next_flush = last_message + FLUSH_SECONDS
        next_heartbeat = 0.0
        while not stop.is_set():
            try:
                raw = await asyncio.wait_for(ws.recv(), timeout=max(0.01, next_flush - time.monotonic()))
            except asyncio.TimeoutError:
                raw = None
            now = time.monotonic()
            if raw is not None:
                last_message = now
                for tick in source.ticks(json.loads(raw)):
                    builder.add(*tick)
                if now >= next_heartbeat:
                    await asyncio.to_thread(_heartbeat, source, builder.store)
                    next_heartbeat = now + HEARTBEAT_SECONDS
            if now >= next_flush:
                await asyncio.to_thread(builder.flush)   # in a thread: a slow database must not stop the other source
                next_flush = time.monotonic() + FLUSH_SECONDS
            if now - last_message > SILENT_RECONNECT_SECONDS:
                raise ConnectionError("no messages, reconnecting")


async def _pause(stop: threading.Event, seconds: float) -> None:
    until = time.monotonic() + seconds
    while not stop.is_set() and time.monotonic() < until:
        await asyncio.sleep(0.5)


async def _run_source(source, stop: threading.Event, store: LiveStore) -> None:
    """Keeps one source connected until `stop`."""
    builder = CandleBuilder(store)
    for symbol in source.symbols.values():
        try:
            builder.seed(symbol)
        except Exception as exc:
            log.warning("Could not continue the last candle of %s: %s", symbol, exc)
    delay = 2.0
    while not stop.is_set():
        started = time.monotonic()
        try:
            await _run_connection(source, builder, stop)
        except Exception as exc:
            await asyncio.to_thread(builder.flush)
            if time.monotonic() - started > 60:
                delay = 2.0                       # it was working: retry quickly
            log.warning("%s disconnected (%s: %s); retrying in %.0f s",
                        source.name, type(exc).__name__, exc, delay)
            await _pause(stop, delay)
            delay = min(delay * 2, 60.0)
    builder.flush()


async def _prune(stop: threading.Event, store: LiveStore) -> None:
    while not stop.is_set():
        try:
            await asyncio.to_thread(store.prune, config.LIVE_KEEP_DAYS)
        except Exception as exc:
            log.warning("Pruning old live candles failed: %s", exc)
        await _pause(stop, 3600)


async def run_feed(stop: threading.Event, store: LiveStore | None = None) -> None:
    store = store or get_store()
    sources = [BinanceSource()]
    if config.FINNHUB_API_KEY:
        sources.append(FinnhubSource(config.FINNHUB_API_KEY))
    else:
        log.warning("FINNHUB_API_KEY is not set: Bitcoin is real time, gold uses delayed data.")
    await asyncio.gather(_prune(stop, store), *(_run_source(source, stop, store) for source in sources))


def start_in_thread(stop: threading.Event) -> threading.Thread:
    thread = threading.Thread(target=lambda: asyncio.run(run_feed(stop)),
                              name="live-feed", daemon=True)
    thread.start()
    return thread


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s  %(levelname)-7s [live_feed] %(message)s")
    stop_event = threading.Event()
    try:
        asyncio.run(run_feed(stop_event))
    except KeyboardInterrupt:
        stop_event.set()
