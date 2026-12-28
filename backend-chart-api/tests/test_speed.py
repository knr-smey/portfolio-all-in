"""Tests for the speed changes: gzip of big JSON answers and refresh timings."""
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
import market_service  # noqa: E402


def make_client(database):
    import app as appmod
    api = appmod.create_app()
    api.add_api_route("/api/test-big", lambda: {"rows": list(range(5000))})
    api.add_api_route("/api/test-small", lambda: {"ok": True})
    return TestClient(api)


def test_big_json_is_gzipped(database):
    r = make_client(database).get("/api/test-big", headers={"Accept-Encoding": "gzip, deflate"})
    assert r.headers["Content-Encoding"] == "gzip"
    assert int(r.headers["Content-Length"]) < len(r.content) / 2
    assert r.json()["rows"][-1] == 4999


def test_no_gzip_when_not_asked_or_small(database):
    client = make_client(database)
    assert "Content-Encoding" not in client.get("/api/test-big", headers={"Accept-Encoding": "identity"}).headers
    small = client.get("/api/test-small", headers={"Accept-Encoding": "gzip"})
    assert "Content-Encoding" not in small.headers


def test_small_timeframes_refresh_faster():
    assert market_service.prices_max_age("1m") == 20
    assert market_service.prices_max_age("3m") == 60
    assert market_service.prices_max_age("1h") == 60
    assert all(market_service.prices_max_age(tf) >= 15 for tf in config.TIMEFRAMES)
