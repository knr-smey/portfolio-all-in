"""
cache.py - Multi-process shared cache, rate limiter, and secret key store.

Backed by SQLite in WAL mode so multiple Gunicorn workers and the background
prefetch worker share cached prices, analysis payloads, and rate-limit state
with sub-millisecond reads and zero extra infrastructure.
"""
from concurrent.futures import ThreadPoolExecutor
import logging
import os
import pickle
import secrets
import sqlite3
import threading
import time
import zlib
from pathlib import Path
from typing import Any, Callable

import config

log = logging.getLogger("cache")

_INFLIGHT_TTL_SECONDS = 90.0


class SharedCache:
    """Thread-safe and multi-process-safe SQLite WAL cache."""

    def __init__(self, db_path: Path | str | None = None, max_bg_workers: int = 4):
        self.db_path = Path(db_path) if db_path is not None else Path(config.CACHE_DB_PATH)
        self._local = threading.local()
        self._locks_guard = threading.Lock()
        self._key_locks: dict[str, threading.Lock] = {}
        self._executor = ThreadPoolExecutor(max_workers=max_bg_workers, thread_name_prefix="cache-bg")
        self._init_lock = threading.Lock()
        self._initialized = False

    def _connect(self) -> sqlite3.Connection:
        pid = os.getpid()
        conn = getattr(self._local, "conn", None)
        conn_pid = getattr(self._local, "pid", None)
        if conn is not None and conn_pid == pid:
            return conn

        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=10.0, isolation_level=None)
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA synchronous=NORMAL")
        if not self._initialized:
            with self._init_lock:
                if not self._initialized:
                    for attempt in range(5):
                        try:
                            conn.execute("PRAGMA journal_mode=WAL")
                            break
                        except sqlite3.OperationalError:
                            if attempt == 4:
                                raise
                            time.sleep(0.05)
                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS cache (
                            key TEXT PRIMARY KEY,
                            payload BLOB NOT NULL,
                            created_at REAL NOT NULL
                        )
                        """
                    )
                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS inflight (
                            key TEXT PRIMARY KEY,
                            started_at REAL NOT NULL
                        )
                        """
                    )
                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS rate_limits (
                            key TEXT PRIMARY KEY,
                            count INTEGER NOT NULL,
                            reset_at REAL NOT NULL
                        )
                        """
                    )
                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS kv_store (
                            key TEXT PRIMARY KEY,
                            value TEXT NOT NULL
                        )
                        """
                    )
                    self._initialized = True
        self._local.conn = conn
        self._local.pid = pid
        return conn

    def _key_lock(self, key: str) -> threading.Lock:
        with self._locks_guard:
            lock = self._key_locks.get(key)
            if lock is None:
                lock = threading.Lock()
                self._key_locks[key] = lock
            return lock

    def ping(self) -> bool:
        """Verify the cache database is readable/writable."""
        conn = self._connect()
        conn.execute("SELECT 1").fetchone()
        return True

    def get_with_ts(self, key: str) -> tuple[Any, float, float] | None:
        """Return (value, age_seconds, created_at) or None if missing."""
        conn = self._connect()
        row = conn.execute(
            "SELECT payload, created_at FROM cache WHERE key = ?", (key,)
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
        conn = self._connect()
        conn.execute(
            """
            INSERT INTO cache (key, payload, created_at) VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET payload = excluded.payload, created_at = excluded.created_at
            """,
            (key, blob, now),
        )
        return now

    def delete(self, key: str) -> None:
        conn = self._connect()
        conn.execute("DELETE FROM cache WHERE key = ?", (key,))

    def clear(self) -> None:
        conn = self._connect()
        conn.execute("DELETE FROM cache")
        conn.execute("DELETE FROM inflight")

    def _claim_inflight(self, key: str) -> bool:
        """Claim cross-process permission to refresh `key` in the background."""
        now = time.time()
        stale_before = now - _INFLIGHT_TTL_SECONDS
        conn = self._connect()
        conn.execute("BEGIN IMMEDIATE")
        try:
            row = conn.execute(
                "SELECT started_at FROM inflight WHERE key = ?", (key,)
            ).fetchone()
            if row is not None and float(row[0]) > stale_before:
                conn.execute("COMMIT")
                return False
            conn.execute(
                """
                INSERT INTO inflight (key, started_at) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET started_at = excluded.started_at
                """,
                (key, now),
            )
            conn.execute("COMMIT")
            return True
        except Exception:
            conn.execute("ROLLBACK")
            raise

    def _release_inflight(self, key: str) -> None:
        try:
            conn = self._connect()
            conn.execute("DELETE FROM inflight WHERE key = ?", (key,))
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

    def check_rate_limit(self, key: str, max_attempts: int, window_seconds: int) -> tuple[bool, int]:
        """
        Increment rate-limit counter for `key`.
        Returns (allowed, retry_after_seconds).
        """
        now = time.time()
        conn = self._connect()
        conn.execute("BEGIN IMMEDIATE")
        try:
            row = conn.execute(
                "SELECT count, reset_at FROM rate_limits WHERE key = ?", (key,)
            ).fetchone()
            if row is None or float(row[1]) <= now:
                reset_at = now + window_seconds
                conn.execute(
                    """
                    INSERT INTO rate_limits (key, count, reset_at) VALUES (?, 1, ?)
                    ON CONFLICT(key) DO UPDATE SET count = 1, reset_at = excluded.reset_at
                    """,
                    (key, reset_at),
                )
                conn.execute("COMMIT")
                return True, 0

            count, reset_at = int(row[0]), float(row[1])
            if count >= max_attempts:
                conn.execute("COMMIT")
                return False, max(1, int(round(reset_at - now)))

            conn.execute(
                "UPDATE rate_limits SET count = count + 1 WHERE key = ?", (key,)
            )
            conn.execute("COMMIT")
            return True, 0
        except Exception:
            conn.execute("ROLLBACK")
            raise

    def reset_rate_limit(self, key: str) -> None:
        conn = self._connect()
        conn.execute("DELETE FROM rate_limits WHERE key = ?", (key,))

    def get_or_create_secret_key(self) -> str:
        """
        Return a persistent Flask SECRET_KEY shared across all workers.
        Only used when SECRET_KEY is not explicitly provided via .env.
        """
        conn = self._connect()
        conn.execute("BEGIN IMMEDIATE")
        try:
            row = conn.execute(
                "SELECT value FROM kv_store WHERE key = 'flask_secret_key'"
            ).fetchone()
            if row is not None:
                conn.execute("COMMIT")
                return str(row[0])
            secret = secrets.token_hex(32)
            conn.execute(
                "INSERT INTO kv_store (key, value) VALUES ('flask_secret_key', ?)",
                (secret,),
            )
            conn.execute("COMMIT")
            return secret
        except Exception:
            conn.execute("ROLLBACK")
            raise


_default_cache: SharedCache | None = None
_default_cache_lock = threading.Lock()


def get_cache() -> SharedCache:
    """Return the process-wide SharedCache instance."""
    global _default_cache
    with _default_cache_lock:
        if _default_cache is None or _default_cache.db_path != Path(config.CACHE_DB_PATH):
            _default_cache = SharedCache(config.CACHE_DB_PATH)
        return _default_cache
