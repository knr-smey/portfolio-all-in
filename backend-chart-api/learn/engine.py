"""
engine.py - The trading rules. The backtest and the live bot both use this file.

  1. A signal needs a CLOSED candle.
  2. The trade opens at the OPEN of the next candle (the first price you could really get).
  3. Stop and target come from the price paid, after spread and slippage.
  4. Price jumps past the stop (a gap): the trade closes at the worse price.
  5. Stop and target in the same candle: we can't know which came first, so it is a loss.
  6. One trade at a time. Signals during an open trade are skipped.
"""
import math
from dataclasses import dataclass

import pandas as pd

from indicators import atr, ema
from learn.hours import nights
from learn.markets import Market


@dataclass(frozen=True)
class Trade:
    market: str
    signal_time: pd.Timestamp   # start of the candle that gave the signal
    entry_time: pd.Timestamp
    entry: float                # price paid, after spread and slippage
    stop: float
    target: float
    reason: str


@dataclass(frozen=True)
class Close:
    exit_time: pd.Timestamp     # start of the candle in which the trade closed
    exit: float                 # price received, after spread and slippage
    outcome: str                # "target" or "stop"
    return_pct: float           # after all costs


# ---- strategies: each adds "signal" (True / False), "atr" and "reason" ---------------------
def ema_cross(df: pd.DataFrame, rules: dict) -> pd.DataFrame:
    fast, slow = ema(df["Close"], rules["fast"]), ema(df["Close"], rules["slow"])
    above = fast > slow
    known = slow.shift(1).notna()
    out = df.copy()
    out["signal"] = above & (fast.shift(1) <= slow.shift(1)) & known
    out["atr"] = atr(df["High"], df["Low"], df["Close"], rules["atrPeriod"])
    out["reason"] = f"EMA {rules['fast']} crossed above EMA {rules['slow']}"
    return out


STRATEGIES = {"ema_cross": ema_cross}


def add_signals(df: pd.DataFrame, market: Market) -> pd.DataFrame:
    return STRATEGIES[market.strategy["name"]](df, market.strategy)


# ---- opening and closing one trade ---------------------------------------------------------
def buy_price(market: Market, price: float) -> float:
    return price * (1 + market.slippage) + market.spread / 2


def sell_price(market: Market, price: float) -> float:
    return price * (1 - market.slippage) - market.spread / 2


def open_trade(market: Market, signal_time, signal, entry_time, open_price: float) -> Trade | None:
    """None when no sensible trade is possible (no movement, or a stop below zero)."""
    entry = buy_price(market, float(open_price))
    distance = market.strategy["stopAtr"] * float(signal["atr"])
    if not math.isfinite(distance) or distance <= 0 or distance >= entry:
        return None
    return Trade(
        market=market.id, signal_time=signal_time, entry_time=entry_time, entry=entry,
        stop=entry - distance, target=entry + market.strategy["targetStops"] * distance,
        reason=signal["reason"],
    )


def net_return(market: Market, entry: float, exit_: float, held_nights: int) -> float:
    """Result as a part of the money put in, after the fee on both sides and overnight costs."""
    return exit_ * (1 - market.fee) / (entry * (1 + market.fee)) - 1 - held_nights * market.overnight


def check_close(market: Market, trade: Trade, time, candle) -> Close | None:
    """Did this candle end the trade? The stop is always checked first."""
    if candle["Open"] <= trade.stop:
        price, outcome = candle["Open"], "stop"
    elif candle["Low"] <= trade.stop:
        price, outcome = trade.stop, "stop"
    elif candle["High"] >= trade.target:
        price, outcome = trade.target, "target"
    else:
        return None
    exit_ = sell_price(market, float(price))
    held = nights(market.hours, trade.entry_time, time)
    return Close(time, exit_, outcome, net_return(market, trade.entry, exit_, held) * 100)
