"""
live_feed.py - Real-time prices from Finnhub (one WebSocket connection).

Every trade/quote tick for XAUUSD (OANDA:XAU_USD) and BTCUSD (BINANCE:BTCUSDT)
is folded into a 1-minute candle and written to live_store about once a second.
The website reads those candles, so the last candle moves like on TradingView.

Started by worker.py in a background thread. Can also run alone:
    python live_feed.py

Needs FINNHUB_API_KEY in .env (free key from finnhub.io). The free plan allows
one connection per key: run only ONE feed per key (not on your laptop and on the
server at the same time).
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

FINNHUB_WS_URL = "wss://ws.finnhub.io?token={key}"
FLUSH_SECONDS = 1.0
SILENT_RECONNECT_SECONDS = 120   # no message at all for this long -> reconnect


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


async def _run_connection(key: str, builder: CandleBuilder, stop: threading.Event) -> None:
    by_live = {a.live: a.symbol for a in ASSETS.values()}
    url = FINNHUB_WS_URL.format(key=key)
    async with websockets.connect(url, open_timeout=15, ping_interval=20, ping_timeout=20) as ws:
        for live_symbol in by_live:
            await ws.send(json.dumps({"type": "subscribe", "symbol": live_symbol}))
        log.info("Connected to Finnhub, subscribed to %s", ", ".join(by_live))
        next_flush = time.monotonic() + FLUSH_SECONDS
        last_message = time.monotonic()
        while not stop.is_set():
            timeout = max(0.05, next_flush - time.monotonic())
            try:
                raw = await asyncio.wait_for(ws.recv(), timeout=timeout)
            except asyncio.TimeoutError:
                raw = None
            now = time.monotonic()
            if raw is not None:
                last_message = now
                msg = json.loads(raw)
                if msg.get("type") == "trade":
                    for tick in msg.get("data") or []:
                        symbol = by_live.get(tick.get("s"))
                        if symbol and tick.get("p") and tick.get("t"):
                            builder.add(symbol, float(tick["p"]), int(tick["t"]))
                elif msg.get("type") == "error":
                    log.warning("Finnhub error: %s", msg.get("msg"))
            if now >= next_flush:
                builder.flush()
                next_flush = now + FLUSH_SECONDS
            if now - last_message > SILENT_RECONNECT_SECONDS:
                raise ConnectionError("no messages from Finnhub, reconnecting")


async def run_feed(stop: threading.Event, store: LiveStore | None = None) -> None:
    key = config.FINNHUB_API_KEY
    if not key:
        log.warning("FINNHUB_API_KEY is not set in .env: real-time prices are off "
                    "(the chart uses delayed data instead).")
        return
    store = store or get_store()
    builder = CandleBuilder(store)
    for asset in ASSETS.values():
        try:
            builder.seed(asset.symbol)
        except Exception as exc:
            log.warning("Could not continue the last candle of %s: %s", asset.symbol, exc)
    delay, last_prune = 2.0, 0.0
    while not stop.is_set():
        if time.time() - last_prune > 3600:
            try:
                store.prune(config.LIVE_KEEP_DAYS)
            except Exception as exc:
                log.warning("Pruning old live candles failed: %s", exc)
            last_prune = time.time()
        started = time.monotonic()
        try:
            await _run_connection(key, builder, stop)
        except Exception as exc:
            builder.flush()
            if time.monotonic() - started > 60:
                delay = 2.0                       # it was working: retry quickly
            log.warning("Live feed disconnected (%s: %s); retrying in %.0f s",
                        type(exc).__name__, exc, delay)
            stop.wait(delay)
            delay = min(delay * 2, 60.0)
    builder.flush()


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
