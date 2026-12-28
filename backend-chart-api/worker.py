"""
worker.py - Background cache warmer for the chart page.

Continuously refreshes price data into SharedCache so web requests
served by Gunicorn workers return immediately without waiting on Yahoo.
It also runs the real-time price feed (live_feed.py) in a background thread.

Run:
    python worker.py
    python worker.py --once
"""
import argparse
import logging
import signal
import threading
import time

from cache import SharedCache, get_cache
import config
from config import DEFAULT_SETTINGS
import live_feed
import market_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s [worker] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("worker")


def _refresh_live(symbol: str, cache: SharedCache) -> bool:
    try:
        market_service.get_live_payload(
            symbol, refresh=True, cache=cache, allow_background=False
        )
        return True
    except Exception as exc:
        log.warning("Live bar refresh failed for %s: %s", symbol, exc)
        return False


def _refresh_timeframe(symbol: str, tf: str, cache: SharedCache) -> bool:
    try:
        settings = DEFAULT_SETTINGS.with_changes(symbol=symbol, timeframe=tf)
        market_service.get_data_payload(
            settings, refresh=True, cache=cache, allow_background=False
        )
        return True
    except Exception as exc:
        log.warning("Price/data refresh failed for %s (%s): %s", symbol, tf, exc)
        return False


def _refresh_daily(symbol: str, cache: SharedCache) -> bool:
    try:
        market_service.get_daily(
            symbol, refresh=True, cache=cache, allow_background=False
        )
        return True
    except Exception as exc:
        log.warning("Daily refresh failed for %s: %s", symbol, exc)
        return False


def _refresh_markets(cache: SharedCache) -> bool:
    try:
        market_service.get_markets(refresh=True, cache=cache, allow_background=False)
        return True
    except Exception as exc:
        log.warning("Related markets refresh failed: %s", exc)
        return False


def _refresh_analysis(symbol: str, cache: SharedCache) -> bool:
    try:
        settings = DEFAULT_SETTINGS.with_changes(symbol=symbol)
        payload = market_service.build_analysis_payload(
            settings, refresh=False, cache=cache, allow_background=False
        )
        key = f"analysis:{settings.symbol}:{settings.sl_atr_mult}:{settings.tp_atr_mult}"
        cache.set(key, payload)
        return True
    except Exception as exc:
        log.warning("Analysis build failed for %s: %s", symbol, exc)
        return False


def run_cycle(
    state: dict[str, float],
    cache: SharedCache | None = None,
    symbols: list[str] | None = None,
    timeframes: list[str] | None = None,
    now: float | None = None,
) -> None:
    """Run any refresh tasks whose schedule interval has elapsed."""
    cache = cache or get_cache()
    symbols = symbols or config.PREFETCH_SYMBOLS
    timeframes = timeframes or config.PREFETCH_TIMEFRAMES
    t = time.time() if now is None else now

    def due(task_key: str, interval: float) -> bool:
        last = state.get(task_key)
        return last is None or (t - last) >= interval

    if due("markets", config.MARKETS_CACHE_SECONDS):
        _refresh_markets(cache)
        state["markets"] = t

    for symbol in symbols:
        if due(f"live:{symbol}", config.LIVE_REFRESH_SECONDS):
            _refresh_live(symbol, cache)
            state[f"live:{symbol}"] = t

        tf_updated = False
        for tf in timeframes:
            interval = max(15.0, market_service.prices_max_age(tf))
            if due(f"tf:{symbol}:{tf}", interval):
                if _refresh_timeframe(symbol, tf, cache):
                    tf_updated = True
                state[f"tf:{symbol}:{tf}"] = t

        if due(f"daily:{symbol}", config.DAILY_CACHE_SECONDS):
            if _refresh_daily(symbol, cache):
                tf_updated = True
            state[f"daily:{symbol}"] = t

        if tf_updated or due(f"analysis:{symbol}", config.ANALYSIS_CACHE_SECONDS):
            _refresh_analysis(symbol, cache)
            state[f"analysis:{symbol}"] = t

    cache.set("worker:heartbeat", t)


def main():
    parser = argparse.ArgumentParser(description="Chart price worker")
    parser.add_argument("--once", action="store_true", help="warm the cache once and exit")
    parser.add_argument("--no-live", action="store_true", help="do not start the real-time feed")
    args = parser.parse_args()

    stop_event = threading.Event()

    def _stop(signum, _frame):
        log.info("Received signal %s, shutting down worker...", signum)
        stop_event.set()

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)

    cache = get_cache()
    state: dict[str, float] = {}
    if not args.once and not args.no_live:
        live_feed.start_in_thread(stop_event)
    log.info(
        "Starting cache worker (symbols=%s, timeframes=%s, db=%s)",
        ",".join(config.PREFETCH_SYMBOLS),
        ",".join(config.PREFETCH_TIMEFRAMES),
        cache.db_path,
    )

    while not stop_event.is_set():
        try:
            run_cycle(state, cache=cache)
        except Exception as exc:
            log.error("Worker cycle failed: %s: %s", type(exc).__name__, exc)

        if args.once:
            break
        stop_event.wait(1.0)

    log.info("Worker stopped.")


if __name__ == "__main__":
    main()
