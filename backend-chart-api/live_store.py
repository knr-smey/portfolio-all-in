"""
live_store.py - 1-minute candles built from real-time ticks (see live_feed.py).

The live feed writes here; the website reads from here. Kept in PostgreSQL (see db.py).

Times are stored as UTC epoch seconds of the minute's start.
"""
import time

import pandas as pd

import config
from db import connect


def channel() -> str:
    """PostgreSQL notification channel: one message (the symbol) per saved price."""
    return f"{config.DB_SCHEMA}_live"


class LiveStore:
    # ---- writing (live feed) ----
    def save(self, symbol: str, bars: list[tuple], price: float, tick_ms: int) -> None:
        """bars: [(t, open, high, low, close, ticks), ...] - inserted or replaced."""
        with connect() as conn, conn.transaction():
            # Several saves a second: don't wait for the disk (a crash loses less than a second)
            conn.execute("SET LOCAL synchronous_commit = off")
            for bar in bars:
                conn.execute(
                    """
                    INSERT INTO live_bars (symbol, t, open, high, low, close, ticks)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (symbol, t) DO UPDATE SET open = excluded.open, high = excluded.high,
                        low = excluded.low, close = excluded.close, ticks = excluded.ticks
                    """,
                    (symbol, *bar),
                )
            conn.execute(
                """
                INSERT INTO live_last (symbol, price, tick_ms) VALUES (%s, %s, %s)
                ON CONFLICT (symbol) DO UPDATE SET price = excluded.price, tick_ms = excluded.tick_ms
                """,
                (symbol, price, tick_ms),
            )
            conn.execute("SELECT pg_notify(%s, %s)", (channel(), symbol))   # wakes up live_stream.py

    def heartbeat(self, symbols: list[str]) -> None:
        """The source of these symbols is connected (gold can be silent for days: weekends)."""
        with connect() as conn:
            for symbol in symbols:
                conn.execute(
                    """
                    INSERT INTO live_feeds (symbol, alive_at) VALUES (%s, %s)
                    ON CONFLICT (symbol) DO UPDATE SET alive_at = excluded.alive_at
                    """,
                    (symbol, time.time()),
                )

    def prune(self, keep_days: float) -> None:
        cutoff = int(time.time() - keep_days * 86400)
        with connect() as conn:
            conn.execute("DELETE FROM live_bars WHERE t < %s", (cutoff,))

    # ---- reading (website) ----
    def alive_at(self, symbol: str) -> float:
        """When the source of this symbol last gave a sign of life (0 = never)."""
        with connect() as conn:
            row = conn.execute("SELECT alive_at FROM live_feeds WHERE symbol = %s", (symbol,)).fetchone()
        return row[0] if row else 0.0

    def last(self, symbol: str) -> dict | None:
        """Newest tick and its 1-minute candle, or None if nothing was recorded."""
        with connect() as conn:
            row = conn.execute(
                "SELECT price, tick_ms FROM live_last WHERE symbol = %s", (symbol,)
            ).fetchone()
            bar = conn.execute(
                "SELECT t, open, high, low, close FROM live_bars WHERE symbol = %s ORDER BY t DESC LIMIT 1",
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
        with connect() as conn:
            rows = conn.execute(
                "SELECT t, open, high, low, close, ticks FROM live_bars "
                "WHERE symbol = %s AND t >= %s ORDER BY t",
                (symbol, int(since or 0)),
            ).fetchall()
        df = pd.DataFrame(rows, columns=["t", "Open", "High", "Low", "Close", "Volume"])
        df.index = pd.to_datetime(df.pop("t"), unit="s", utc=True)
        df.index.name = None
        return df.astype(float)


_store = LiveStore()


def get_store() -> LiveStore:
    return _store
