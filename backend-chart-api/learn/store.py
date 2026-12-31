"""
store.py - Saves signals and results.

learn_signals, learn_results and learn_tracking can only be added to: the database itself
refuses to change or delete a row. learn_progress and learn_messages are only the bot's notes.
"""
from contextlib import contextmanager

import pandas as pd

from learn.engine import Close, Trade

TABLES = """
CREATE TABLE IF NOT EXISTS learn_tracking (
    market      TEXT PRIMARY KEY,
    started_at  TIMESTAMPTZ NOT NULL,
    start_price DOUBLE PRECISION NOT NULL
);
CREATE TABLE IF NOT EXISTS learn_signals (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    market      TEXT NOT NULL,
    timeframe   TEXT NOT NULL,
    signal_time TIMESTAMPTZ NOT NULL,
    entry_time  TIMESTAMPTZ NOT NULL,
    entry       DOUBLE PRECISION NOT NULL,
    stop        DOUBLE PRECISION NOT NULL,
    target      DOUBLE PRECISION NOT NULL,
    reason      TEXT NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (market, signal_time)
);
CREATE TABLE IF NOT EXISTS learn_results (
    signal_id   BIGINT PRIMARY KEY REFERENCES learn_signals (id),
    exit_time   TIMESTAMPTZ NOT NULL,
    exit        DOUBLE PRECISION NOT NULL,
    outcome     TEXT NOT NULL CHECK (outcome IN ('target', 'stop')),
    return_pct  DOUBLE PRECISION NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS learn_progress (
    market      TEXT PRIMARY KEY,
    candle_time TIMESTAMPTZ NOT NULL,
    close       DOUBLE PRECISION NOT NULL,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS learn_messages (
    signal_id   BIGINT NOT NULL REFERENCES learn_signals (id),
    kind        TEXT NOT NULL CHECK (kind IN ('open', 'close')),
    status      TEXT NOT NULL CHECK (status IN ('sending', 'sent', 'failed', 'unknown')),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (signal_id, kind)
);
CREATE OR REPLACE FUNCTION learn_keep_forever() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Trade Learn results can not be changed or deleted';
END $$;
CREATE OR REPLACE TRIGGER keep_forever BEFORE UPDATE OR DELETE OR TRUNCATE ON learn_tracking
    FOR EACH STATEMENT EXECUTE FUNCTION learn_keep_forever();
CREATE OR REPLACE TRIGGER keep_forever BEFORE UPDATE OR DELETE OR TRUNCATE ON learn_signals
    FOR EACH STATEMENT EXECUTE FUNCTION learn_keep_forever();
CREATE OR REPLACE TRIGGER keep_forever BEFORE UPDATE OR DELETE OR TRUNCATE ON learn_results
    FOR EACH STATEMENT EXECUTE FUNCTION learn_keep_forever();
"""

_SIGNAL = "s.id, s.market, s.signal_time, s.entry_time, s.entry, s.stop, s.target, s.reason"
_RESULT = "r.exit_time, r.exit, r.outcome, r.return_pct"


def _utc(moment) -> pd.Timestamp:
    return pd.Timestamp(moment).tz_convert("UTC")


def _trade(row) -> Trade:
    return Trade(row[1], _utc(row[2]), _utc(row[3]), *row[4:8])


def _close(row) -> Close | None:
    return None if row[8] is None else Close(_utc(row[8]), *row[9:12])


class Store:
    """The real one: PostgreSQL."""

    def __init__(self):
        from db import connect
        self._connect = connect
        self._conn = None

    @contextmanager
    def market_lock(self, market: str):
        """Everything inside is saved together or not at all. A second bot waits here."""
        with self._connect() as conn, conn.transaction():
            conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"trade learn {market}",))
            self._conn = conn
            try:
                yield
            finally:
                self._conn = None

    def progress(self, market: str) -> pd.Timestamp | None:
        with self._connect() as conn:
            row = conn.execute("SELECT candle_time FROM learn_progress WHERE market = %s", (market,)).fetchone()
        return _utc(row[0]) if row else None

    # ---- only inside market_lock ----
    def start(self, market: str, time, price: float) -> None:
        self._conn.execute("INSERT INTO learn_tracking VALUES (%s, %s, %s) ON CONFLICT DO NOTHING", (market, time, price))
        self.save_progress(market, time, price)

    def save_progress(self, market: str, time, price: float) -> None:
        self._conn.execute(
            """INSERT INTO learn_progress (market, candle_time, close) VALUES (%s, %s, %s)
               ON CONFLICT (market) DO UPDATE SET candle_time = EXCLUDED.candle_time, close = EXCLUDED.close, updated_at = now()""",
            (market, time, price))

    def open_trade(self, market: str) -> tuple[int, Trade] | None:
        row = self._conn.execute(
            f"""SELECT {_SIGNAL} FROM learn_signals s LEFT JOIN learn_results r ON r.signal_id = s.id
                WHERE s.market = %s AND r.signal_id IS NULL""", (market,)).fetchone()
        return (row[0], _trade(row)) if row else None

    def add_signal(self, trade: Trade, timeframe: str) -> int:
        return self._conn.execute(
            """INSERT INTO learn_signals (market, timeframe, signal_time, entry_time, entry, stop, target, reason)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
            (trade.market, timeframe, trade.signal_time, trade.entry_time, trade.entry, trade.stop, trade.target, trade.reason),
        ).fetchone()[0]

    def add_result(self, signal_id: int, closed: Close) -> None:
        self._conn.execute(
            "INSERT INTO learn_results (signal_id, exit_time, exit, outcome, return_pct) VALUES (%s, %s, %s, %s, %s)",
            (signal_id, closed.exit_time, closed.exit, closed.outcome, closed.return_pct))

    # ---- messages ----
    def waiting_messages(self, market: str) -> list[tuple[int, str, Trade, Close | None]]:
        """Messages never tried, or refused by Telegram. Oldest first, "open" before "close"."""
        with self._connect() as conn:
            rows = conn.execute(
                f"""SELECT {_SIGNAL}, {_RESULT}, k.kind
                    FROM learn_signals s LEFT JOIN learn_results r ON r.signal_id = s.id
                    CROSS JOIN (VALUES ('open', 1), ('close', 2)) AS k (kind, n)
                    LEFT JOIN learn_messages m ON m.signal_id = s.id AND m.kind = k.kind
                    WHERE s.market = %s AND (k.kind = 'open' OR r.signal_id IS NOT NULL)
                      AND (m.status IS NULL OR m.status = 'failed')
                    ORDER BY s.id, k.n""", (market,)).fetchall()
        return [(row[0], row[12], _trade(row), _close(row)) for row in rows]

    def claim_message(self, signal_id: int, kind: str) -> bool:
        """True for exactly one bot. Saved BEFORE sending, so a crash can't cause a second message."""
        with self._connect() as conn:
            return conn.execute(
                """INSERT INTO learn_messages (signal_id, kind, status) VALUES (%s, %s, 'sending')
                   ON CONFLICT (signal_id, kind) DO UPDATE SET status = 'sending', updated_at = now()
                   WHERE learn_messages.status = 'failed' RETURNING 1""", (signal_id, kind)).fetchone() is not None

    def message_done(self, signal_id: int, kind: str, status: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE learn_messages SET status = %s, updated_at = now() WHERE signal_id = %s AND kind = %s",
                         (status, signal_id, kind))

    # ---- for the website ----
    def tracking(self, market: str) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(
                """SELECT t.started_at, t.start_price, p.close, p.updated_at
                   FROM learn_tracking t JOIN learn_progress p USING (market) WHERE market = %s""", (market,)).fetchone()
        return {"started": _utc(row[0]), "start_price": row[1], "price": row[2], "updated": _utc(row[3])} if row else None

    def all_trades(self, market: str) -> list[tuple[Trade, Close | None]]:
        with self._connect() as conn:
            rows = conn.execute(
                f"""SELECT {_SIGNAL}, {_RESULT} FROM learn_signals s LEFT JOIN learn_results r ON r.signal_id = s.id
                    WHERE s.market = %s ORDER BY s.id""", (market,)).fetchall()
        return [(_trade(row), _close(row)) for row in rows]


class MemoryStore:
    """For dry runs: the same methods, but nothing is saved."""

    def __init__(self):
        self.trades: list[list] = []        # [trade, close or None]
        self.messages: dict[tuple[int, str], str] = {}
        self._progress: dict[str, pd.Timestamp] = {}

    @contextmanager
    def market_lock(self, market: str):
        yield

    def progress(self, market):
        return self._progress.get(market)

    def start(self, market, time, price):
        self.save_progress(market, time, price)

    def save_progress(self, market, time, price):
        self._progress[market] = time

    def open_trade(self, market):
        return next(((i, t) for i, (t, c) in enumerate(self.trades) if t.market == market and c is None), None)

    def add_signal(self, trade, timeframe):
        self.trades.append([trade, None])
        return len(self.trades) - 1

    def add_result(self, signal_id, closed):
        self.trades[signal_id][1] = closed

    def waiting_messages(self, market):
        return [(i, kind, t, c) for i, (t, c) in enumerate(self.trades) for kind in ("open", "close")
                if t.market == market and (kind == "open" or c) and self.messages.get((i, kind)) in (None, "failed")]

    def claim_message(self, signal_id, kind):
        self.messages[signal_id, kind] = "sending"
        return True

    def message_done(self, signal_id, kind, status):
        self.messages[signal_id, kind] = status
