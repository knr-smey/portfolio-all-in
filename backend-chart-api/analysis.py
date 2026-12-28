"""
analysis.py - Market analysis for the "Analysis" page.

Pure functions on price DataFrames (no downloading here), so they are easy to test:
  technical_rating(df)    - Buy/Sell/Neutral vote from many indicators
  timeframe_summary(df)   - trend, RSI, rating and last signal for one timeframe
  key_levels(daily)       - pivot points, support / resistance, 52-week range
  statistics(daily)       - returns, volatility, seasonality
  related_markets(...)    - other markets and how they move with this one
"""
import math

import numpy as np
import pandas as pd

from indicators import adx, atr, bollinger, cci, ema, macd, rsi, sma, stochastic

BUY_VOTE, SELL_VOTE, NEUTRAL_VOTE = "BUY", "SELL", "NEUTRAL"

# Markets shown next to gold: (Yahoo symbol, name, short explanation)
RELATED_MARKETS = [
    ("DX-Y.NYB", "US Dollar Index", "Gold usually moves opposite to the dollar"),
    ("^TNX", "US 10Y yield", "Higher yields often weigh on gold"),
    ("SI=F", "Silver", "Precious metal - usually moves with gold"),
    ("CL=F", "Crude oil", "Inflation / commodity mood"),
    ("^GSPC", "S&P 500", "Stock market risk mood"),
    ("BTC-USD", "Bitcoin", "Alternative 'store of value'"),
]

# Markets shown next to Bitcoin
BTC_RELATED_MARKETS = [
    ("ETH-USD", "Ethereum", "Second biggest coin - usually moves with Bitcoin"),
    ("SOL-USD", "Solana", "Large altcoin - usually moves more than Bitcoin"),
    ("^IXIC", "Nasdaq", "Tech stocks - risk mood"),
    ("^GSPC", "S&P 500", "Stock market risk mood"),
    ("DX-Y.NYB", "US Dollar Index", "A strong dollar often weighs on Bitcoin"),
    ("GC=F", "Gold", "The older 'store of value'"),
]


def _f(value, digits=2):
    """Float rounded for JSON; NaN / None -> None."""
    if value is None:
        return None
    value = float(value)
    return None if math.isnan(value) or math.isinf(value) else round(value, digits)


# ---------------------------------------------------------------------------
# Technical rating
# ---------------------------------------------------------------------------
def rating_label(score: float) -> str:
    """Turn a score from -1 (all sell) to +1 (all buy) into words."""
    if score >= 0.5:
        return "STRONG BUY"
    if score >= 0.1:
        return "BUY"
    if score > -0.1:
        return "NEUTRAL"
    if score > -0.5:
        return "SELL"
    return "STRONG SELL"


def technical_rating(df: pd.DataFrame) -> dict:
    """
    Every indicator votes BUY, SELL or NEUTRAL on the last candle.
    score = (buy votes - sell votes) / all votes, from -1 to +1.

    Moving averages: price above the average = BUY, below = SELL.
    Oscillators: vote only at extremes or on clear direction (see each line).
    """
    if len(df) < 30:
        raise ValueError("Not enough candles for a rating")
    high, low, close = df["High"], df["Low"], df["Close"]
    price = float(close.iloc[-1])

    def vote_above(value):
        if value is None or math.isnan(value):
            return None
        return BUY_VOTE if price > value else SELL_VOTE if price < value else NEUTRAL_VOTE

    averages = []
    for name, series in [("EMA 9", ema(close, 9)), ("EMA 21", ema(close, 21)),
                         ("EMA 50", ema(close, 50)), ("EMA 200", ema(close, 200)),
                         ("SMA 20", sma(close, 20)), ("SMA 50", sma(close, 50)),
                         ("SMA 100", sma(close, 100)), ("SMA 200", sma(close, 200))]:
        value = float(series.iloc[-1])
        action = vote_above(value)
        if action:
            averages.append({"name": name, "value": _f(value), "action": action})

    oscillators = []

    def add(name, value, action, digits=2):
        if value is not None and not math.isnan(value):
            oscillators.append({"name": name, "value": _f(value, digits), "action": action})

    r = float(rsi(close, 14).iloc[-1])
    add("RSI 14", r, BUY_VOTE if r < 30 else SELL_VOTE if r > 70 else NEUTRAL_VOTE, 1)

    st = stochastic(high, low, close).iloc[-1]
    k, d = float(st["k"]), float(st["d"])
    add("Stochastic %K", k,
        BUY_VOTE if k < 20 and k > d else SELL_VOTE if k > 80 and k < d else NEUTRAL_VOTE, 1)

    m = macd(close).iloc[-1]
    add("MACD 12/26", float(m["macd"]),
        BUY_VOTE if m["macd"] > m["signal"] else SELL_VOTE if m["macd"] < m["signal"] else NEUTRAL_VOTE)

    a = adx(high, low, close).iloc[-1]
    adx_value = float(a["adx"])
    add("ADX 14", adx_value,
        NEUTRAL_VOTE if adx_value < 20 else BUY_VOTE if a["plus_di"] > a["minus_di"] else SELL_VOTE, 1)

    c = float(cci(high, low, close).iloc[-1])
    add("CCI 20", c, BUY_VOTE if c < -100 else SELL_VOTE if c > 100 else NEUTRAL_VOTE, 1)

    bb = bollinger(close).iloc[-1]
    add("Bollinger %B", (price - bb["lower"]) / (bb["upper"] - bb["lower"]) * 100
        if bb["upper"] > bb["lower"] else float("nan"),
        BUY_VOTE if price < bb["lower"] else SELL_VOTE if price > bb["upper"] else NEUTRAL_VOTE, 0)

    mom = price - float(close.iloc[-11]) if len(close) > 10 else float("nan")
    add("Momentum 10", mom, BUY_VOTE if mom > 0 else SELL_VOTE if mom < 0 else NEUTRAL_VOTE)

    def group_score(items):
        if not items:
            return 0.0
        buys = sum(i["action"] == BUY_VOTE for i in items)
        sells = sum(i["action"] == SELL_VOTE for i in items)
        return (buys - sells) / len(items)

    everything = averages + oscillators
    score = group_score(everything)
    count = lambda items, act: sum(i["action"] == act for i in items)  # noqa: E731
    return {
        "score": round(score, 3),
        "label": rating_label(score),
        "buy": count(everything, BUY_VOTE),
        "sell": count(everything, SELL_VOTE),
        "neutral": count(everything, NEUTRAL_VOTE),
        "averages": {"score": round(group_score(averages), 3), "label": rating_label(group_score(averages)),
                     "items": averages},
        "oscillators": {"score": round(group_score(oscillators), 3),
                        "label": rating_label(group_score(oscillators)), "items": oscillators},
        "extra": {"adx": _f(adx_value, 1), "macd_hist": _f(m["hist"])},
    }


# ---------------------------------------------------------------------------
# One row of the multi-timeframe table
# ---------------------------------------------------------------------------
def timeframe_summary(signals: pd.DataFrame) -> dict:
    """
    signals: output of strategy.generate_signals (has trend, rsi, signal columns).
    Uses closed candles only, so the row matches what the strategy sees.
    """
    closed = signals[signals["closed"]]
    if len(closed) < 30:
        raise ValueError("Not enough closed candles")
    last = closed.iloc[-1]
    rating = technical_rating(closed)
    fired = closed[closed["signal"] != 0]
    last_signal = None
    if not fired.empty:
        row = fired.iloc[-1]
        last_signal = {"side": "BUY" if row["signal"] > 0 else "SELL",
                       "time": fired.index[-1], "price": _f(row["Close"]),
                       "bars_ago": int(len(closed) - 1 - closed.index.get_loc(fired.index[-1]))}
    return {
        "price": _f(last["Close"]),
        "trend": last["trend"],
        "rsi": _f(last["rsi"], 1),
        "atr": _f(last["atr"]),
        "ema_cross": "UP" if last["ema_fast"] > last["ema_slow"] else "DOWN",
        "rating": rating["score"],
        "rating_label": rating["label"],
        "last_signal": last_signal,
    }


def overall_bias(rows: list) -> dict:
    """Combine timeframe rows (bigger timeframes count more) into one bias."""
    weights = {"15m": 1, "1h": 2, "4h": 3, "1d": 4}
    total = sum(weights.get(r["timeframe"], 1) for r in rows)
    if not total:
        return {"score": 0.0, "label": "NEUTRAL", "agree": 0}
    score = sum(r["rating"] * weights.get(r["timeframe"], 1) for r in rows) / total
    trends = [r["trend"] for r in rows]
    agree = max(trends.count("UP"), trends.count("DOWN"))
    return {"score": round(score, 3), "label": rating_label(score), "agree": agree, "of": len(rows)}


# ---------------------------------------------------------------------------
# Key price levels
# ---------------------------------------------------------------------------
def pivot_points(high: float, low: float, close: float) -> dict:
    """Classic floor-trader pivots from the previous day's high, low and close."""
    p = (high + low + close) / 3
    return {
        "R3": high + 2 * (p - low), "R2": p + (high - low), "R1": 2 * p - low,
        "P": p,
        "S1": 2 * p - high, "S2": p - (high - low), "S3": low - 2 * (high - p),
    }


def swing_levels(df: pd.DataFrame, window: int = 5, lookback: int = 180) -> tuple:
    """
    Swing highs / lows: a candle whose high (low) is the highest (lowest) of the
    `window` candles on each side. Returns (highs, lows) as lists of (date, price).
    """
    d = df.tail(lookback)
    size = 2 * window + 1
    is_high = d["High"] == d["High"].rolling(size, center=True).max()
    is_low = d["Low"] == d["Low"].rolling(size, center=True).min()
    highs = [(t, float(v)) for t, v in d.loc[is_high, "High"].items()]
    lows = [(t, float(v)) for t, v in d.loc[is_low, "Low"].items()]
    return highs, lows


def _merge_levels(levels: list, tolerance: float) -> list:
    """Join levels closer than `tolerance` into one (price = average, touches = count)."""
    merged = []
    for t, price in sorted(levels, key=lambda x: x[1]):
        if merged and price - merged[-1]["price"] <= tolerance:
            m = merged[-1]
            m["price"] = (m["price"] * m["touches"] + price) / (m["touches"] + 1)
            m["touches"] += 1
            m["last"] = max(m["last"], t)
        else:
            merged.append({"price": price, "touches": 1, "last": t})
    return merged


def key_levels(daily: pd.DataFrame, price: float, count: int = 3, last_closed: bool = False) -> dict:
    """
    Pivots from the last finished day, nearest support / resistance, 52-week range.
    last_closed: True when the newest daily candle has already finished.
    """
    if len(daily) < 30:
        raise ValueError("Not enough daily candles")
    prev_i = -1 if last_closed else -2
    prev = daily.iloc[prev_i]
    pivots = pivot_points(float(prev["High"]), float(prev["Low"]), float(prev["Close"]))

    daily_atr = float(atr(daily["High"], daily["Low"], daily["Close"], 14).iloc[-1])
    highs, lows = swing_levels(daily)
    levels = _merge_levels(highs + lows, tolerance=0.5 * daily_atr)
    above = sorted([lv for lv in levels if lv["price"] > price], key=lambda lv: lv["price"])[:count]
    below = sorted([lv for lv in levels if lv["price"] < price], key=lambda lv: -lv["price"])[:count]

    year = daily[daily.index >= daily.index[-1] - pd.Timedelta(days=365)]
    hi52, lo52 = float(year["High"].max()), float(year["Low"].min())

    def level(lv):
        return {"price": _f(lv["price"]), "touches": lv["touches"],
                "distance": _f(lv["price"] - price), "distance_atr": _f((lv["price"] - price) / daily_atr, 1),
                "last": lv["last"].strftime("%Y-%m-%d")}

    return {
        "pivots": {k: _f(v) for k, v in pivots.items()},
        "pivot_from": daily.index[prev_i].strftime("%Y-%m-%d"),
        "resistance": [level(lv) for lv in above],
        "support": [level(lv) for lv in below],
        "high_52w": _f(hi52), "low_52w": _f(lo52),
        "high_52w_date": year["High"].idxmax().strftime("%Y-%m-%d"),
        "low_52w_date": year["Low"].idxmin().strftime("%Y-%m-%d"),
        "range_pos": _f((price - lo52) / (hi52 - lo52) * 100 if hi52 > lo52 else 50, 1),
        "daily_atr": _f(daily_atr),
    }


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def trades_weekends(index: pd.DatetimeIndex) -> bool:
    """True for 24/7 markets (Bitcoin): about 2 of 7 daily candles are on a weekend."""
    return bool((index.day_of_week >= 5).mean() > 0.2)


def period_returns(close: pd.Series) -> list:
    """% change over the usual periods, from the close at (or before) that date."""
    last_date, last = close.index[-1], float(close.iloc[-1])
    periods = [("1D", pd.DateOffset(days=1)), ("1W", pd.DateOffset(weeks=1)),
               ("1M", pd.DateOffset(months=1)), ("3M", pd.DateOffset(months=3)),
               ("6M", pd.DateOffset(months=6)), ("YTD", None), ("1Y", pd.DateOffset(years=1)),
               ("5Y", pd.DateOffset(years=5))]
    out = []
    for name, offset in periods:
        if name == "1D":
            base = close.iloc[-2] if len(close) > 1 else np.nan
        else:
            start = (pd.Timestamp(year=last_date.year, month=1, day=1) - pd.Timedelta(days=1)
                     if offset is None else last_date - offset)
            older = close[close.index <= start]
            base = older.iloc[-1] if len(older) else np.nan
        out.append({"period": name, "change_pct": _f((last / base - 1) * 100) if base == base else None})
    return out


def seasonality(close: pd.Series) -> dict:
    """Average return and how often it was positive, per calendar month and per weekday."""
    month_close = close.resample("ME").last()
    monthly = month_close.pct_change().dropna() * 100
    # The current month is not finished: leave it out of the averages
    if len(monthly) and monthly.index[-1].to_period("M") == close.index[-1].to_period("M"):
        monthly = monthly.iloc[:-1]
    months = []
    for i, name in enumerate(MONTHS, start=1):
        values = monthly[monthly.index.month == i]
        months.append({"name": name, "avg": _f(values.mean()) if len(values) else None,
                       "up_pct": _f((values > 0).mean() * 100, 0) if len(values) else None,
                       "years": int(len(values))})

    daily = close.pct_change().dropna() * 100
    weekdays = []
    for i, name in enumerate(WEEKDAYS if trades_weekends(close.index) else WEEKDAYS[:5]):
        values = daily[daily.index.day_of_week == i]
        weekdays.append({"name": name, "avg": _f(values.mean(), 3) if len(values) else None,
                         "up_pct": _f((values > 0).mean() * 100, 0) if len(values) else None,
                         "days": int(len(values))})
    years = sorted(set(monthly.index.year))
    return {"months": months, "weekdays": weekdays,
            "from": str(years[0]) if years else None, "to": str(years[-1]) if years else None,
            "current_month": MONTHS[close.index[-1].month - 1]}


def statistics(daily: pd.DataFrame) -> dict:
    """Returns, volatility and daily range from daily candles."""
    close = daily["Close"]
    log_ret = np.log(close).diff().dropna()
    # Trading days in a year: 365 for 24/7 markets, about 252 for the others
    year_days, year_rows = (365, 365) if trades_weekends(close.index) else (252, 250)
    vol = lambda n: _f(log_ret.tail(n).std() * math.sqrt(year_days) * 100, 1)  # noqa: E731
    rng = (daily["High"] - daily["Low"]).tail(20)
    daily_atr = float(atr(daily["High"], daily["Low"], close, 14).iloc[-1])
    vol20, vol250 = log_ret.tail(20).std(), log_ret.tail(year_rows).std()
    return {
        "returns": period_returns(close),
        "volatility_20d": vol(20),
        "volatility_1y": vol(year_rows),
        "volatility_state": ("HIGH" if vol20 > 1.25 * vol250 else "LOW" if vol20 < 0.8 * vol250 else "NORMAL"),
        "avg_range_20d": _f(rng.mean()),
        "atr_14": _f(daily_atr),
        "atr_pct": _f(daily_atr / float(close.iloc[-1]) * 100),
        "best_day": {"date": log_ret.tail(year_rows).idxmax().strftime("%Y-%m-%d"),
                     "change_pct": _f((math.exp(log_ret.tail(year_rows).max()) - 1) * 100)},
        "worst_day": {"date": log_ret.tail(year_rows).idxmin().strftime("%Y-%m-%d"),
                      "change_pct": _f((math.exp(log_ret.tail(year_rows).min()) - 1) * 100)},
        "seasonality": seasonality(close),
    }


# ---------------------------------------------------------------------------
# Related markets
# ---------------------------------------------------------------------------
def related_for(symbol: str) -> list:
    """The related-markets list that fits this symbol."""
    return BTC_RELATED_MARKETS if symbol in ("BTCUSD", "BTC-USD") else RELATED_MARKETS


def all_related_symbols() -> list:
    """Every Yahoo symbol needed by any list (downloaded together, cached once)."""
    return list(dict.fromkeys(m[0] for m in RELATED_MARKETS + BTC_RELATED_MARKETS))


def related_markets(main: pd.Series, closes: pd.DataFrame, markets: list | None = None,
                    corr_days: int = 60) -> list:
    """
    For each related market: last price, 1-day and 1-month change, correlation of
    daily % changes with the main market over the last `corr_days` days, and a sparkline.
    Correlation: +1 = moves exactly together, -1 = exactly opposite, 0 = unrelated.
    """
    out = []
    for symbol, name, note in (RELATED_MARKETS if markets is None else markets):
        if symbol not in closes.columns:
            continue
        s = closes[symbol].dropna()
        if len(s) < 25:
            continue
        # Match the dates first, then take % changes: BTC also trades on weekends, so
        # both sides of a Monday must be measured from the same Friday.
        both = pd.concat([main, s], axis=1, join="inner").dropna()
        joined = both.pct_change().dropna().tail(corr_days)
        corr = joined.iloc[:, 0].corr(joined.iloc[:, 1]) if len(joined) >= 20 else float("nan")
        month = s[s.index <= s.index[-1] - pd.DateOffset(months=1)]
        spark = s.tail(60)
        out.append({
            "symbol": symbol, "name": name, "note": note,
            "price": _f(s.iloc[-1], 3 if symbol == "^TNX" else 2),
            "change_1d": _f((s.iloc[-1] / s.iloc[-2] - 1) * 100),
            "change_1m": _f((s.iloc[-1] / month.iloc[-1] - 1) * 100) if len(month) else None,
            "corr": _f(corr),
            "spark": [_f(v) for v in spark.values],
        })
    return out
