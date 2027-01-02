"""
alert_bot.py - The Telegram bots: one for Bitcoin, one for gold.

Everything is set in the dashboard (/admin -> Trade): token, chat, topic,
timeframe, language and how many signals a day. Changes work within a minute, without a restart.

BTC sends only new entries with SL and TP. Gold sends:
  - new BUY / SELL signals, up to the daily limit (a new day starts at midnight in Cambodia)
  - the result (TP, SL, early exit) of the signals it sent; these don't count
  - optional: "what to do now" messages such as "BUY setup forming"; these don't count either

Run forever:          python alert_bot.py
Run a single check:   python alert_bot.py --once
"""
import argparse
from dataclasses import replace
import logging
import signal
import threading
import time

import pandas as pd
from psycopg.errors import UndefinedTable

import bot_store
import fvg_alerts
import ict_alerts
from bot_store import Bot, utc
from db import connect
import market_service
from assets import lot_size, short_name
import messages
from config import CHECK_INTERVAL_SECONDS, DEFAULT_SETTINGS, TIMEFRAMES
from backtest import run_backtest
from learn.telegram import Refused, Telegram, Unknown
from strategy import btc_entry_available, btc_size, btc_worth_cost, generate_signals, last_closed_candle, market_status, position_size

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("alert_bot")

RESULT_FRESH = pd.Timedelta(days=2)


def is_fresh(timeframe, opened, now, market="BTCUSD"):
    """BTC alerts expire at the next candle close. Gold keeps its delayed-feed window."""
    duration = TIMEFRAMES[timeframe]["candle"]
    age = now - (utc(opened) + duration)
    limit = pd.Timedelta(minutes=30)
    return pd.Timedelta(0) <= age < (min(duration, limit) if market == "BTCUSD" else limit)


# ---------------------------------------------------------------------------
# Last "what to do now" message per market (so it is only sent when it changes)
# ---------------------------------------------------------------------------
def load_sent() -> dict:
    with connect() as conn:
        return dict(conn.execute("SELECT key, value FROM sent_alerts").fetchall())


def save_sent(sent: dict) -> None:
    with connect() as conn, conn.transaction():
        for key, value in sent.items():
            conn.execute(
                "INSERT INTO sent_alerts (key, value) VALUES (%s, %s) "
                "ON CONFLICT (key) DO UPDATE SET value = excluded.value",
                (key, value),
            )


# ---------------------------------------------------------------------------
# One check of one bot
# ---------------------------------------------------------------------------
class FeedPaused(Exception):
    """No signal or exit should be inferred from a different instrument."""


def checked_prices(market, tf, refresh=True):
    prices = market_service.get_prices(market, tf, refresh=refresh, allow_background=False)
    if market != "BTCUSD":
        return prices
    if prices.attrs.get("btc_source") != "binance":
        raise FeedPaused("BTC alerts paused. Waiting for Binance candles.")
    now = pd.Timestamp.now(tz="UTC")
    age = now.timestamp() - prices.attrs.get("received", 0)
    duration = TIMEFRAMES[tf]["candle"]
    if (not 0 <= age <= 120 or prices.empty or
            not utc(prices.index[-1]) <= now < utc(prices.index[-1]) + duration + pd.Timedelta(seconds=10)):
        raise FeedPaused("BTC alerts paused. Binance data is stale.")
    return prices


def evaluate(market: str, timeframe: str):
    """Replays the strategy (same rules as the chart). Returns (settings, result, last closed candle, signal frame)."""
    settings = DEFAULT_SETTINGS.with_changes(symbol=market, timeframe=timeframe)
    prices = checked_prices(market, timeframe)
    df = generate_signals(prices, settings)
    return settings, run_backtest(df, settings), last_closed_candle(df), df


def deliver(telegram: Telegram, text: str) -> None:
    """Sends a message. Unknown = it may have arrived, so it counts as sent (never send twice)."""
    try:
        telegram.send(text)
    except Unknown as exc:
        log.warning("Not sure if a message arrived: %s", exc)


def follow(frame, settings, entry_time, side, entry, stop, target):
    """This one signal replayed from its own candle: (finished trade or None, still open).

    A replay of all history can skip it, when its first candle moves and another trade is open at the time."""
    times = [utc(t) for t in frame.index]
    if entry_time not in times:
        return None, False
    own = frame.iloc[times.index(entry_time):].copy()
    first = own.index[0]
    signal = own.at[first, "signal"]
    own["signal"] = 0
    if side is not None:
        signal = 1 if side == "BUY" else -1
        own.loc[first, ["Close", "sl", "tp"]] = [entry, stop, target]
        own["lots"] = own["lots"].fillna(0)
    own.at[first, "signal"] = signal
    result = run_backtest(own, settings)
    return (None if result.trades.empty else result.trades.iloc[0]), result.open_trade is not None


def send_results(bot: Bot, telegram: Telegram, evaluated: dict, now: pd.Timestamp) -> bool:
    """TP / SL / exit of the signals this bot sent. True when something was sent."""
    sent = False
    for timeframe, entry_time, risk_usd, cost, *saved in bot_store.open_signals(bot.market):
        # Signals from before a timeframe change still get their result
        if timeframe not in evaluated:
            evaluated[timeframe] = evaluate(bot.market, timeframe)
        settings, _, _, frame = evaluated[timeframe]
        trade, still_open = follow(frame, settings, entry_time, *saved)
        if trade is None:
            if not still_open:      # its candles are gone: the result can't be known
                bot_store.close_signal(bot.market, timeframe, entry_time, "EXPIRED")
            continue
        if bot.market == "BTCUSD":
            # Legacy entries used price-only risk and the old $20 spread.
            trade = trade.copy()
            trade["result_r"] = (trade["move"] - (20 if cost is None else cost)) / (trade["distance"] + (cost or 0))
        exit_at = utc(trade["exit_date"]) + TIMEFRAMES[timeframe]["candle"]
        if bot.send_exits and now - utc(trade["exit_date"]) < RESULT_FRESH:
            deliver(telegram, messages.exit_(trade, timeframe, bot.language, short_name(bot.market), risk_usd))
            log.info("%s %s: %s result sent", bot.market, timeframe, trade["reason"])
            sent = True
        bot_store.close_signal(bot.market, timeframe, entry_time, trade["reason"], float(trade["result_r"]), exit_at.to_pydatetime())
    return sent


def send_entry(bot: Bot, telegram: Telegram, result, candle, now: pd.Timestamp, frame) -> bool:
    """A new signal on the last closed candle, unless today's limit is reached."""
    trade = result.open_trade
    if not trade or trade["time"] != candle.name:
        return False
    if not is_fresh(bot.timeframe, candle.name, now, bot.market):
        return False
    if bot.market == "BTCUSD" and not btc_entry_available(frame, candle.name, trade["sl"], trade["tp"]):
        return False
    if bot.market == "BTCUSD" and not btc_worth_cost(trade["entry"], trade["sl"], trade["tp"], bot.btc_cost):
        log.info("%s: new signal not sent, the stop is too close for the costs", bot.market)
        return False
    reason = bot_store.entry_block(bot, "BUY" if trade["side"] == 1 else "SELL")
    if reason:
        log.info("%s: new signal not sent, %s", bot.market, reason)
        return False
    risk, cost = bot.risk_usd, None
    if bot.market == "BTCUSD":
        cost = bot.btc_cost
        lots, risk = btc_size(risk, trade["entry"], trade["sl"], cost, bot.btc_profile)
        if not lots:
            return False
    else:
        lots = position_size(float(bot.account_balance), float(bot.risk_percent),
                             abs(trade["entry"] - trade["sl"]), lot_size(bot.market))
    trade = {**trade, "lots": lots, "risk_usd": risk, "btc_cost": cost}
    if cost is not None:
        trade["size_label"] = bot.size_text(lots)
    if not bot_store.reserve(bot.market, bot.timeframe, candle.name, risk, cost, trade):
        return False
    try:
        deliver(telegram, messages.entry(trade, candle, bot.timeframe, bot.language, short_name(bot.market)))
    except Refused:
        bot_store.release(bot.market, bot.timeframe, candle.name)
        raise
    log.info("%s %s: signal sent", bot.market, bot.timeframe)
    return True


def send_status(bot: Bot, telegram: Telegram, settings, result, candle, quiet: bool) -> None:
    """ "What to do now", when it changed. `quiet`: a signal or result was just sent, that says enough."""
    status = market_status(candle, settings, result.open_trade["side"] if result.open_trade else None)
    key = f"{bot.market}_{bot.timeframe}_status"
    if load_sent().get(key) == status["code"]:
        return
    if not quiet and status["code"] not in ("HOLD_BUY", "HOLD_SELL"):
        deliver(telegram, messages.status(status, candle, bot.timeframe, settings, bot.language))
    save_sent({key: status["code"]})


def check_bot(bot: Bot, now: pd.Timestamp | None = None) -> None:
    def clock():
        return now if now is not None else pd.Timestamp.now(tz="UTC")

    if bot.strategy == "ict" and (bot.ict or {}).get("mode") != "telegram":
        frames = {}

        def paper_frame(tf):
            if tf not in frames:
                frames[tf] = checked_prices(bot.market, tf)
            return frames[tf]

        ict_alerts.check(bot, paper_frame, None, clock, is_fresh)
        return
    if bot.market == "BTCUSD":
        # Keep tracking results for the dashboard even with older alert settings.
        bot = replace(bot, send_status=False, send_exits=False)
    telegram = Telegram(bot.token, bot.chat_id, topic_id=bot.topic_id)
    evaluated = {bot.timeframe: evaluate(bot.market, bot.timeframe)}
    settings, result, candle, frame = evaluated[bot.timeframe]
    had_result = send_results(bot, telegram, evaluated, clock())

    def send(text):
        deliver(telegram, text)

    def get_frame(tf):
        if tf not in evaluated:
            evaluated[tf] = evaluate(bot.market, tf)
        return evaluated[tf][3]

    if bot.market == "BTCUSD":
        ict_alerts.check(bot, get_frame, send, clock, is_fresh)

    # Reuse the same price fetch for both strategies. Finish tracking previously
    # sent entries even if the dashboard timeframe or strategy has changed.
    scans = {}
    for row in bot_store.pending_fvg(bot.market):
        tf = row[0]
        if tf not in evaluated:
            evaluated[tf] = evaluate(bot.market, tf)
        if tf not in scans:
            scans[tf] = fvg_alerts.scan(evaluated[tf][3])
        cutoff = (clock() - RESULT_FRESH - TIMEFRAMES[tf]["candle"]).timestamp()
        fvg_alerts.results(bot, row, scans[tf], send, cutoff)

    if bot.market == "BTCUSD" and not is_fresh(bot.timeframe, candle.name, clock(), bot.market):
        return
    if bot.strategy in ("ema", "both"):
        had_entry = send_entry(bot, telegram, result, candle, clock(), frame)
        if bot.send_status:
            send_status(bot, telegram, settings, result, candle, quiet=had_result or had_entry)
    if bot.strategy in ("fvg", "both"):
        _, state = scans.get(bot.timeframe) or fvg_alerts.scan(frame)
        plan = state and state["plan"]
        if bot.market == "BTCUSD" and plan and not btc_entry_available(frame, candle.name, plan["stop"], plan["target"]):
            return
        fvg_alerts.notify(bot, state, send, is_fresh(bot.timeframe, candle.name, clock(), bot.market))


def check_all() -> None:
    """Every bot that is on. A problem with one never stops the other."""
    for bot in bot_store.load_bots():
        error = (bot.problem or None) if bot.enabled else None
        paper = bot.strategy == "ict" and (bot.ict or {}).get("mode") == "paper"
        if bot.enabled and (paper or (bot.token and bot.chat_id)):
            try:
                check_bot(bot)
            except FeedPaused as exc:
                error = str(exc)
            except Refused as exc:          # wrong token or chat: the text has no secrets in it
                error = str(exc)
            except Exception as exc:        # network, data, database... log and keep going
                log.error("%s check failed: %s: %s", bot.market, type(exc).__name__, exc)
                error = "Could not check the prices. Trying again every minute."
        if error:
            log.warning("%s: %s", bot.market, error)
        bot_store.report(bot.market, error)


def main():
    parser = argparse.ArgumentParser(description="Telegram signal bots")
    parser.add_argument("--once", action="store_true", help="run one check and exit")
    args = parser.parse_args()

    stop_event = threading.Event()

    def _stop(signum, _frame):
        log.info("Received signal %s, stopping...", signum)
        stop_event.set()

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)

    log.info("Signal bots started, checking every %s s. Settings: /admin -> Trade", CHECK_INTERVAL_SECONDS)
    imported = False
    while not stop_event.is_set():
        # Include evaluation time in the interval to avoid drifting past 1m candles.
        started = time.monotonic()
        try:
            if not imported:
                if bot_store.import_env_bot():
                    log.info("Copied the bot from .env to the dashboard")
                imported = True
            check_all()
        except UndefinedTable:
            log.info("Waiting for Laravel to create the settings table")
        except Exception as exc:
            log.error("Check failed: %s: %s", type(exc).__name__, exc)
        if args.once:
            break
        stop_event.wait(max(1, CHECK_INTERVAL_SECONDS - (time.monotonic() - started)))


if __name__ == "__main__":
    main()
