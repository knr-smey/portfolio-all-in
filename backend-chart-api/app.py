"""
app.py - The chart API behind /tools/chart.

Routes (all read-only, no login: the page is public):
  - "/health"         healthcheck for Docker
  - "/api/data"       candles, indicators, signal and backtest
  - "/api/analysis"   ratings, key levels, statistics, related markets
  - "/api/live"       newest price

Visitors never reach this server directly: the website passes requests on
(server/api/chart/[view].get.ts). Only the known markets and timeframes are
accepted, so visitors can't fill the cache or make us download anything else.

Run in production:  gunicorn -c gunicorn.conf.py app:app
Run locally:        python app.py
"""
import gzip
import logging
import os

from flask import Flask, jsonify, request

from assets import ASSETS
from cache import get_cache
from config import DEFAULT_SETTINGS, TIMEFRAMES
from data import DataError
import market_service

PORT = int(os.getenv("PORT", "8001"))
log = logging.getLogger("app")


def read_symbol() -> str:
    symbol = request.args.get("symbol", DEFAULT_SETTINGS.symbol).strip().upper()
    if symbol not in ASSETS:
        raise ValueError("Unknown market")
    return symbol


def read_settings():
    """Market and timeframe from the query string; everything else is fixed."""
    timeframe = request.args.get("timeframe", DEFAULT_SETTINGS.timeframe)
    if timeframe not in TIMEFRAMES:
        raise ValueError("Unknown timeframe")
    return DEFAULT_SETTINGS.with_changes(symbol=read_symbol(), timeframe=timeframe)


def _gzip(response):
    """Compress big JSON answers (the 1-minute chart is ~1.7 MB, about 10x smaller gzipped)."""
    if (response.status_code != 200 or response.direct_passthrough
            or "gzip" not in request.headers.get("Accept-Encoding", "")
            or response.headers.get("Content-Encoding")
            or response.mimetype != "application/json"):
        return response
    body = response.get_data()
    if len(body) < 2048:
        return response
    response.set_data(gzip.compress(body, compresslevel=5))
    response.headers["Content-Encoding"] = "gzip"
    response.headers["Vary"] = "Accept-Encoding"
    return response


def create_app() -> Flask:
    flask_app = Flask(__name__, static_folder=None)

    @flask_app.after_request
    def _finish(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Cache-Control", "no-store")
        return _gzip(response)

    @flask_app.errorhandler(ValueError)
    def _bad_request(exc):
        return jsonify({"error": str(exc)}), 400

    @flask_app.errorhandler(DataError)
    def _no_data(exc):
        # The reason can name our data sources: keep it in the log only
        log.warning("No data for %s: %s", request.full_path, exc)
        return jsonify({"error": "Market data is not available right now"}), 503

    @flask_app.get("/health")
    def health():
        try:
            get_cache().ping()
            return jsonify({"status": "ok"})
        except Exception:
            return jsonify({"status": "error"}), 503

    @flask_app.get("/api/data")
    def api_data():
        return jsonify(market_service.get_data_payload(read_settings()))

    @flask_app.get("/api/analysis")
    def api_analysis():
        return jsonify(market_service.get_analysis_payload(read_settings()))

    @flask_app.get("/api/live")
    def api_live():
        return jsonify(market_service.get_live_payload(read_symbol()))

    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PORT, debug=False)
