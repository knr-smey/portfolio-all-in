"""
cache.py - Cache shared by the web workers, the price worker and the alert bot.

Kept in PostgreSQL (see db.py), so prices and analysis prepared by the worker
are ready for every web request.
"""
from concurrent.futures import ThreadPoolExecutor
import logging
import pickle
import threading
import time
import zlib
from typing import Any, Callable

from db import connect

log = logging.getLogger("cache")

_INFLIGHT_TTL_SECONDS = 90.0


class SharedCache:
    """Thread-safe and multi-process-safe cache."""

    def __init__(self, max_bg_workers: int = 4):
        self._locks_guard = threading.Lock()
        self._key_locks: dict[str, threading.Lock] = {}
        self._executor = ThreadPoolExecutor(max_workers=max_bg_workers, thread_name_prefix="cache-bg")

    def _key_lock(self, key: str) -> threading.Lock:
        with self._locks_guard:
            lock = self._key_locks.get(key)
            if lock is None:
                lock = threading.Lock()
                self._key_locks[key] = lock
            return lock

    def ping(self) -> bool:
        """Verify the cache database is readable/writable."""
        with connect() as conn:
            conn.execute("SELECT 1")
        return True

    def get_with_ts(self, key: str) -> tuple[Any, float, float] | None:
        """Return (value, age_seconds, created_at) or None if missing."""
        with connect() as conn:
            row = conn.execute(
                "SELECT payload, created_at FROM cache WHERE key = %s", (key,)
            ).fetchone()
        if row is None:
            return None
        payload, created_at = row
        try:
            value = pickle.loads(zlib.decompress(payload))
        except Exception as exc:
            log.warning("Corrupt cache entry for %s (%s); deleting", key, exc)
            self.delete(key)
            return None
        age = max(0.0, time.time() - float(created_at))
        return value, age, float(created_at)

    def get_entry(self, key: str) -> tuple[Any, float] | None:
        """Return (value, age_seconds) or None if missing."""
        res = self.get_with_ts(key)
        if res is None:
            return None
        return res[0], res[1]

    def get(self, key: str, max_age: float | None = None) -> Any | None:
        """Return cached value if present and within max_age, else None."""
        entry = self.get_entry(key)
        if entry is None:
            return None
        value, age = entry
        if max_age is not None and age > max_age:
            return None
        return value

    def set(self, key: str, value: Any) -> float:
        """Serialize and store value; returns the stored timestamp."""
        blob = zlib.compress(pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL), level=1)
        now = time.time()
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO cache (key, payload, created_at) VALUES (%s, %s, %s)
                ON CONFLICT (key) DO UPDATE SET payload = excluded.payload, created_at = excluded.created_at
                """,
                (key, blob, now),
            )
        return now

    def delete(self, key: str) -> None:
        with connect() as conn:
            conn.execute("DELETE FROM cache WHERE key = %s", (key,))

    def clear(self) -> None:
        with connect() as conn:
            conn.execute("TRUNCATE cache, inflight")

    def _claim_inflight(self, key: str) -> bool:
        """Claim cross-process permission to refresh `key` in the background."""
        now = time.time()
        with connect() as conn:
            row = conn.execute(
                """
                INSERT INTO inflight (key, started_at) VALUES (%s, %s)
                ON CONFLICT (key) DO UPDATE SET started_at = excluded.started_at
                WHERE inflight.started_at <= %s
                RETURNING key
                """,
                (key, now, now - _INFLIGHT_TTL_SECONDS),
            ).fetchone()
        return row is not None  # no row: another process is already on it

    def _release_inflight(self, key: str) -> None:
        try:
            with connect() as conn:
                conn.execute("DELETE FROM inflight WHERE key = %s", (key,))
        except Exception:
            pass

    def _schedule_refresh(self, key: str, fetcher: Callable[[], Any]) -> None:
        if not self._claim_inflight(key):
            return

        def _run():
            try:
                with self._key_lock(key):
                    value = fetcher()
                    self.set(key, value)
            except Exception as exc:
                log.warning("Background refresh failed for %s: %s", key, exc)
            finally:
                self._release_inflight(key)

        self._executor.submit(_run)

    def get_or_fetch(
        self,
        key: str,
        max_age: float,
        fetcher: Callable[[], Any],
        *,
        refresh: bool = False,
        stale_max_age: float | None = None,
        allow_background: bool = True,
    ) -> Any:
        """
        Return cached data if fresh; serve stale data immediately while refreshing
        in the background when within `stale_max_age`; otherwise fetch under a
        single-flight per-key lock.
        """
        if not refresh:
            entry = self.get_entry(key)
            if entry is not None:
                value, age = entry
                if age <= max_age:
                    return value
                if stale_max_age is not None and age <= stale_max_age:
                    if allow_background:
                        self._schedule_refresh(key, fetcher)
                    return value

        with self._key_lock(key):
            if not refresh:
                entry = self.get_entry(key)
                if entry is not None and entry[1] <= max_age:
                    return entry[0]
            value = fetcher()
            self.set(key, value)
            return value


_default_cache: SharedCache | None = None
_default_cache_lock = threading.Lock()


def get_cache() -> SharedCache:
    """Return the process-wide SharedCache instance."""
    global _default_cache
    with _default_cache_lock:
        if _default_cache is None:
            _default_cache = SharedCache()
        return _default_cache
