"""
db.py - PostgreSQL connections for the chart: the same database as the website.

The chart keeps its tables in their own schema ("chart"), apart from the
dashboard's content. They are created on first use.
"""
import threading

from psycopg_pool import ConnectionPool

import config
from learn.store import TABLES as LEARN_TABLES

# cache and inflight are UNLOGGED: rewritten all the time and easy to download again,
# so PostgreSQL may skip the crash-safety work (they are emptied after a crash).
_TABLES = """
CREATE UNLOGGED TABLE IF NOT EXISTS cache (
    key        TEXT PRIMARY KEY,
    payload    BYTEA NOT NULL,
    created_at DOUBLE PRECISION NOT NULL
);
CREATE UNLOGGED TABLE IF NOT EXISTS inflight (
    key        TEXT PRIMARY KEY,
    started_at DOUBLE PRECISION NOT NULL
);
CREATE TABLE IF NOT EXISTS live_bars (
    symbol TEXT NOT NULL,
    t      BIGINT NOT NULL,
    open   DOUBLE PRECISION NOT NULL,
    high   DOUBLE PRECISION NOT NULL,
    low    DOUBLE PRECISION NOT NULL,
    close  DOUBLE PRECISION NOT NULL,
    ticks  INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (symbol, t)
);
CREATE TABLE IF NOT EXISTS live_last (
    symbol  TEXT PRIMARY KEY,
    price   DOUBLE PRECISION NOT NULL,
    tick_ms BIGINT NOT NULL
);
CREATE UNLOGGED TABLE IF NOT EXISTS live_feeds (
    symbol   TEXT PRIMARY KEY,
    alive_at DOUBLE PRECISION NOT NULL
);
CREATE TABLE IF NOT EXISTS sent_alerts (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ict_signals (
    market TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    mode TEXT NOT NULL,
    entry_time BIGINT NOT NULL,
    sent_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    plan JSONB NOT NULL,
    result TEXT,
    pnl NUMERIC,
    PRIMARY KEY (market, timeframe, mode, entry_time)
);
CREATE UNIQUE INDEX IF NOT EXISTS ict_one_open ON ict_signals (market,mode) WHERE result IS NULL;
CREATE TABLE IF NOT EXISTS fvg_signals (
    market TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    entry_time BIGINT NOT NULL,
    entry DOUBLE PRECISION NOT NULL,
    stop_price DOUBLE PRECISION NOT NULL,
    target DOUBLE PRECISION NOT NULL,
    stage SMALLINT NOT NULL DEFAULT 0,
    sent_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (market, timeframe, entry_time)
);
CREATE TABLE IF NOT EXISTS bot_signals (
    market     TEXT NOT NULL,
    timeframe  TEXT NOT NULL,
    entry_time TIMESTAMPTZ NOT NULL,
    sent_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    closed_at  TIMESTAMPTZ,
    PRIMARY KEY (market, timeframe, entry_time)
);
-- Keep the original risk when the owner edits a bot with a signal open.
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS btc_cost DOUBLE PRECISION;
ALTER TABLE fvg_signals ADD COLUMN IF NOT EXISTS btc_cost DOUBLE PRECISION;
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS risk_usd NUMERIC(18,6);
ALTER TABLE fvg_signals ADD COLUMN IF NOT EXISTS risk_usd NUMERIC(18,6);
-- What was sent and how it ended. result_r is after estimated costs for BTC.
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS side TEXT;
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS entry DOUBLE PRECISION;
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS stop_price DOUBLE PRECISION;
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS target DOUBLE PRECISION;
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS result TEXT;
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS result_r DOUBLE PRECISION;
ALTER TABLE bot_signals ADD COLUMN IF NOT EXISTS exit_at TIMESTAMPTZ;
ALTER TABLE fvg_signals ADD COLUMN IF NOT EXISTS result TEXT;
ALTER TABLE fvg_signals ADD COLUMN IF NOT EXISTS result_r DOUBLE PRECISION;
ALTER TABLE fvg_signals ADD COLUMN IF NOT EXISTS exit_at TIMESTAMPTZ;
-- Every Telegram signal in one list, for the daily loss limit and the dashboard (Laravel reads it).
CREATE OR REPLACE VIEW telegram_signals AS
SELECT market, 'ema' AS strategy, timeframe, side, entry_time, sent_at, closed_at IS NULL AS open,
       result, result_r, risk_usd, exit_at FROM bot_signals
UNION ALL
SELECT market, 'fvg', timeframe, CASE WHEN target > entry THEN 'BUY' ELSE 'SELL' END, to_timestamp(entry_time), sent_at,
       stage < 3, result, result_r, risk_usd, exit_at FROM fvg_signals
UNION ALL
SELECT market, 'ict', timeframe, plan->>'side', to_timestamp(entry_time), sent_at, result IS NULL,
       result, coalesce((plan->>'result_r')::double precision,
                        (pnl / nullif((plan->>'risk')::numeric, 0))::double precision), (plan->>'risk')::numeric,
       to_timestamp((plan->>'exit_time')::double precision)
FROM ict_signals WHERE mode = 'telegram';
"""

_pool: ConnectionPool | None = None
_pool_for: tuple[str, str] | None = None
_lock = threading.Lock()


def _open(url: str, schema: str) -> ConnectionPool:
    pool = ConnectionPool(
        url,
        min_size=1,
        max_size=8,
        timeout=5,  # fail soon when the database is down, instead of keeping visitors waiting
        kwargs={"autocommit": True, "connect_timeout": 5, "options": f"-c search_path={schema}"},
        check=ConnectionPool.check_connection,  # replaces dead connections after a database restart
        open=True,
    )
    try:
        with pool.connection() as conn, conn.transaction():
            # The API, worker and bot start together: one creates the tables, the others wait
            conn.execute("SELECT pg_advisory_xact_lock(hashtext('chart tables'))")
            conn.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema}"')
            conn.execute(_TABLES)
            conn.execute(LEARN_TABLES)
    except Exception:
        pool.close()
        raise
    return pool


def connect():
    """A pooled connection: `with connect() as conn: conn.execute(...)`. Every statement saves itself."""
    global _pool, _pool_for
    wanted = (config.DATABASE_URL, config.DB_SCHEMA)
    if _pool is None or _pool_for != wanted:
        with _lock:
            if _pool is None or _pool_for != wanted:
                close()
                _pool = _open(*wanted)
                _pool_for = wanted
    return _pool.connection()


def close() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
