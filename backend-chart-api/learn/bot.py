"""
bot.py - The Trade Learn paper-trading bot. It never places a real order.

    python -m learn.bot                          run all the time
    python -m learn.bot --once                   one check, then stop
    python -m learn.bot --find-channel           show the id of your Telegram channel
    python -m learn.bot --test-message           send one test message to the channel
    python -m learn.bot --dry-run --replay 500   practise on the last 500 candles: messages
                                                 are printed, nothing is saved or sent
"""
import argparse
import logging
import os
import signal
import threading

import pandas as pd

from learn.adapters import load_candles
from learn.engine import add_signals, check_close, open_trade
from learn.hours import is_open, open_time
from learn.markets import Market, enabled_markets
from learn.messages import message, words
from learn.store import MemoryStore, Store
from learn.telegram import Telegram, Unknown

log = logging.getLogger("learn.bot")

HISTORY = 1000          # candles before the new ones, so the averages match the backtest
CHECK_SECONDS = 300
CLOSED_SECONDS = 3600   # while the market is closed


def process(market: Market, candles: pd.DataFrame, store) -> None:
    """Goes through every new closed candle, in order. Safe to run twice on the same candles."""
    df = add_signals(candles, market)
    with store.market_lock(market.id):
        done = store.progress(market.id)
        closed = df[df["closed"]]
        if closed.empty:
            return
        if done is None:    # first start: begin now, never add signals from the past
            store.start(market.id, closed.index[-1], float(closed["Close"].iloc[-1]))
            log.info("%s: tracking starts at %s", market.symbol, closed.index[-1])
            return
        if done < df.index[0]:
            raise RuntimeError(f"{market.symbol}: not enough history")
        for i in range(df.index.searchsorted(done, side="right"), len(df)):
            time, candle = df.index[i], df.iloc[i]
            if not candle["closed"]:
                break
            running = store.open_trade(market.id)
            if running:
                result = check_close(market, running[1], time, candle)
                if result:
                    store.add_result(running[0], result)
                    log.info("%s: closed by %s, %+.2f%%", market.symbol, result.outcome, result.return_pct)
                    running = None
            if running is None and candle["signal"]:
                if i + 1 >= len(df):    # the next candle has not opened yet (or the market is closed)
                    return              # so look at this candle again next time
                trade = open_trade(market, time, candle, df.index[i + 1], df["Open"].iloc[i + 1])
                if trade:
                    store.add_signal(trade, market.timeframe)
                    log.info("%s: opened at %.*f", market.symbol, market.decimals, trade.entry)
            store.save_progress(market.id, time, float(candle["Close"]))


def send_waiting(market: Market, store, send, now: pd.Timestamp | None = None, replay=False) -> None:
    now = now or pd.Timestamp.now(tz="UTC")
    blocked = set()     # don't send "closed" before its "opened"
    for signal_id, kind, trade, closed in store.waiting_messages(market.id):
        if signal_id in blocked or not store.claim_message(signal_id, kind):
            continue
        event = closed.exit_time + market.candle if kind == "close" else trade.entry_time
        late = not replay and now > event + market.candle
        try:
            send(message(kind, market, trade, closed, late=late, replay=replay))
            store.message_done(signal_id, kind, "sent")
        except Unknown as exc:
            store.message_done(signal_id, kind, "unknown")
            log.error("Signal %s (%s) may not have arrived. Not sent again, to avoid a double message: %s", signal_id, kind, exc)
        except Exception as exc:
            store.message_done(signal_id, kind, "failed")
            blocked.add(signal_id)
            log.error("Signal %s (%s) was not sent, will try again: %s", signal_id, kind, exc)


def check(market: Market, store, send) -> None:
    now = pd.Timestamp.now(tz="UTC")
    done = store.progress(market.id)
    # A candle's time is its start: the next one is finished two candle lengths later
    if done is None or now >= done + 2 * market.candle:
        candles = load_candles(market, (done or now) - HISTORY * market.candle)
        process(market, candles, store)
        newest = candles.index[candles["closed"]][-1] + market.candle
        if open_time(market.hours, newest, now) > 2 * market.candle:
            log.error("%s: the data source is behind, its newest closed candle ended at %s", market.symbol, newest)
    if send:
        send_waiting(market, store, send)


def replay(market: Market, count: int) -> None:
    candles = load_candles(market, pd.Timestamp.now(tz="UTC") - (HISTORY + count) * market.candle)
    store = MemoryStore()
    closed = candles.index[candles["closed"]]
    store.save_progress(market.id, closed[-min(count, len(closed) - 1) - 1], 0)
    process(market, candles, store)
    send_waiting(market, store, lambda text: print(f"\n{text}\n{'-' * 40}"), replay=True)
    print(f"\nDry run finished: {len(store.trades)} signals in the last {count} candles. Nothing was saved or sent.")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-7s %(message)s")
    parser = argparse.ArgumentParser(description="Trade Learn paper-trading bot")
    parser.add_argument("--once", action="store_true", help="check once and stop")
    parser.add_argument("--dry-run", action="store_true", help="print messages; save and send nothing")
    parser.add_argument("--replay", type=int, default=500, metavar="N", help="with --dry-run: how many past candles")
    parser.add_argument("--find-channel", action="store_true", help="show the id of your Telegram channel")
    parser.add_argument("--test-message", action="store_true", help="send one test message")
    args = parser.parse_args()
    markets = enabled_markets()

    if args.dry_run:
        for market in markets:
            replay(market, args.replay)
        return

    import config  # noqa: F401  (reads .env when the bot runs without Docker)
    token, chat = (os.getenv(k, "").strip() for k in ("LEARN_TELEGRAM_TOKEN", "LEARN_TELEGRAM_CHAT_ID"))
    if args.find_channel:
        found = Telegram(token, "").channels() if token else {}
        print("\n".join(f"{id_}  {title}" for id_, title in found.items())
              or "Nothing found. Is LEARN_TELEGRAM_TOKEN filled in? Is the bot an admin of the channel? Post a message there, then try again.")
        return
    telegram = Telegram(token, chat) if token and chat else None
    if args.test_message:
        if telegram is None:
            raise SystemExit("Fill in LEARN_TELEGRAM_TOKEN and LEARN_TELEGRAM_CHAT_ID in .env first")
        telegram.check_private()
        telegram.send(f"{words()['test']}\n\n{words()['warning']}")
        print("Sent. Look in your channel.")
        return
    if telegram is None:
        log.warning("LEARN_TELEGRAM_TOKEN or LEARN_TELEGRAM_CHAT_ID is empty: signals are saved, but not sent")

    stop = threading.Event()
    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, lambda *_: stop.set())

    store, private = Store(), False
    log.info("Paper trading only. Markets: %s", ", ".join(m.symbol for m in markets))
    while not stop.is_set():
        if telegram:
            try:
                telegram.check_private()    # every time: a channel can be made public later
                private = True
            except Exception as exc:
                private = False
                log.error("Can't check the Telegram channel, so nothing is sent now: %s", exc)
        for market in markets:
            try:
                check(market, store, telegram.send if telegram and private else None)
            except Exception:
                log.exception("%s: this check failed, will try again", market.symbol)
        if args.once:
            break
        now = pd.Timestamp.now(tz="UTC")
        stop.wait(CHECK_SECONDS if any(is_open(m.hours, now) for m in markets) else CLOSED_SECONDS)


if __name__ == "__main__":
    main()
