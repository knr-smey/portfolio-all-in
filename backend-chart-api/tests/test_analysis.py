"""
Tests for analysis.py and the new indicators. Synthetic data only (no internet).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import analysis  # noqa: E402
from config import DEFAULT_SETTINGS  # noqa: E402
from indicators import adx, bollinger, macd, stochastic  # noqa: E402
from strategy import generate_signals  # noqa: E402


def daily_prices(closes, start="2020-01-01"):
    closes = np.asarray(closes, dtype=float)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    index = pd.bdate_range(start, periods=len(closes))
    return pd.DataFrame({"Open": opens, "High": np.maximum(opens, closes) + 2,
                         "Low": np.minimum(opens, closes) - 2, "Close": closes}, index=index)


def rising(n=400):
    return daily_prices(2000 + np.arange(n) * 2.0)


def falling(n=400):
    return daily_prices(3000 - np.arange(n) * 2.0)


def wave(n=1500, seed=3):
    rng = np.random.default_rng(seed)
    return daily_prices(2000 + np.cumsum(rng.normal(0, 10, n)) + 200 * np.sin(np.arange(n) / 40))


# ---- indicators ------------------------------------------------------------
def test_macd_positive_in_uptrend():
    m = macd(rising()["Close"]).iloc[-1]
    assert m["macd"] > 0


def test_bollinger_order():
    bb = bollinger(wave()["Close"]).dropna()
    assert (bb["upper"] >= bb["mid"]).all() and (bb["mid"] >= bb["lower"]).all()


def test_stochastic_range():
    d = wave()
    k = stochastic(d["High"], d["Low"], d["Close"])["k"].dropna()
    assert k.between(0, 100).all()


def test_adx_direction():
    d = rising()
    a = adx(d["High"], d["Low"], d["Close"]).iloc[-1]
    assert a["plus_di"] > a["minus_di"] and a["adx"] > 20


# ---- rating ----------------------------------------------------------------
@pytest.mark.parametrize("score,label", [(1, "STRONG BUY"), (0.3, "BUY"), (0, "NEUTRAL"),
                                         (-0.3, "SELL"), (-0.8, "STRONG SELL")])
def test_rating_label(score, label):
    assert analysis.rating_label(score) == label


def test_rating_up_and_down():
    up, down = analysis.technical_rating(rising()), analysis.technical_rating(falling())
    assert up["score"] > 0.3 and down["score"] < -0.3
    assert up["buy"] + up["sell"] + up["neutral"] == len(up["averages"]["items"]) + len(up["oscillators"]["items"])


def test_rating_needs_data():
    with pytest.raises(ValueError):
        analysis.technical_rating(rising(10))


def test_timeframe_summary_and_bias():
    d = wave().assign(Volume=0.0, closed=True)
    row = analysis.timeframe_summary(generate_signals(d, DEFAULT_SETTINGS))
    assert row["trend"] in {"UP", "DOWN", "FLAT"} and -1 <= row["rating"] <= 1
    rows = [{"timeframe": "15m", "rating": 1.0, "trend": "UP"}, {"timeframe": "1d", "rating": -1.0, "trend": "DOWN"}]
    bias = analysis.overall_bias(rows)
    assert bias["score"] == pytest.approx((1 * 1 - 1 * 4) / 5)   # daily weighs 4x


# ---- levels ----------------------------------------------------------------
def test_pivot_points():
    p = analysis.pivot_points(110, 90, 100)
    assert p["P"] == 100 and p["R1"] == 110 and p["S1"] == 90 and p["R2"] == 120 and p["S2"] == 80


def test_key_levels_sides():
    d = wave()
    price = float(d["Close"].iloc[-1])
    lv = analysis.key_levels(d, price)
    assert all(x["price"] > price for x in lv["resistance"])
    assert all(x["price"] < price for x in lv["support"])
    assert lv["low_52w"] <= price <= lv["high_52w"] and 0 <= lv["range_pos"] <= 100


def test_key_levels_uses_finished_day():
    d = wave()
    assert analysis.key_levels(d, 2000, last_closed=True)["pivot_from"] == d.index[-1].strftime("%Y-%m-%d")
    assert analysis.key_levels(d, 2000, last_closed=False)["pivot_from"] == d.index[-2].strftime("%Y-%m-%d")


# ---- statistics ------------------------------------------------------------
def test_period_returns():
    close = pd.Series([100.0, 110.0], index=pd.to_datetime(["2024-01-02", "2024-01-03"]))
    r = {x["period"]: x["change_pct"] for x in analysis.period_returns(close)}
    assert r["1D"] == 10.0 and r["1Y"] is None


def test_seasonality_shape():
    s = analysis.statistics(wave())
    assert len(s["seasonality"]["months"]) == 12 and len(s["seasonality"]["weekdays"]) == 5
    assert s["volatility_state"] in {"HIGH", "LOW", "NORMAL"}


def test_related_markets_correlation():
    d = wave()
    gold = d["Close"]
    closes = pd.DataFrame({"SI=F": gold * 0.02, "DX-Y.NYB": 10000 / gold})
    out = {m["symbol"]: m for m in analysis.related_markets(gold, closes)}
    assert out["SI=F"]["corr"] > 0.99          # same moves -> +1
    assert out["DX-Y.NYB"]["corr"] < -0.9      # opposite moves -> about -1
    assert len(out["SI=F"]["spark"]) == 60
