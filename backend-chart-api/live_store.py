"""
live_store.py - 1-minute candles built from real-time ticks (see live_feed.py).

The live feed writes here; the website reads from here. It lives in the same
SQLite file as the cache, so web workers, the background worker and the feed
(separate processes) all see the same data.

Times are stored as UTC epoch seconds of the minute's start.
"""
import os
import sqlite3
import threading
import time
from pathlib import Path

import pandas as pd

import config

_SCHEMA = """
CREATE TABLE IF NOT EXISTS live_bars (
    symbol TEXT NOT NULL,
    t      INTEGER NOT NULL,
    open   REAL NOT NULL,
    high   REAL NOT NULL,
    low    REAL NOT NULL,
    close  REAL NOT NULL,
    ticks  INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (symbol, t)
);
CREATE TABLE IF NOT EXISTS live_last (
    symbol  TEXT PRIMARY KEY,
    price   REAL NOT NULL,
    tick_ms INTEGER NOT NULL
);
"""


class LiveStore:
    def __init__(self, db_path: Path | str | None = None):
        self.db_path = Path(db_path) if db_path is not None else Path(config.CACHE_DB_PATH)
        self._local = threading.local()

    def _conn(self) -> sqlite3.Connection:
        conn = getattr(self._local, "conn", None)
        if conn is not None and getattr(self._local, "pid", None) == os.getpid():
            return conn
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=10.0, isolation_level=None)
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript(_SCHEMA)
        self._local.conn, self._local.pid = conn, os.getpid()
        return conn

    # ---- writing (live feed) ----
    def save(self, symbol: str, bars: list[tuple], price: float, tick_ms: int) -> None:
        """bars: [(t, open, high, low, close, ticks), ...] - inserted or replaced."""
        conn = self._conn()
        conn.execute("BEGIN")
        try:
            conn.executemany(
                "INSERT OR REPLACE INTO live_bars (symbol, t, open, high, low, close, ticks) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                [(symbol, *b) for b in bars],
            )
            conn.execute(
                "INSERT OR REPLACE INTO live_last (symbol, price, tick_ms) VALUES (?, ?, ?)",
                (symbol, price, tick_ms),
            )
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise

    def prune(self, keep_days: float) -> None:
        cutoff = int(time.time() - keep_days * 86400)
        self._conn().execute("DELETE FROM live_bars WHERE t < ?", (cutoff,))

    # ---- reading (website) ----
    def last(self, symbol: str) -> dict | None:
        """Newest tick and its 1-minute candle, or None if nothing was recorded."""
        conn = self._conn()
        row = conn.execute(
            "SELECT price, tick_ms FROM live_last WHERE symbol = ?", (symbol,)
        ).fetchone()
        bar = conn.execute(
            "SELECT t, open, high, low, close FROM live_bars WHERE symbol = ? ORDER BY t DESC LIMIT 1",
            (symbol,),
        ).fetchone()
        if row is None or bar is None:
            return None
        return {
            "price": row[0], "tick_ms": row[1],
            "t": bar[0], "open": bar[1], "high": bar[2], "low": bar[3], "close": bar[4],
        }

    def bars(self, symbol: str, since: float | None = None) -> pd.DataFrame:
        """1-minute candles (UTC index, columns Open/High/Low/Close/Volume)."""
        rows = self._conn().execute(
            "SELECT t, open, high, low, close, ticks FROM live_bars "
            "WHERE symbol = ? AND t >= ? ORDER BY t",
            (symbol, int(since or 0)),
        ).fetchall()
        df = pd.DataFrame(rows, columns=["t", "Open", "High", "Low", "Close", "Volume"])
        df.index = pd.to_datetime(df.pop("t"), unit="s", utc=True)
        df.index.name = None
        return df.astype(float)


_store: LiveStore | None = None
_store_lock = threading.Lock()


def get_store() -> LiveStore:
    """One store per process, following config.CACHE_DB_PATH (tests change it)."""
    global _store
    path = Path(config.CACHE_DB_PATH)
    if _store is None or _store.db_path != path:
        with _store_lock:
            if _store is None or _store.db_path != path:
                _store = LiveStore(path)
    return _store
