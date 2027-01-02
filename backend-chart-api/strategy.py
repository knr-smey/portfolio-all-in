"""
strategy.py - Signal rules, stop loss / take profit, and position size.

Signal values in the "signal" column:
     1 = BUY
    -1 = SELL
     0 = no trade
"""
import math
from decimal import Decimal, ROUND_DOWN

import numpy as np
import pandas as pd

from assets import lot_size
from config import OZ_PER_LOT
from indicators import add_indicators

BUY, SELL, NONE = 1, -1, 0
SIGNAL_NAMES = {BUY: "BUY", SELL: "SELL", NONE: "NO TRADE"}


def position_size(account: float, risk_pct: float, sl_distance: float,
                  units_per_lot: float = OZ_PER_LOT) -> float:
    """
    Lots = (account * risk%) / (SL distance in $ * units per lot)
    Units per lot: gold 100 oz, BTC 1 coin (see assets.py).

    Example: $10,000 * 1% = $100 risk. SL distance $20 -> 100 / (20 * 100) = 0.05 lots.
    Round down to six decimals for BTC and two for gold.
    """
    if sl_distance is None or not sl_distance > 0:
        return 0.0
    risk_dollars = account * risk_pct / 100
    lots = risk_dollars / (sl_distance * units_per_lot)
    scale = 1_000_000 if units_per_lot == 1 else 100
    return math.floor(lots * scale) / scale


def btc_entry_available(frame, signal_time, stop, target):
    """Check only the forming candle after the signal close, never its earlier wicks."""
    if frame.empty or frame.index[-1] <= signal_time or frame["closed"].iloc[-1]:
        return False
    low, high = frame["Low"].iloc[-1], frame["High"].iloc[-1]
    return min(stop, target) < low <= high < max(stop, target)


MIN_NET_REWARD = 1.25      # the same rule ICT uses


def btc_worth_cost(entry, stop, target, cost):
    """False when the stop is so close that costs eat most of the trade."""
    return (abs(target - entry) - cost) / (abs(entry - stop) + cost) >= MIN_NET_REWARD


def btc_size(budget, entry, stop, cost, profile="generic"):
    """Return BTC and the estimated loss at the stop including both sides' costs."""
    distance = abs(Decimal(str(entry)) - Decimal(str(stop))) + Decimal(str(cost))
    # Exness Standard and MT5 Standard Cent both start at 0.01 lots.
    contract = {"standard": Decimal("1"), "cent": Decimal("0.01")}.get(profile)
    if contract:
        lots = min(Decimal(200), (budget / distance / contract).quantize(Decimal("0.01"), rounding=ROUND_DOWN))
        quantity = lots * contract
    else:
        quantity = (budget / distance).quantize(Decimal("0.000001"), rounding=ROUND_DOWN)
    return quantity, quantity * distance


def sl_tp(side: int, entry: float, atr_value: float, settings) -> tuple:
    """Return (stop_loss, take_profit) prices for a BUY or SELL."""
    sl_dist = settings.sl_atr_mult * atr_value
    tp_dist = settings.tp_atr_mult * atr_value
    if side == BUY:
        return entry - sl_dist, entry + tp_dist   # SL below, TP above
    if side == SELL:
        return entry + sl_dist, entry - tp_dist   # SL above, TP below
    raise ValueError("side must be BUY (1) or SELL (-1)")


def generate_signals(df: pd.DataFrame, settings) -> pd.DataFrame:
    """
    Add indicators, trend, signal, SL, TP and lots columns.

    Only CLOSED candles can have a signal. If the data has no "closed" column
    we assume the LAST candle is still forming (the safe choice).
    """
    df = add_indicators(df, settings)

    if "closed" not in df.columns:
        df["closed"] = True
        df.iloc[-1, df.columns.get_loc("closed")] = False
    closed = df["closed"].astype(bool)

    # --- Trend -------------------------------------------------------------
    up = (df["Close"] > df["ema_long"]) & (df["ema_trend"] > df["ema_long"])
    down = (df["Close"] < df["ema_long"]) & (df["ema_trend"] < df["ema_long"])
    df["trend"] = np.select([up, down], ["UP", "DOWN"], default="FLAT")

    # --- EMA 9 / EMA 21 crossovers -------------------------------------------
    fast, slow = df["ema_fast"], df["ema_slow"]
    cross_up = (fast > slow) & (fast.shift(1) <= slow.shift(1))
    cross_down = (fast < slow) & (fast.shift(1) >= slow.shift(1))
    df["cross_up"] = cross_up        # also used for early exits of SELL trades
    df["cross_down"] = cross_down    # also used for early exits of BUY trades

    # --- Rules -------------------------------------------------------------
    rsi_value = df["rsi"]
    buy = up & cross_up & rsi_value.between(settings.buy_rsi_min, settings.buy_rsi_max)
    sell = down & cross_down & rsi_value.between(settings.sell_rsi_min, settings.sell_rsi_max)

    # Never signal on a candle that is still forming, or before ATR exists
    valid = closed & df["atr"].notna() & (df["atr"] > 0)
    df["signal"] = np.select([buy & valid, sell & valid], [BUY, SELL], default=NONE)

    # --- SL / TP / lots for each signal ----------------------------------------
    df["sl"] = np.nan
    df["tp"] = np.nan
    df["lots"] = np.nan
    for time in df.index[df["signal"] != NONE]:
        side = int(df.at[time, "signal"])
        entry = float(df.at[time, "Close"])
        atr_value = float(df.at[time, "atr"])
        sl, tp = sl_tp(side, entry, atr_value, settings)
        df.at[time, "sl"] = sl
        df.at[time, "tp"] = tp
        df.at[time, "lots"] = position_size(
            settings.account_size, settings.risk_pct, abs(entry - sl) + settings.sizing_cost, lot_size(settings.symbol)
        )
    return df


def last_closed_candle(df: pd.DataFrame) -> pd.Series:
    """Return the newest candle that has fully closed."""
    closed = df[df["closed"]]
    if closed.empty:
        raise ValueError("No closed candles in the data.")
    return closed.iloc[-1]


def latest_signal(df: pd.DataFrame):
    """Return the row of the most recent BUY/SELL signal, or None."""
    signals = df[df["signal"] != NONE]
    if signals.empty:
        return None
    return signals.iloc[-1]


def market_status(candle: pd.Series, settings, open_side: int | None = None) -> dict:
    """
    Explain what to do right now, based on the last CLOSED candle.

    open_side: BUY / SELL if a trade is open, None if flat.
    Returns {"code", "icon", "title", "lines", "tone"}:
      code  - short id (used by the Telegram bot to notice changes)
      tone  - "buy", "sell", "setup", "wait" or "out" (used for colours)
    """
    trend = candle["trend"]
    rsi_value = float(candle["rsi"])
    fast_above = candle["ema_fast"] > candle["ema_slow"]
    atr_value = float(candle["atr"]) if candle["atr"] > 0 else None
    # How far price is from EMA 21, measured in ATRs (big = "too far, don't chase")
    stretch = (float(candle["Close"]) - float(candle["ema_slow"])) / atr_value if atr_value else 0.0

    def status(code, icon, title, lines, tone):
        # rsi / stretch are kept so other languages can build their own text
        return {"code": code, "icon": icon, "title": title, "lines": lines, "tone": tone,
                "rsi": round(rsi_value, 1), "stretch": round(stretch, 1)}

    # 1) A trade is open -> hold it
    if open_side == BUY:
        return status("HOLD_BUY", "🟢", "HOLD BUY", ["Trade is open", "Keep your SL and TP in place"], "buy")
    if open_side == SELL:
        return status("HOLD_SELL", "🔴", "HOLD SELL", ["Trade is open", "Keep your SL and TP in place"], "sell")

    # 2) The EMAs crossed on this candle but RSI blocked the signal
    if trend == "UP" and candle.get("cross_up", False) and not (settings.buy_rsi_min <= rsi_value <= settings.buy_rsi_max):
        return status("SKIP_BUY", "🚫", "BUY SKIPPED", [
            "EMA 9 crossed above EMA 21",
            f"but RSI {rsi_value:.0f} is outside {settings.buy_rsi_min:.0f}–{settings.buy_rsi_max:.0f}",
            "Don't join – wait for the next cross"], "wait")
    if trend == "DOWN" and candle.get("cross_down", False) and not (settings.sell_rsi_min <= rsi_value <= settings.sell_rsi_max):
        return status("SKIP_SELL", "🚫", "SELL SKIPPED", [
            "EMA 9 crossed below EMA 21",
            f"but RSI {rsi_value:.0f} is outside {settings.sell_rsi_min:.0f}–{settings.sell_rsi_max:.0f}",
            "Don't join – wait for the next cross"], "wait")

    # 3) No clear trend
    if trend == "FLAT":
        return status("NO_TREND", "💤", "NO TREND – STAY OUT", [
            "Price and EMA 50 disagree about EMA 200",
            "Wait for a clear trend"], "out")

    # 4) Trend up
    if trend == "UP":
        if fast_above:
            lines = ["Don't join now", "Already up – entry missed", "Wait for next fresh BUY cross"]
            if stretch > 1.5:
                lines.insert(2, f"Price is {stretch:.1f} ATR above EMA 21 – too far to chase")
            return status("WAIT_UP", "⏸", "NO SIGNAL – WAIT", lines, "wait")
        return status("SETUP_BUY", "👀", "BUY SETUP FORMING", [
            "Trend is UP, price is pulling back",
            "BUY when EMA 9 crosses above EMA 21",
            f"and RSI is {settings.buy_rsi_min:.0f}–{settings.buy_rsi_max:.0f} (now {rsi_value:.0f})"], "setup")

    # 5) Trend down
    if not fast_above:
        lines = ["Don't join now", "Already down – entry missed", "Wait for next fresh SELL cross"]
        if stretch < -1.5:
            lines.insert(2, f"Price is {-stretch:.1f} ATR below EMA 21 – too far to chase")
        return status("WAIT_DOWN", "⏸", "NO SIGNAL – WAIT", lines, "wait")
    return status("SETUP_SELL", "👀", "SELL SETUP FORMING", [
        "Trend is DOWN, price is bouncing up",
        "SELL when EMA 9 crosses below EMA 21",
        f"and RSI is {settings.sell_rsi_min:.0f}–{settings.sell_rsi_max:.0f} (now {rsi_value:.0f})"], "setup")
