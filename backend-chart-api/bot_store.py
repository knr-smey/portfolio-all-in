"""
bot_store.py - The Telegram bots' settings, and which signals they have sent.

The settings are in the table `signal_bots`, made by Laravel and edited in the
dashboard (/admin -> Trade). The token and chat ID are locked there (see
secret_box.py). The sent signals are the chart's own data.
"""
from dataclasses import dataclass, field
from decimal import Decimal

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
    daily_limit: int  # 0 means unlimited
    send_exits: bool
    send_status: bool
    strategy: str = "ema"
    account_balance: Decimal = Decimal("10000")
    risk_percent: Decimal = Decimal("1")
    ict: dict | None = None
    btc_profile: str = "generic"
    btc_spread: Decimal | None = None
    daily_loss_limit: Decimal | None = None     # in R, None = no limit
    signal_only: bool = False
    problem: str = ""   # why the token or chat could not be opened

    @property
    def btc_cost(self):
        return config.BTC_COST if self.btc_spread is None else float(self.btc_spread)

    def size_text(self, quantity):
        if self.btc_profile == "generic":
            return f"{quantity:.6f} BTC"
        cent = self.btc_profile == "cent"
        lots = quantity * (100 if cent else 1)
        return f"{lots:.2f} lots · {'BTCUSDc' if cent else 'BTCUSD'} ({quantity:.6f} BTC)"

    @property
    def risk_usd(self) -> Decimal:
        return self.account_balance * self.risk_percent / 100


def utc(time) -> pd.Timestamp:
    time = pd.Timestamp(time)
    return time.tz_localize("UTC") if time.tzinfo is None else time.tz_convert("UTC")


def load_bots() -> list[Bot]:
    with connect() as conn:
        rows = conn.execute(
            f"""SELECT market, enabled, token, chat_id, coalesce(topic_id, ''),
                       timeframe, language, daily_limit, send_exits, send_status, strategy,
                       account_balance, risk_percent, ict_settings, btc_profile, btc_spread, daily_loss_limit, signal_only FROM {BOTS_TABLE} ORDER BY market"""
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


# Count all Telegram strategies from the later of Cambodia midnight and the last manual reset.
_COUNT_FROM = f"greatest(count_reset_at, date_trunc('day', now(), '{DAY_TZ}'))"
_DAILY_COUNT = f"""
    (SELECT count(*) FROM bot_signals WHERE market = b.market AND sent_at >= {_COUNT_FROM})
  + (SELECT count(*) FROM ict_signals WHERE market = b.market AND mode = 'telegram' AND sent_at >= {_COUNT_FROM})
  + (SELECT count(*) FROM fvg_signals WHERE market = b.market AND sent_at >= {_COUNT_FROM})
"""
# Closed Telegram signals since midnight in Cambodia. Resetting the count does not reset this.
_TODAY_R = f"""
    (SELECT coalesce(sum(result_r), 0) FROM telegram_signals
     WHERE market = b.market AND exit_at >= date_trunc('day', now(), '{DAY_TZ}'))
"""


def report(market: str, error: str | None) -> None:
    """Refresh the dashboard count atomically with respect to admin resets."""
    with connect() as conn:
        conn.execute(
            f"""UPDATE {BOTS_TABLE} AS b SET last_checked_at = now(), last_error = %s,
                sent_today = {_DAILY_COUNT}, today_r = {_TODAY_R} WHERE b.market = %s""",
            (error, market),
        )


def sent_today(market: str) -> int:
    with connect() as conn:
        row = conn.execute(
            f"SELECT {_DAILY_COUNT} FROM {BOTS_TABLE} AS b WHERE b.market = %s", (market,)
        ).fetchone()
        return row[0] if row else 0


def entry_block(bot: Bot, side: str) -> str | None:
    """Why a new Telegram signal may not be sent now, or None."""
    if bot.daily_limit != 0 and sent_today(bot.market) >= bot.daily_limit:
        return "daily limit"
    with connect() as conn:
        lost, opposite = conn.execute(
            f"""SELECT {_TODAY_R}, EXISTS (
                    SELECT 1 FROM telegram_signals WHERE market = b.market AND open AND side <> %s
                    AND sent_at > now() - interval '90 days')
                FROM {BOTS_TABLE} AS b WHERE b.market = %s""", (side, bot.market)).fetchone()
    if bot.daily_loss_limit is not None and lost <= -float(bot.daily_loss_limit):
        return "daily loss limit"
    return "opposite signal still open" if opposite else None


def reserve(market: str, timeframe: str, entry_time, risk_usd: Decimal | None, btc_cost, trade: dict) -> bool:
    """Written down BEFORE sending, so a crash can never send a signal twice. False = already sent."""
    with connect() as conn:
        return conn.execute(
            """INSERT INTO bot_signals (market, timeframe, entry_time, risk_usd, btc_cost, side, entry, stop_price, target)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING""",
            (market, timeframe, utc(entry_time).to_pydatetime(), risk_usd, btc_cost,
             "BUY" if trade["side"] == 1 else "SELL", trade["entry"], trade["sl"], trade["tp"]),
        ).rowcount == 1


def release(market: str, timeframe: str, entry_time) -> None:
    """Telegram refused it: forget it, so it is tried again and doesn't count."""
    with connect() as conn:
        conn.execute("DELETE FROM bot_signals WHERE market = %s AND timeframe = %s AND entry_time = %s",
                     (market, timeframe, utc(entry_time).to_pydatetime()))


def open_signals(market: str) -> list[tuple]:
    """(timeframe, entry time, original dollar risk, BTC cost, side, entry, stop, target) of signals without a result.

    Signals from before these were saved have None for the last four."""
    with connect() as conn:
        rows = conn.execute(
            """SELECT timeframe, entry_time, risk_usd, btc_cost, side, entry, stop_price, target FROM bot_signals
               WHERE market = %s AND closed_at IS NULL AND sent_at > now() - interval '90 days' ORDER BY entry_time""",
            (market,),
        ).fetchall()
    return [(timeframe, utc(time), *rest) for timeframe, time, *rest in rows]


def close_signal(market: str, timeframe: str, entry_time, result: str, result_r=None, exit_at=None) -> None:
    with connect() as conn:
        conn.execute("""UPDATE bot_signals SET closed_at = now(), result = %s, result_r = %s, exit_at = %s
                        WHERE market = %s AND timeframe = %s AND entry_time = %s""",
                     (result, result_r, exit_at, market, timeframe, utc(entry_time).to_pydatetime()))


def reserve_fvg(bot, plan, risk, btc_cost):
    with connect() as conn:
        return conn.execute(
            """INSERT INTO fvg_signals (market,timeframe,entry_time,entry,stop_price,target,risk_usd,btc_cost)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            (bot.market, bot.timeframe, plan["time"], plan["entry"], plan["stop"], plan["target"], risk, btc_cost),
        ).rowcount == 1


def release_fvg(bot, plan):
    with connect() as conn:
        conn.execute("DELETE FROM fvg_signals WHERE market=%s AND timeframe=%s AND entry_time=%s",
                     (bot.market, bot.timeframe, plan["time"]))


def pending_fvg(market):
    with connect() as conn:
        return conn.execute(
            """SELECT timeframe,entry_time,entry,stop_price,target,stage,risk_usd,btc_cost FROM fvg_signals
               WHERE market=%s AND stage<3 AND sent_at > now() - interval '90 days'""", (market,)
        ).fetchall()


def set_fvg_stage(market, timeframe, entry_time, previous, stage, result=None, result_r=None, exit_at=None):
    """Claim each milestone once, even if two workers overlap during a restart."""
    with connect() as conn:
        return conn.execute(
            """UPDATE fvg_signals SET stage=%s, result=%s, result_r=%s, exit_at=to_timestamp(%s)
               WHERE market=%s AND timeframe=%s AND entry_time=%s AND stage=%s""",
            (stage, result, result_r, exit_at, market, timeframe, entry_time, previous),
        ).rowcount == 1
