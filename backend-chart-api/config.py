"""
config.py - All settings in one place.

Change the default values here. Secrets (Telegram token / chat id) are NOT
written here - they are read from the ".env" file so they never end up in code.
"""
import os
from dataclasses import dataclass, replace
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

from assets import default_spread

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

# Without Docker, secrets come from the portfolio's .env (Docker passes them in itself)
load_dotenv(PROJECT_DIR / ".env")

# The website's PostgreSQL. The chart keeps its tables in their own schema there (see db.py).
DATABASE_URL = os.getenv("NUXT_DATABASE_URL") or "postgres://portfolio:portfolio_dev@localhost:5432/portfolio"
DB_SCHEMA = "chart"
BTC_COST = float(os.getenv("BTC_ROUND_TRIP_COST_USD") or default_spread("BTCUSD"))
ICT_SLIPPAGE = float(os.getenv("BTC_ICT_SLIPPAGE_USD") or 5)
if not 0 <= ICT_SLIPPAGE < float("inf"):
    raise ValueError("BTC_ICT_SLIPPAGE_USD must be finite and non-negative")
if not 0 <= BTC_COST < float("inf"):
    raise ValueError("BTC_ROUND_TRIP_COST_USD must be finite and non-negative")

# ---------------------------------------------------------------------------
# Secrets (from .env). The Telegram bots are set up in the dashboard: these are only copied there once
# ---------------------------------------------------------------------------
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
# Opens the bots' tokens and chat IDs in the database (see secret_box.py)
BOT_KEY = os.getenv("BOT_KEY", "").strip()
# Real-time gold from finnhub.io - free key. Empty = delayed gold (Bitcoin needs no key).
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "").strip()
# How many days of real-time 1-minute candles to keep
LIVE_KEEP_DAYS = float(os.getenv("LIVE_KEEP_DAYS", "30"))
# Language of the Telegram alerts: "km" = Khmer, "en" = English
ALERT_LANGUAGE = os.getenv("ALERT_LANGUAGE", "en").strip().lower() or "en"
ALERT_TIMEFRAME = os.getenv("ALERT_TIMEFRAME", "1h").strip() or "1h"

# ---------------------------------------------------------------------------
# Timeframes
#   label    : name shown on the website
#   interval : candle size we download from Yahoo Finance
#   period   : how much history to download
#   candle   : length of one candle (used to know when a candle has closed)
#   resample : (optional) join small candles into bigger ones, e.g. 1h -> 4h
#
# Yahoo limits: 1m data only goes back ~7 days, 2m-30m ~60 days, 1h ~730 days.
# Yahoo has NO tick or seconds data, so those timeframes are not possible.
# ---------------------------------------------------------------------------
TIMEFRAMES = {
    # Minutes
    "1m":  {"label": "1 minute",   "interval": "1m",  "period": "7d",   "candle": timedelta(minutes=1)},
    "2m":  {"label": "2 minutes",  "interval": "2m",  "period": "30d",  "candle": timedelta(minutes=2)},
    "3m":  {"label": "3 minutes",  "interval": "1m",  "period": "7d",   "candle": timedelta(minutes=3),  "resample": "3min"},
    "5m":  {"label": "5 minutes",  "interval": "5m",  "period": "30d",  "candle": timedelta(minutes=5)},
    "10m": {"label": "10 minutes", "interval": "5m",  "period": "30d",  "candle": timedelta(minutes=10), "resample": "10min"},
    "15m": {"label": "15 minutes", "interval": "15m", "period": "30d",  "candle": timedelta(minutes=15)},
    "30m": {"label": "30 minutes", "interval": "30m", "period": "60d",  "candle": timedelta(minutes=30)},
    "45m": {"label": "45 minutes", "interval": "15m", "period": "60d",  "candle": timedelta(minutes=45), "resample": "45min"},
    # Hours
    "1h":  {"label": "1 hour",     "interval": "1h",  "period": "60d",  "candle": timedelta(hours=1)},
    "2h":  {"label": "2 hours",    "interval": "1h",  "period": "365d", "candle": timedelta(hours=2),    "resample": "2h"},
    "4h":  {"label": "4 hours",    "interval": "1h",  "period": "730d", "candle": timedelta(hours=4),    "resample": "4h"},
    # Days / weeks
    "1d":  {"label": "1 day",      "interval": "1d",  "period": "2y",   "candle": timedelta(days=1)},
    "1w":  {"label": "1 week",     "interval": "1d",  "period": "10y",  "candle": timedelta(weeks=1),    "resample": "W-MON"},
}

# How often the alert bot checks for new signals (seconds)
CHECK_INTERVAL_SECONDS = 60

# Yahoo's free gold futures data arrives about 10 minutes late. A candle only
# counts as closed when its full data has arrived (see data.mark_closed_candles).
DATA_DELAY = timedelta(minutes=12)

# How long the website keeps downloaded data before refreshing (seconds).
# The page also gets the newest price every few seconds (see /api/live in app.py).
CACHE_SECONDS = 60
LIVE_CACHE_SECONDS = int(os.getenv("LIVE_CACHE_SECONDS", "2"))
LIVE_REFRESH_SECONDS = int(os.getenv("LIVE_REFRESH_SECONDS", "2"))
ANALYSIS_CACHE_SECONDS = int(os.getenv("ANALYSIS_CACHE_SECONDS", "300"))
DAILY_CACHE_SECONDS = int(os.getenv("DAILY_CACHE_SECONDS", "3600"))
MARKETS_CACHE_SECONDS = int(os.getenv("MARKETS_CACHE_SECONDS", "900"))
STALE_MAX_AGE_SECONDS = int(os.getenv("STALE_MAX_AGE_SECONDS", "86400"))

# Background cache warmer targets
PREFETCH_SYMBOLS = [s.strip().upper() for s in os.getenv("PREFETCH_SYMBOLS", "XAUUSD,BTCUSD").split(",") if s.strip()]
PREFETCH_TIMEFRAMES = [
    t.strip() for t in os.getenv("PREFETCH_TIMEFRAMES", "1m,5m,15m,1h,4h,1d").split(",") if t.strip() in TIMEFRAMES
]

# Gold: 1 standard lot = 100 troy ounces (other markets: see assets.py lot_size)
OZ_PER_LOT = 100


# Market shown first on the website and watched by the alert bot
DEFAULT_SYMBOL = (os.getenv("DEFAULT_SYMBOL") or "BTCUSD").strip().upper()


@dataclass(frozen=True)
class Settings:
    """Trading settings. The website only changes symbol and timeframe."""

    symbol: str = DEFAULT_SYMBOL  # BTCUSD / XAUUSD (real time, see assets.py) or any Yahoo symbol
    timeframe: str = "1h"         # one of TIMEFRAMES

    # Indicators
    ema_fast: int = 9
    ema_slow: int = 21
    ema_trend: int = 50
    ema_long: int = 200
    rsi_period: int = 14
    atr_period: int = 14

    # RSI filters
    buy_rsi_min: float = 40
    buy_rsi_max: float = 70
    sell_rsi_min: float = 30
    sell_rsi_max: float = 60

    # Risk management
    sl_atr_mult: float = 1.5      # stop loss = 1.5 x ATR
    tp_atr_mult: float = 3.0      # take profit = 3 x ATR
    account_size: float = 10_000  # account balance in $
    risk_pct: float = 1.0         # % of account risked per trade

    # Early exit: close a BUY when EMA 9 crosses back below EMA 21
    # (and a SELL when it crosses back above) - "stop buying / stop selling"
    exit_on_cross: bool = True

    # Backtest costs
    # $ per unit (ounce / coin), subtracted from every trade.
    # None = the market's own default (see assets.py)
    spread: float | None = None

    @property
    def cost(self) -> float:
        """The spread really used for this market."""
        if self.spread is not None:
            return self.spread
        return BTC_COST if self.symbol == "BTCUSD" else default_spread(self.symbol)

    @property
    def sizing_cost(self) -> float:
        return self.cost if self.symbol == "BTCUSD" else 0.0

    def with_changes(self, **kwargs) -> "Settings":
        """Return a copy of the settings with some values changed."""
        return replace(self, **kwargs)


# The default settings used everywhere unless something else is passed in
DEFAULT_SETTINGS = Settings()
