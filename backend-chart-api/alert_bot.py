"""
alert_bot.py - Telegram alerts (Bitcoin by default, gold with --symbol XAUUSD): new BUY / SELL trades and their exits
(TP hit, SL hit, or "stop buying / stop selling" early exit).

Run forever (checks every 5 minutes):
    python alert_bot.py --timeframe 1h

Run a single check and exit (good for testing):
    python alert_bot.py --once

If TELEGRAM_TOKEN / TELEGRAM_CHAT_ID are not set in .env, messages are only
printed to the screen instead of being sent.
"""
import argparse
import logging
import signal
import threading

import requests

import config
from db import connect
import market_service
from assets import short_name
import messages
from config import DEFAULT_SETTINGS, TIMEFRAMES
from backtest import run_backtest
from strategy import SIGNAL_NAMES, BUY, generate_signals, last_closed_candle, market_status

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("alert_bot")


# ---------------------------------------------------------------------------
# Telegram
# ---------------------------------------------------------------------------
def telegram_configured() -> bool:
    return bool(config.TELEGRAM_TOKEN and config.TELEGRAM_CHAT_ID)


def send_telegram(text: str) -> bool:
    """
    Send a message to your Telegram chat. Returns True if it worked.
    Raises an exception with a clear message if Telegram returns an error.
    """
    if not telegram_configured():
        raise RuntimeError("TELEGRAM_TOKEN or TELEGRAM_CHAT_ID missing in .env")

    url = f"https://api.telegram.org/bot{config.TELEGRAM_TOKEN}/sendMessage"
    response = requests.post(
        url, data={"chat_id": config.TELEGRAM_CHAT_ID, "text": text}, timeout=15
    )
    if response.status_code != 200:
        # Telegram explains the problem in the "description" field
        try:
            detail = response.json().get("description", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(f"Telegram error {response.status_code}: {detail}")
    return True


# ---------------------------------------------------------------------------
# Remember which candle was already sent (so restarts don't send duplicates)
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
# Message + one check
# ---------------------------------------------------------------------------
# Message text lives in messages.py (Khmer and English)
def format_entry(trade: dict, candle, timeframe: str, name: str) -> str:
    return messages.entry(trade, candle, timeframe, config.ALERT_LANGUAGE, name)


def format_exit(trade, timeframe: str, name: str) -> str:
    return messages.exit_(trade, timeframe, config.ALERT_LANGUAGE, name)


def format_status(status: dict, candle, settings) -> str:
    return messages.status(status, candle, settings.timeframe, settings, config.ALERT_LANGUAGE)


def check_once(settings, status_alerts: bool = True) -> None:
    """
    Download data and replay the strategy (same rules as the backtest).
    Alert when the last CLOSED candle opened a trade or closed one.
    Also send a short "what to do now" status when it changes
    (e.g. "NO SIGNAL – WAIT, entry missed" or "BUY SETUP FORMING").
    """
    prices = market_service.get_prices(
        settings.symbol, settings.timeframe, refresh=True, allow_background=False
    )
    df = generate_signals(prices, settings)
    result = run_backtest(df, settings)
    candle = last_closed_candle(df)
    candle_time = candle.name
    key = f"{settings.symbol}_{settings.timeframe}"

    position = "flat"
    if result.open_trade:
        position = f"in {SIGNAL_NAMES[result.open_trade['side']]} from {result.open_trade['time']:%m-%d %H:%M}"
    log.info(
        "Checked %s %s | last closed %s | close %.2f | trend %s | RSI %.1f | signal %s | %s",
        settings.symbol, settings.timeframe, candle_time.strftime("%Y-%m-%d %H:%M"),
        candle["Close"], candle["trend"], candle["rsi"],
        SIGNAL_NAMES[int(candle["signal"])], position,
    )

    # Events on the last closed candle: exits first, then a new entry
    events = []
    for _, trade in result.trades[result.trades["exit_date"] == candle_time].iterrows():
        events.append(("exit", format_exit(trade, settings.timeframe, short_name(settings.symbol))))
    if result.open_trade and result.open_trade["time"] == candle_time:
        events.append(("entry", format_entry(result.open_trade, candle, settings.timeframe,
                                             short_name(settings.symbol))))

    sent = load_sent()

    # "What to do now" status. Sent only when it changes, and not on a candle
    # that already got an entry/exit alert (that message says enough).
    status = market_status(candle, settings, result.open_trade["side"] if result.open_trade else None)
    status_key = f"{key}_status"
    if status_alerts and sent.get(status_key) != status["code"]:
        if not events and status["code"] not in ("HOLD_BUY", "HOLD_SELL"):
            message = format_status(status, candle, settings)
            if telegram_configured():
                send_telegram(message)
                log.info("Status alert sent: %s", status["title"])
            else:
                log.info("Telegram not configured - status would be:\n%s", message)
        if telegram_configured():
            sent[status_key] = status["code"]
            save_sent(sent)

    for kind, message in events:
        sent_key = f"{key}_{kind}"
        if sent.get(sent_key) == candle_time.isoformat():
            log.info("%s alert for %s already sent - skipping", kind, candle_time)
            continue
        if not telegram_configured():
            log.info("Telegram not configured - message would be:\n%s", message)
            continue
        send_telegram(message)
        sent[sent_key] = candle_time.isoformat()
        save_sent(sent)
        log.info("%s alert sent to Telegram", kind.capitalize())


def main():
    parser = argparse.ArgumentParser(description="Telegram alert bot")
    parser.add_argument("--timeframe", default=DEFAULT_SETTINGS.timeframe, choices=list(TIMEFRAMES))
    parser.add_argument("--symbol", default=DEFAULT_SETTINGS.symbol)
    parser.add_argument("--once", action="store_true", help="run one check and exit")
    parser.add_argument("--no-status", action="store_true",
                        help="only alert on trades, not on 'wait / setup forming' status changes")
    args = parser.parse_args()

    settings = DEFAULT_SETTINGS.with_changes(symbol=args.symbol, timeframe=args.timeframe)

    # Check every minute (or once per candle if candles are even shorter)
    candle_seconds = TIMEFRAMES[settings.timeframe]["candle"].total_seconds()
    wait_seconds = int(min(config.CHECK_INTERVAL_SECONDS, candle_seconds))

    log.info("Starting alert bot: %s %s, checking every %ss (Telegram %s)",
             settings.symbol, settings.timeframe, wait_seconds,
             "ON" if telegram_configured() else "OFF - no token in .env")

    if telegram_configured():
        try:
            send_telegram(messages.started(settings.timeframe, config.ALERT_LANGUAGE,
                                           short_name(settings.symbol)))
        except Exception as exc:
            log.error("Could not send start message: %s", exc)

    stop_event = threading.Event()

    def _stop(signum, _frame):
        log.info("Received signal %s, stopping alert bot...", signum)
        stop_event.set()

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)

    while not stop_event.is_set():
        try:
            check_once(settings, status_alerts=not args.no_status)
        except Exception as exc:   # network, data, Telegram... log and keep going
            log.error("Check failed: %s: %s", type(exc).__name__, exc)

        if args.once:
            break
        stop_event.wait(wait_seconds)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log.info("Stopped by user")
