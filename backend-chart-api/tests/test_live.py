"""Tests for the real-time feed pieces: candle builder, live store, spot gold merge, BTC."""
import asyncio
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
import data  # noqa: E402
import market_service  # noqa: E402
from assets import ASSETS, lot_size  # noqa: E402
import live_stream  # noqa: E402
from live_feed import BinanceSource, CandleBuilder, FinnhubSource  # noqa: E402
from live_store import get_store  # noqa: E402
from strategy import position_size  # noqa: E402

NY = "America/New_York"


@pytest.fixture
def store(database):
    return get_store()


def test_candle_builder_folds_ticks_into_minutes(store):
    b = CandleBuilder(store)
    t0 = 1_800_000_000_000 // 60000 * 60000          # start of a minute, in ms
    for offset, price in [(0, 10.0), (5_000, 12.0), (20_000, 9.0), (59_000, 11.0), (61_000, 11.5)]:
        b.add("XAUUSD", price, t0 + offset)
    b.flush()
    bars = store.bars("XAUUSD")
    assert len(bars) == 2
    first = bars.iloc[0]
    assert (first["Open"], first["High"], first["Low"], first["Close"]) == (10.0, 12.0, 9.0, 11.0)
    assert bars.iloc[1]["Close"] == 11.5
    last = store.last("XAUUSD")
    assert last["price"] == 11.5 and last["t"] == t0 // 1000 + 60


def test_candle_builder_continues_current_minute_after_restart(store):
    now_ms = int(time.time() * 1000)
    b = CandleBuilder(store)
    b.add("BTCUSD", 100.0, now_ms)
    b.flush()
    b2 = CandleBuilder(store)
    b2.seed("BTCUSD")
    b2.add("BTCUSD", 90.0, now_ms + 1)
    b2.flush()
    last = store.last("BTCUSD")
    if last["t"] == now_ms // 60000 * 60:              # still the same minute
        assert last["open"] == 100.0 and last["low"] == 90.0


def test_mark_closed_always_open_daily():
    idx = pd.date_range("2026-12-24", periods=2, freq="D", tz="UTC")
    df = pd.DataFrame({"Open": 1.0, "High": 1.0, "Low": 1.0, "Close": 1.0}, index=idx)
    at = pd.Timestamp("2026-12-25 12:00", tz="UTC")
    assert data.mark_closed_candles(df, "1d", now=at, always_open=True)["closed"].tolist() == [True, False]
    at = pd.Timestamp("2026-12-26 00:00:05", tz="UTC")
    assert data.mark_closed_candles(df, "1d", now=at, delay=data.LIVE_DELAY,
                                    always_open=True)["closed"].tolist() == [True, True]


def test_load_binance_builds_missing_timeframes(monkeypatch):
    start = 1_798_000_000_000 // 60000 * 60000
    rows = [[start + i * 60000, "1", str(2 + i), "0.5", str(1 + i), "3"] for i in range(10)]
    monkeypatch.setattr(data, "_binance_get", lambda params: rows if "endTime" not in params else [])
    df = data.load_binance("BTCUSDT", "2m", candles=5)
    assert len(df) in (5, 6)                            # depends on where the minute falls
    assert df.index.tz is not None
    assert df["Close"].iloc[-1] == 10.0


def test_spot_gold_uses_live_candles_and_shifts_futures(store, monkeypatch):
    # Futures: 15-minute candles at 2010, last one 2 hours ago (Yahoo is late)
    end = pd.Timestamp.now(tz=NY).floor("15min") - pd.Timedelta(hours=2)
    idx = pd.date_range(end=end, periods=40, freq="15min")
    fut = pd.DataFrame({"Open": 2010.0, "High": 2012.0, "Low": 2008.0, "Close": 2010.0,
                        "Volume": 0.0}, index=idx)
    monkeypatch.setattr(data, "_yahoo_prices", lambda symbol, tf: fut.copy())

    # Live feed recorded spot minutes for the last 3 hours at 1990 (= futures - $20)
    first_min = int((pd.Timestamp.now(tz="UTC").floor("15min") - pd.Timedelta(hours=3)).timestamp())
    now_min = int(time.time()) // 60 * 60
    bars = [(t, 1990.0, 1991.0, 1989.0, 1990.0, 5) for t in range(first_min, now_min + 60, 60)]
    store.save("XAUUSD", bars, 1990.0, now_min * 1000)

    df, real_time = data._spot_prices(ASSETS["XAUUSD"], "15m", basis=20.0)
    assert real_time
    assert df.index.is_unique and df.index.is_monotonic_increasing
    assert df["Close"].iloc[0] == pytest.approx(1990.0)                 # futures moved by $20
    recorded_from = pd.Timestamp(first_min, unit="s", tz="UTC").tz_convert(NY)
    live_part = df[df.index >= recorded_from]
    assert (live_part["High"] == 1991.0).all()                          # real spot candles
    assert df.index[-1] >= pd.Timestamp.now(tz=NY).floor("15min") - pd.Timedelta(minutes=15)


def test_spot_gold_without_feed_is_futures_moved_by_basis(store, monkeypatch):
    idx = pd.date_range(end=pd.Timestamp.now(tz=NY).floor("h"), periods=5, freq="h")
    fut = pd.DataFrame({"Open": 5.0, "High": 6.0, "Low": 4.0, "Close": 5.0, "Volume": 0.0}, index=idx)
    monkeypatch.setattr(data, "_yahoo_prices", lambda symbol, tf: fut.copy())
    df, real_time = data._spot_prices(ASSETS["XAUUSD"], "1h", basis=1.5)
    assert not real_time
    assert np.allclose(df["Close"], 3.5)


def test_live_payload_prefers_feed(store):
    now_ms = int(time.time() * 1000)
    minute = now_ms // 60000 * 60
    store.save("BTCUSD", [(minute, 100.0, 105.0, 99.0, 104.0, 3)], 104.0, now_ms)
    store.heartbeat(["BTCUSD", "XAUUSD"])
    payload = market_service.get_live_payload("BTCUSD")
    assert payload["source"] == "live"
    assert payload["close"] == 104.0 and payload["delay_min"] == 0.0
    # Gold has no ticks for hours (weekend) while the feed runs -> large delay = "Market closed"
    old_ms = now_ms - 5 * 3600 * 1000
    store.save("XAUUSD", [(old_ms // 60000 * 60, 1.0, 1.0, 1.0, 1.0, 1)], 1.0, old_ms)
    gold = market_service.get_live_payload("XAUUSD")
    assert gold["source"] == "live" and gold["delay_min"] > 30


def test_gold_without_its_own_feed_is_not_live(store):
    """Bitcoin running (no key needed) says nothing about gold (needs a Finnhub key)."""
    now_ms = int(time.time() * 1000)
    store.save("XAUUSD", [(now_ms // 60000 * 60, 1.0, 1.0, 1.0, 1.0, 1)], 1.0, now_ms)
    store.heartbeat(["BTCUSD"])
    assert market_service._feed_live_payload("XAUUSD") is None


def test_sources_read_their_trades():
    trade = {"stream": "btcusdt@aggTrade", "data": {"e": "aggTrade", "s": "BTCUSDT", "p": "48868.73", "T": 5}}
    assert BinanceSource().ticks(trade) == [("BTCUSD", 48868.73, 5)]
    assert BinanceSource().ticks({"result": None}) == []
    finnhub = {"type": "trade", "data": [{"s": "OANDA:XAU_USD", "p": 4000.5, "t": 7},
                                         {"s": "BINANCE:BTCUSDT", "p": 1, "t": 7}]}
    assert FinnhubSource("key").ticks(finnhub) == [("XAUUSD", 4000.5, 7)]     # Bitcoin comes from Binance
    assert FinnhubSource("key").ticks({"type": "ping"}) == []


def test_saved_price_is_pushed_to_viewers(store, monkeypatch):
    monkeypatch.setattr(live_stream, "CHECK_SECONDS", 30)     # only a notification can be this fast
    now_ms = int(time.time() * 1000)

    def save(price):
        store.save("BTCUSD", [(now_ms // 60000 * 60, price, price, price, price, 1)], price, now_ms)

    async def run():
        stream = live_stream.LiveStream()
        viewer = stream.watch("BTCUSD")
        assert '"close": 100.0' in await asyncio.wait_for(anext(viewer), 5)
        await asyncio.sleep(1)                                # let it start listening
        await asyncio.to_thread(save, 101.0)
        assert '"close": 101.0' in await asyncio.wait_for(anext(viewer), 5)
        await viewer.aclose()
        assert not stream.viewers["BTCUSD"]
        await stream.close()

    save(100.0)
    store.heartbeat(["BTCUSD"])
    asyncio.run(run())


def test_lot_size_per_asset():
    assert lot_size("XAUUSD") == 100 and lot_size("BTCUSD") == 1 and lot_size("GC=F") == 100
    assert position_size(10_000, 1, 500, lot_size("BTCUSD")) == pytest.approx(0.2)


# ---- Bitcoin as the main market ---------------------------------------------
def test_spread_follows_the_market_unless_set():
    from config import DEFAULT_SETTINGS as d
    assert d.with_changes(symbol="XAUUSD").cost == 0.40
    assert d.with_changes(symbol="BTCUSD").cost == ASSETS["BTCUSD"].spread
    assert d.with_changes(symbol="BTCUSD", spread=5).cost == 5
    assert d.with_changes(symbol="BTCUSD", spread=0).cost == 0


@pytest.mark.parametrize("lang", ["en", "km"])
def test_alerts_name_the_market(lang):
    import messages
    from assets import short_name
    candle = pd.Series({"trend": "UP", "rsi": 55.0}, name=pd.Timestamp("2026-01-01"))
    trade = {"side": 1, "entry": 100.0, "sl": 90.0, "tp": 120.0, "lots": 0.1}
    text = messages.entry(trade, candle, "1h", lang, short_name("BTCUSD"))
    assert "BUY BTC" in text and "GOLD" not in text and "មាស" not in text
    for reason in ("TP", "SL", "EXIT"):
        closed = {**trade, "exit": 120.0, "reason": reason, "result_r": 2.0,
                  "exit_date": pd.Timestamp("2026-01-01")}
        assert "BUY BTC" in messages.exit_(closed, "1h", lang, "BTC")


def test_bitcoin_statistics_use_seven_days():
    import analysis
    idx = pd.date_range("2024-01-01", periods=800, freq="D")
    step = pd.Series([1.01 if i % 2 else 0.995 for i in range(800)], index=idx)
    close = 100 * step.cumprod()
    df = pd.DataFrame({"Open": close, "High": close * 1.01, "Low": close * 0.99, "Close": close})
    names = lambda d: [w["name"] for w in analysis.statistics(d)["seasonality"]["weekdays"]]  # noqa: E731
    assert names(df)[-2:] == ["Sat", "Sun"]
    assert names(df[df.index.day_of_week < 5])[-1] == "Fri"


def test_bitcoin_related_markets_match_weekdays():
    import numpy as np
    import analysis
    idx = pd.date_range("2025-01-01", periods=200, freq="D")
    btc = pd.Series(100 * np.exp(np.random.default_rng(1).normal(0, 0.02, 200).cumsum()), index=idx)
    stocks = btc[btc.index.day_of_week < 5] * 2      # same prices, but closed on weekends
    out = analysis.related_markets(btc, pd.DataFrame({"^IXIC": stocks}), analysis.related_for("BTCUSD"))
    assert out[0]["corr"] == pytest.approx(1.0)
