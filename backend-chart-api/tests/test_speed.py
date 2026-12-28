"""Tests for the speed changes: gzip of big JSON answers and refresh timings."""
import gzip
import json
import sys
from pathlib import Path

from flask import jsonify

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
import market_service  # noqa: E402


def make_client(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "CACHE_DB_PATH", tmp_path / "cache.db")
    import app as appmod
    flask_app = appmod.create_app()
    flask_app.add_url_rule("/api/test-big", "big", lambda: jsonify({"rows": list(range(5000))}))
    flask_app.add_url_rule("/api/test-small", "small", lambda: jsonify({"ok": True}))
    return flask_app.test_client()


def test_big_json_is_gzipped(monkeypatch, tmp_path):
    client = make_client(monkeypatch, tmp_path)
    r = client.get("/api/test-big", headers={"Accept-Encoding": "gzip, deflate"})
    assert r.headers["Content-Encoding"] == "gzip"
    assert json.loads(gzip.decompress(r.data))["rows"][-1] == 4999


def test_no_gzip_when_not_asked_or_small(monkeypatch, tmp_path):
    client = make_client(monkeypatch, tmp_path)
    assert "Content-Encoding" not in client.get("/api/test-big").headers
    small = client.get("/api/test-small", headers={"Accept-Encoding": "gzip"})
    assert "Content-Encoding" not in small.headers


def test_small_timeframes_refresh_faster():
    assert market_service.prices_max_age("1m") == 20
    assert market_service.prices_max_age("3m") == 60
    assert market_service.prices_max_age("1h") == 60
    assert all(market_service.prices_max_age(tf) >= 15 for tf in config.TIMEFRAMES)
