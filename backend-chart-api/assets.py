"""
assets.py - The markets the website knows by name, and where their prices come from.

    XAUUSD  spot gold.  Live: Finnhub OANDA:XAU_USD (real time).
                        History: Yahoo gold futures (GC=F) moved by the futures/spot
                        gap, plus the spot candles the live feed has recorded itself.
    BTCUSD  Bitcoin.    Live: Binance public stream (real time, no key).
                        History: Binance public API (free, no key, same as
                        TradingView's BINANCE:BTCUSDT).

Any other symbol (for example GC=F) is downloaded from Yahoo Finance as before.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Asset:
    symbol: str             # name used on the website, e.g. "XAUUSD"
    name: str               # long name
    live: str               # Finnhub WebSocket symbol
    yahoo: str              # Yahoo symbol (history for gold, long daily history for both)
    binance: str = ""       # Binance symbol when the candle history comes from Binance
    lot_size: float = 100   # units per 1.00 lot (gold 100 oz, BTC 1 coin)
    short: str = ""         # name used in Telegram alerts
    spread: float = 0.40    # default trading cost per trade, $ per unit (backtest)
    always_open: bool = False   # True = trades 24/7 (no weekend close)
    tz: str = "America/New_York"   # time zone the chart and tables use


ASSETS = {
    "XAUUSD": Asset("XAUUSD", "Gold spot (XAU/USD)", live="OANDA:XAU_USD", yahoo="GC=F",
                    lot_size=100, short="GOLD", spread=0.40),
    "BTCUSD": Asset("BTCUSD", "Bitcoin (BTC/USDT)", live="BINANCE:BTCUSDT", yahoo="BTC-USD",
                    binance="BTCUSDT", lot_size=1, short="BTC", spread=20.0,
                    always_open=True, tz="UTC"),
}


def get_asset(symbol: str | None) -> Asset | None:
    return ASSETS.get((symbol or "").strip().upper())


def lot_size(symbol: str | None) -> float:
    asset = get_asset(symbol)
    return asset.lot_size if asset else 100


def default_spread(symbol: str | None) -> float:
    asset = get_asset(symbol)
    return asset.spread if asset else 0.40


def short_name(symbol: str | None) -> str:
    """Name for alerts: GOLD, BTC, or the symbol itself for other markets."""
    asset = get_asset(symbol)
    return asset.short if asset else (symbol or "").upper()
