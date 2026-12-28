"""
Unit tests. Run with:  pytest
They use made-up (synthetic) price data, so no internet is needed.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Let the tests import the project files
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backtest import run_backtest  # noqa: E402
from config import DEFAULT_SETTINGS  # noqa: E402
from data import _flatten_columns, mark_closed_candles, resample_candles  # noqa: E402
from indicators import atr, rsi  # noqa: E402
from strategy import BUY, NONE, SELL, generate_signals, position_size, sl_tp  # noqa: E402

S = DEFAULT_SETTINGS


def make_prices(closes, start="2025-01-01", freq="h"):
    """Build an OHLC DataFrame around a list of closing prices."""
    closes = np.asarray(closes, dtype=float)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    high = np.maximum(opens, closes) + 1.0
    low = np.minimum(opens, closes) - 1.0
    index = pd.date_range(start, periods=len(closes), freq=freq, tz="UTC")
    return pd.DataFrame(
        {"Open": opens, "High": high, "Low": low, "Close": closes, "Volume": 0.0},
        index=index,
    )


def random_walk(n=1500, seed=1):
    rng = np.random.default_rng(seed)
    return make_prices(2000 + np.cumsum(rng.normal(0, 3, n)))


def uptrend_then_pullback_and_cross():
    """Long uptrend, short dip, then recovery: produces a BUY crossover at the end."""
    up = np.linspace(2000, 2600, 300)
    dip = np.linspace(2600, 2560, 15)
    recover = np.linspace(2560, 2590, 8)
    return np.concatenate([up, dip, recover])


# ---------------------------------------------------------------- indicators
def test_rsi_between_0_and_100():
    df = random_walk()
    values = rsi(df["Close"], 14).dropna()
    assert len(values) > 0
    assert values.between(0, 100).all()


def test_rsi_extremes():
    assert rsi(pd.Series(np.arange(1, 50, dtype=float))).dropna().eq(100).all()
    assert rsi(pd.Series(np.arange(50, 1, -1, dtype=float))).dropna().eq(0).all()


def test_atr_positive():
    df = random_walk()
    values = atr(df["High"], df["Low"], df["Close"], 14).dropna()
    assert len(values) > 0
    assert (values > 0).all()


# ---------------------------------------------------------------- SL / TP / size
def test_sl_below_entry_for_buy():
    sl, tp = sl_tp(BUY, 2000, 10, S)
    assert sl < 2000 < tp
    assert sl == pytest.approx(2000 - 15)
    assert tp == pytest.approx(2000 + 30)


def test_sl_above_entry_for_sell():
    sl, tp = sl_tp(SELL, 2000, 10, S)
    assert tp < 2000 < sl


def test_position_size():
    # $10,000 * 1% = $100 ; SL $20 * 100 oz = $2,000 per lot -> 0.05 lots
    assert position_size(10_000, 1, 20) == pytest.approx(0.05)
    assert position_size(10_000, 1, 0) == 0.0


def test_signal_rows_have_correct_sl_side():
    df = generate_signals(random_walk(3000, seed=7), S)
    buys = df[df["signal"] == BUY]
    sells = df[df["signal"] == SELL]
    assert len(buys) + len(sells) > 0, "random data should produce some signals"
    assert (buys["sl"] < buys["Close"]).all() and (buys["tp"] > buys["Close"]).all()
    assert (sells["sl"] > sells["Close"]).all() and (sells["tp"] < sells["Close"]).all()


# ---------------------------------------------------------------- closed candles
def test_buy_signal_found_when_candle_closed():
    df = make_prices(uptrend_then_pullback_and_cross())
    df["closed"] = True
    signals = generate_signals(df, S)
    assert (signals["signal"] == BUY).any()


def test_no_signal_on_unclosed_last_candle():
    closes = uptrend_then_pullback_and_cross()
    # Find the candle where the BUY happens and cut the data right there,
    # so the signal candle becomes the LAST (still forming) candle.
    full = make_prices(closes)
    full["closed"] = True
    buy_pos = int(np.flatnonzero(generate_signals(full, S)["signal"] == BUY)[-1])

    cut = make_prices(closes[: buy_pos + 1])
    cut["closed"] = True
    cut.iloc[-1, cut.columns.get_loc("closed")] = False   # last candle still forming
    result = generate_signals(cut, S)
    assert result["signal"].iloc[-1] == NONE

    # Without a "closed" column the last candle must also be treated as forming
    result2 = generate_signals(make_prices(closes[: buy_pos + 1]), S)
    assert result2["signal"].iloc[-1] == NONE


def test_mark_closed_candles():
    df = make_prices([1, 2, 3], start="2025-01-01 00:00", freq="h")
    now = pd.Timestamp("2025-01-01 02:30", tz="UTC")
    marked = mark_closed_candles(df, "1h", now=now)
    assert marked["closed"].tolist() == [True, True, False]


def test_daily_candle_closed_only_when_market_shut():
    # Daily data like Yahoo's: no time zone, last row labelled Tuesday 2026-11-24
    df = make_prices([1, 2, 3], start="2026-11-22", freq="D").tz_localize(None)
    df.index = pd.DatetimeIndex(["2026-11-20", "2026-11-23", "2026-11-24"])
    ny = "America/New_York"
    at = lambda s: pd.Timestamp(s, tz=ny)
    # Tuesday 12:00 NY: still trading -> not closed
    assert mark_closed_candles(df, "1d", now=at("2026-11-24 12:00"))["closed"].tolist() == [True, True, False]
    # Tuesday 17:30 NY: daily break -> closed
    assert mark_closed_candles(df, "1d", now=at("2026-11-24 17:30"))["closed"].iloc[-1]
    # A "Sunday" candle is the new session that is still forming
    df.index = pd.DatetimeIndex(["2026-11-19", "2026-11-20", "2026-11-22"])
    assert not mark_closed_candles(df, "1d", now=at("2026-11-22 23:00"))["closed"].iloc[-1]
    # Friday candle on Saturday -> closed (market shut for the weekend)
    df.index = pd.DatetimeIndex(["2026-11-18", "2026-11-19", "2026-11-20"])
    assert mark_closed_candles(df, "1d", now=at("2026-11-21 10:00"))["closed"].iloc[-1]


def test_resample_1h_to_4h():
    df = make_prices([10, 11, 12, 13, 14, 15, 16, 17], start="2025-01-01 00:00", freq="h")
    out = resample_candles(df[["Open", "High", "Low", "Close", "Volume"]], "4h")
    assert len(out) == 2
    first = out.iloc[0]
    assert first["Open"] == df["Open"].iloc[0]
    assert first["Close"] == 13
    assert first["High"] == df["High"].iloc[:4].max()
    assert first["Low"] == df["Low"].iloc[:4].min()


def test_flatten_multiindex_columns():
    cols = pd.MultiIndex.from_product([["Open", "High", "Low", "Close"], ["GC=F"]])
    df = pd.DataFrame([[1, 2, 0.5, 1.5]], columns=cols)
    assert list(_flatten_columns(df).columns) == ["Open", "High", "Low", "Close"]


# ---------------------------------------------------------------- backtest
def test_backtest_runs_and_counts():
    df = random_walk(3000, seed=7)
    df["closed"] = True
    result = run_backtest(df, S)
    assert result.num_trades == len(result.trades)
    assert 0 <= result.win_rate <= 100
    assert result.max_drawdown_r >= 0
    # Spread makes every win slightly smaller than 2R (TP is 2x the SL distance)
    assert (result.trades["result_r"] < 2).all()


def test_backtest_same_candle_sl_and_tp_counts_as_loss():
    df = make_prices(uptrend_then_pullback_and_cross())
    df["closed"] = True
    sig = generate_signals(df, S)
    entry_time = sig.index[sig["signal"] == BUY][-1]
    entry_row = sig.loc[entry_time]
    # Add one huge candle that touches both SL and TP
    big = pd.DataFrame(
        {"Open": [entry_row["Close"]], "High": [entry_row["tp"] + 5],
         "Low": [entry_row["sl"] - 5], "Close": [entry_row["Close"]],
         "Volume": [0.0], "closed": [True]},
        index=[entry_time + pd.Timedelta(hours=1)],
    )
    df2 = pd.concat([df.loc[:entry_time], big])
    result = run_backtest(df2, S)
    last = result.trades.iloc[-1]
    assert last["reason"] == "SL"
    assert last["result_r"] < -1  # full loss plus spread


def _hand_made_trade(cross_down_at=None):
    """4 candles: BUY at candle 0 (entry 100, SL 95, TP 110), then small moves."""
    idx = pd.date_range("2025-01-01", periods=4, freq="h", tz="UTC")
    df = pd.DataFrame({
        "Open":  [100, 100, 101, 99], "High": [101, 102, 102, 100],
        "Low":   [99, 99, 100, 98],   "Close": [100, 101, 101, 99],
        "closed": True, "signal": [BUY, NONE, NONE, NONE],
        "sl": [95.0, np.nan, np.nan, np.nan], "tp": [110.0, np.nan, np.nan, np.nan],
        "lots": [0.2, np.nan, np.nan, np.nan],
        "cross_up": False, "cross_down": False,
    }, index=idx)
    if cross_down_at is not None:
        df.iloc[cross_down_at, df.columns.get_loc("cross_down")] = True
    return df


def test_early_exit_when_ema_crosses_back():
    df = _hand_made_trade(cross_down_at=2)
    result = run_backtest(df, S)                      # exit_on_cross is on by default
    trade = result.trades.iloc[0]
    assert trade["reason"] == "EXIT"
    assert trade["exit"] == 101                       # closed at the candle close
    assert trade["exit_date"] == df.index[2]
    assert trade["result_r"] == pytest.approx((101 - 100 - S.cost) / 5, abs=1e-3)


def test_no_early_exit_when_switched_off():
    df = _hand_made_trade(cross_down_at=2)
    result = run_backtest(df, S.with_changes(exit_on_cross=False))
    assert result.num_trades == 0                     # trade still open (no SL/TP hit)
    assert result.open_trade["side"] == BUY


# ---------------------------------------------------------------- market status
from strategy import market_status  # noqa: E402


def _candle(trend, fast, slow, rsi_value=55.0, close=100.0, atr_value=2.0, cross_up=False, cross_down=False):
    return pd.Series({"trend": trend, "ema_fast": fast, "ema_slow": slow, "rsi": rsi_value,
                      "Close": close, "atr": atr_value, "cross_up": cross_up, "cross_down": cross_down})


def test_status_open_trade_says_hold():
    assert market_status(_candle("UP", 101, 100), S, open_side=BUY)["code"] == "HOLD_BUY"
    assert market_status(_candle("DOWN", 99, 100), S, open_side=SELL)["code"] == "HOLD_SELL"


def test_status_uptrend_already_up_says_wait():
    s = market_status(_candle("UP", 101, 100, close=101), S)
    assert s["code"] == "WAIT_UP" and "Already up – entry missed" in s["lines"]


def test_status_uptrend_too_far_mentions_chasing():
    s = market_status(_candle("UP", 105, 100, close=106, atr_value=2), S)   # 3 ATR above EMA 21
    assert any("too far" in line for line in s["lines"])


def test_status_pullback_and_downtrend_and_flat():
    assert market_status(_candle("UP", 99, 100), S)["code"] == "SETUP_BUY"
    assert market_status(_candle("DOWN", 99, 100), S)["code"] == "WAIT_DOWN"
    assert market_status(_candle("DOWN", 101, 100), S)["code"] == "SETUP_SELL"
    assert market_status(_candle("FLAT", 101, 100), S)["code"] == "NO_TREND"


def test_status_cross_blocked_by_rsi():
    s = market_status(_candle("UP", 101, 100, rsi_value=78, cross_up=True), S)
    assert s["code"] == "SKIP_BUY"


# ---------------------------------------------------------------- alert messages
import messages  # noqa: E402

ALL_CODES = [("UP", 101, 100, False), ("UP", 99, 100, False), ("DOWN", 99, 100, False),
             ("DOWN", 101, 100, False), ("FLAT", 101, 100, False), ("UP", 101, 100, True)]


def _has_khmer(text):
    return any("ក" <= ch <= "៿" for ch in text)


@pytest.mark.parametrize("lang", ["km", "en"])
def test_every_status_message_builds(lang):
    for trend, fast, slow, cross in ALL_CODES:
        c = _candle(trend, fast, slow, rsi_value=80 if cross else 55, cross_up=cross)
        c.name = pd.Timestamp("2026-11-23 10:00")
        st = market_status(c, S)
        text = messages.status(st, c, "1h", S, lang)
        assert "(1h)" in text and _has_khmer(text) == (lang == "km")
    for side in (BUY, SELL):
        st = market_status(_candle("UP", 101, 100), S, open_side=side)
        assert messages.status(st, c, "1h", S, lang)


@pytest.mark.parametrize("lang", ["km", "en"])
def test_trade_messages_build(lang):
    c = _candle("UP", 101, 100)
    c.name = pd.Timestamp("2026-11-23 10:00")
    text = messages.entry({"side": BUY, "entry": 3609.5, "sl": 3606.4, "tp": 3613.6, "lots": 0.3}, c, "1h", lang)
    assert "3609.50" in text and _has_khmer(text) == (lang == "km")
    for reason in ("TP", "SL", "EXIT"):
        t = {"side": "SELL", "reason": reason, "entry": 3609.5, "exit": 3600.0, "result_r": 1.5,
             "exit_date": pd.Timestamp("2026-11-23 12:00")}
        assert "+1.50R" in messages.exit_(t, "1h", lang)


def test_last_candle_waits_for_delayed_data():
    # 1h candle 02:00-03:00. Yahoo data is ~10 min late, so at 03:05 the candle
    # is NOT closed yet; at 03:15 it is.
    df = make_prices([1, 2, 3], start="2025-01-01 00:00", freq="h")
    at = lambda s: pd.Timestamp(s, tz="UTC")
    assert mark_closed_candles(df, "1h", now=at("2025-01-01 03:05"))["closed"].tolist() == [True, True, False]
    assert mark_closed_candles(df, "1h", now=at("2025-01-01 03:15"))["closed"].tolist() == [True, True, True]
