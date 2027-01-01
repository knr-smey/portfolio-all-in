"""
Tests for the shared cache, background worker, market_service,
and the public API endpoints. Synthetic/mocked data only (no internet).
"""
from concurrent.futures import ThreadPoolExecutor
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app as app_module  # noqa: E402
import alert_bot  # noqa: E402
import analysis  # noqa: E402
from cache import SharedCache  # noqa: E402
import config  # noqa: E402
from data import DataError  # noqa: E402
from db import connect  # noqa: E402
import market_service  # noqa: E402
import worker  # noqa: E402


def _ohlcv(n: int = 320, freq: str = "h", start: str = "2025-01-01", tz: str | None = "UTC"):
    rng = np.random.default_rng(42)
    closes = 2500.0 + np.cumsum(rng.normal(0, 3.0, n))
    opens = np.concatenate([[closes[0]], closes[:-1]])
    highs = np.maximum(opens, closes) + 2.0
    lows = np.minimum(opens, closes) - 2.0
    if freq == "D":
        idx = pd.bdate_range(start, periods=n)
    else:
        idx = pd.date_range(start, periods=n, freq=freq, tz=tz)
    return pd.DataFrame(
        {
            "Open": opens,
            "High": highs,
            "Low": lows,
            "Close": closes,
            "Volume": np.full(n, 100.0),
            "closed": True,
        },
        index=idx,
    )


def _mock_loaders(monkeypatch, calls=None):
    """Patch market_service's data loaders with fast synthetic DataFrames."""
    calls = calls if calls is not None else []
    intraday = _ohlcv(320, freq="h")
    daily = _ohlcv(400, freq="D", start="2023-01-01", tz=None)[["Open", "High", "Low", "Close"]]
    market_syms = [m[0] for m in analysis.RELATED_MARKETS]
    closes = pd.DataFrame(
        {sym: daily["Close"].values * (1.0 + i * 0.01) for i, sym in enumerate(market_syms)},
        index=daily.index,
    )

    def fake_load_prices(symbol, timeframe, basis=None):
        calls.append(("prices", symbol, timeframe))
        return intraday.copy()

    def fake_load_live_bar(symbol, basis=None):
        calls.append(("live", symbol))
        return intraday.iloc[-1]

    def fake_load_daily(symbol, period="10y", basis=None):
        calls.append(("daily", symbol, period))
        return daily.copy()

    def fake_load_closes(symbols, period="1y"):
        calls.append(("markets", tuple(symbols), period))
        return closes.copy()

    monkeypatch.setattr(market_service, "load_prices", fake_load_prices)
    monkeypatch.setattr(market_service, "load_live_bar", fake_load_live_bar)
    monkeypatch.setattr(market_service, "load_daily", fake_load_daily)
    monkeypatch.setattr(market_service, "load_closes", fake_load_closes)
    return calls


# ---------------------------------------------------------------- SharedCache
def test_shared_cache_across_worker_instances(database):
    worker1 = SharedCache()
    worker2 = SharedCache()

    df = _ohlcv(50)
    worker1.set("prices:GC=F:1h", df)

    got = worker2.get("prices:GC=F:1h", max_age=60)
    assert got is not None
    assert len(got) == 50
    assert got["Close"].iloc[-1] == pytest.approx(df["Close"].iloc[-1])


def test_shared_cache_stale_while_revalidate(database):
    cache = SharedCache()
    cache.set("k", "old-value")
    # Age entry by 10 seconds directly in the database
    with connect() as conn:
        conn.execute("UPDATE cache SET created_at = %s WHERE key = 'k'", (time.time() - 10,))

    started = threading.Event()
    release = threading.Event()

    def slow_fetch():
        started.set()
        release.wait(timeout=2.0)
        return "new-value"

    # Should return stale immediately without blocking on slow_fetch
    t0 = time.perf_counter()
    val = cache.get_or_fetch("k", max_age=2, fetcher=slow_fetch, stale_max_age=60)
    elapsed = time.perf_counter() - t0
    assert val == "old-value"
    assert elapsed < 0.2
    assert started.wait(timeout=1.0)

    release.set()
    # Wait briefly for background thread to persist "new-value"
    deadline = time.time() + 2.0
    while time.time() < deadline:
        if cache.get("k", max_age=5) == "new-value":
            break
        time.sleep(0.02)
    assert cache.get("k", max_age=5) == "new-value"


def test_shared_cache_single_flight_cold_miss(database):
    cache = SharedCache()
    count = 0
    lock = threading.Lock()

    def fetch():
        nonlocal count
        time.sleep(0.05)
        with lock:
            count += 1
        return "computed"

    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda _: cache.get_or_fetch("cold", 60, fetch), range(5)))

    assert results == ["computed"] * 5
    assert count == 1


def test_only_one_process_refreshes_a_key(database):
    first, second = SharedCache(), SharedCache()
    assert first._claim_inflight("k")
    assert not second._claim_inflight("k")
    with connect() as conn:  # the first one crashed long ago
        conn.execute("UPDATE inflight SET started_at = started_at - 1000")
    assert second._claim_inflight("k")
    second._release_inflight("k")
    assert first._claim_inflight("k")


def test_sent_alerts_are_remembered(database):
    assert alert_bot.load_sent() == {}
    alert_bot.save_sent({"BTCUSD_1h_entry": "2026-12-28T01:00:00+00:00", "BTCUSD_1h_status": "WAIT_UP"})
    alert_bot.save_sent({"BTCUSD_1h_status": "NO_TREND"})
    assert alert_bot.load_sent() == {"BTCUSD_1h_entry": "2026-12-28T01:00:00+00:00", "BTCUSD_1h_status": "NO_TREND"}


# ---------------------------------------------------- worker & market_service
def test_worker_warms_cache_and_web_serves_without_yahoo(database, monkeypatch):
    cache = SharedCache()
    calls = _mock_loaders(monkeypatch)

    state = {}
    worker.run_cycle(
        state,
        cache=cache,
        symbols=["GC=F"],
        timeframes=["15m", "1h", "4h", "1d"],
    )
    assert len(calls) > 0
    calls_after_warm = len(calls)

    # Subsequent reads through market_service must NOT call Yahoo loaders
    settings = config.DEFAULT_SETTINGS.with_changes(symbol="GC=F", timeframe="1h")
    data_payload = market_service.get_data_payload(settings, cache=cache)
    analysis_payload = market_service.get_analysis_payload(settings, cache=cache)
    live_payload = market_service.get_live_payload("GC=F", cache=cache)

    assert len(calls) == calls_after_warm
    assert data_payload["symbol"] == "GC=F"
    assert len(data_payload["chart"]["candles"]) == 320
    assert set(data_payload["chart"]["patterns"]) == {"formation", "shape"}
    assert analysis_payload["symbol"] == "GC=F"
    assert len(analysis_payload["timeframes"]) == 4
    assert "close" in live_payload


def test_worker_survives_partial_download_error(database, monkeypatch):
    cache = SharedCache()
    _mock_loaders(monkeypatch)

    def fail_markets(symbols, period="1y"):
        raise DataError("Yahoo timeout")

    monkeypatch.setattr(market_service, "load_closes", fail_markets)

    state = {}
    worker.run_cycle(state, cache=cache, symbols=["GC=F"], timeframes=["1h"])
    assert cache.get("worker:heartbeat") is not None
    assert cache.get("live:GC=F") is not None


def test_validate_symbol():
    assert market_service.validate_symbol(" gc=f ") == "GC=F"
    assert market_service.validate_symbol("^TNX") == "^TNX"
    assert market_service.validate_symbol("DX-Y.NYB") == "DX-Y.NYB"
    with pytest.raises(ValueError):
        market_service.validate_symbol("GC=F;DROP")


# --------------------------------------------------------- Chart API
@pytest.fixture
def client(database, monkeypatch):
    _mock_loaders(monkeypatch)
    return TestClient(app_module.create_app())


def test_public_endpoints(client):
    assert client.get("/health").status_code == 200
    data = client.get("/api/chart/data?symbol=BTCUSD&timeframe=1h")
    assert data.status_code == 200
    assert data.json()["chart"]["candles"]
    assert client.get("/api/chart/live?symbol=XAUUSD").status_code == 200
    assert client.get("/api/chart/analysis").status_code == 200


@pytest.mark.parametrize("path", [
    "/api/chart/data?timeframe=99m",
    "/api/chart/data?symbol=AAPL",
    "/api/chart/live?symbol=GC=F",
    "/api/chart/analysis?symbol=BAD!SYM",
])
def test_unknown_markets_and_timeframes_are_refused(client, path):
    assert client.get(path).status_code == 400


def test_other_settings_are_ignored(client):
    """Visitors must not be able to fill the cache with their own settings."""
    normal = client.get("/api/chart/data?timeframe=1h").json()
    custom = client.get("/api/chart/data?timeframe=1h&account=5&sl=9&refresh=1").json()
    assert custom["metrics"]["lots_now"] == normal["metrics"]["lots_now"]
    with connect() as conn:
        keys = [k for (k,) in conn.execute("SELECT key FROM cache")]
    assert len([k for k in keys if k.startswith("data:")]) == 1


def test_private_routes_are_gone(client):
    assert client.post("/api/telegram-test").status_code == 404
    assert client.get("/login").status_code == 404


def test_data_errors_hide_the_reason(client, monkeypatch):
    def fail(*_args, **_kwargs):
        raise DataError("secret-source.example failed")

    monkeypatch.setattr(market_service, "get_data_payload", fail)
    res = client.get("/api/chart/data")
    assert res.status_code == 503
    assert "secret-source" not in res.text
