"""
bot_store.py - The Telegram bots' settings, and which signals they have sent.

The settings are in the table `signal_bots`, made by Laravel and edited in the
dashboard (/admin -> Signal bots). The token and chat ID are locked there (see
secret_box.py). The sent signals are the chart's own data.
"""
from dataclasses import dataclass, field

import pandas as pd

import config
from db import connect
from secret_box import CannotOpen, lock, unlock

BOTS_TABLE = "public.signal_bots"
DAY_TZ = "Asia/Phnom_Penh"      # the daily limit starts again at midnight here
TIMEFRAMES = ("1m", "2m", "3m", "5m", "15m", "30m", "1h", "4h", "1d")     # same list as Laravel's SignalBotRequest


@dataclass(frozen=True)
class Bot:
    market: str
    enabled: bool
    token: str = field(repr=False)      # never in the logs
    chat_id: str = field(repr=False)
    topic_id: str       # topic of a group, '' = none
    timeframe: str
    language: str
    daily_limit: int
    send_exits: bool
    send_status: bool
    problem: str = ""   # why the token or chat could not be opened


def utc(time) -> pd.Timestamp:
    time = pd.Timestamp(time)
    return time.tz_localize("UTC") if time.tzinfo is None else time.tz_convert("UTC")


def load_bots() -> list[Bot]:
    with connect() as conn:
        rows = conn.execute(
            f"""SELECT market, enabled, token, chat_id, coalesce(topic_id, ''),
                       timeframe, language, daily_limit, send_exits, send_status FROM {BOTS_TABLE} ORDER BY market"""
        ).fetchall()
    return [_open(*row) for row in rows]


def _open(market: str, enabled: bool, token: str | None, chat_id: str | None, *settings) -> Bot:
    try:
        return Bot(market, enabled, unlock(token, market, "token"), unlock(chat_id, market, "chat_id"), *settings)
    except CannotOpen as exc:
        return Bot(market, enabled, "", "", *settings, problem=f"Can't open the saved bot token: {exc}.")


def import_env_bot() -> bool:
    """The bot used to be set up in .env. Copies it once, unless the dashboard has saved something already."""
    if not (config.TELEGRAM_TOKEN and config.TELEGRAM_CHAT_ID):
        return False
    timeframe = config.ALERT_TIMEFRAME if config.ALERT_TIMEFRAME in TIMEFRAMES else "1h"
    language = config.ALERT_LANGUAGE if config.ALERT_LANGUAGE in ("km", "en") else "en"
    market = config.DEFAULT_SYMBOL
    with connect() as conn:
        done = conn.execute(
            f"""UPDATE {BOTS_TABLE} SET enabled = true, token = %s, chat_id = %s, timeframe = %s, language = %s,
                       daily_limit = 20, send_status = true, updated_at = now()
                WHERE market = %s AND updated_at IS NULL""",
            (lock(config.TELEGRAM_TOKEN, market, "token"), lock(config.TELEGRAM_CHAT_ID, market, "chat_id"),
             timeframe, language, market),
        )
    return done.rowcount == 1


def report(market: str, error: str | None) -> None:
    """Tells the dashboard that the bot is alive, and what went wrong."""
    with connect() as conn:
        conn.execute(
            f"UPDATE {BOTS_TABLE} SET last_checked_at = now(), last_error = %s, sent_today = %s WHERE market = %s",
            (error, sent_today(market), market),
        )


# ---- sent signals ----
def sent_today(market: str) -> int:
    midnight = pd.Timestamp.now(tz=DAY_TZ).normalize()
    with connect() as conn:
        return conn.execute(
            "SELECT count(*) FROM bot_signals WHERE market = %s AND sent_at >= %s", (market, midnight.to_pydatetime())
        ).fetchone()[0]


def reserve(market: str, timeframe: str, entry_time) -> bool:
    """Written down BEFORE sending, so a crash can never send a signal twice. False = already sent."""
    with connect() as conn:
        return conn.execute(
            "INSERT INTO bot_signals (market, timeframe, entry_time) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
            (market, timeframe, utc(entry_time).to_pydatetime()),
        ).rowcount == 1


def release(market: str, timeframe: str, entry_time) -> None:
    """Telegram refused it: forget it, so it is tried again and doesn't count."""
    with connect() as conn:
        conn.execute("DELETE FROM bot_signals WHERE market = %s AND timeframe = %s AND entry_time = %s",
                     (market, timeframe, utc(entry_time).to_pydatetime()))


def open_signals(market: str) -> list[tuple[str, pd.Timestamp]]:
    """(timeframe, entry time) of sent signals whose result was not sent yet."""
    with connect() as conn:
        rows = conn.execute(
            """SELECT timeframe, entry_time FROM bot_signals
               WHERE market = %s AND closed_at IS NULL AND sent_at > now() - interval '90 days' ORDER BY entry_time""",
            (market,),
        ).fetchall()
    return [(timeframe, utc(time)) for timeframe, time in rows]


def close_signal(market: str, timeframe: str, entry_time) -> None:
    with connect() as conn:
        conn.execute("UPDATE bot_signals SET closed_at = now() WHERE market = %s AND timeframe = %s AND entry_time = %s",
                     (market, timeframe, utc(entry_time).to_pydatetime()))
