"""
live_store.py - 1-minute candles built from real-time ticks (see live_feed.py).

The live feed writes here; the website reads from here. Kept in PostgreSQL (see db.py).

Times are stored as UTC epoch seconds of the minute's start.
"""
import time

import pandas as pd

from db import connect


class LiveStore:
    # ---- writing (live feed) ----
    def save(self, symbol: str, bars: list[tuple], price: float, tick_ms: int) -> None:
        """bars: [(t, open, high, low, close, ticks), ...] - inserted or replaced."""
        with connect() as conn, conn.transaction():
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

    def prune(self, keep_days: float) -> None:
        cutoff = int(time.time() - keep_days * 86400)
        with connect() as conn:
            conn.execute("DELETE FROM live_bars WHERE t < %s", (cutoff,))

    # ---- reading (website) ----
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
