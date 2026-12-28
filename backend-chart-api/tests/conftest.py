"""
The tests need a PostgreSQL to talk to (default: the one from `docker compose up -d postgres`).
Each test gets its own empty schema, deleted afterwards, so your real data is never touched.
"""
import sys
import uuid
from pathlib import Path

import psycopg
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
import db  # noqa: E402


@pytest.fixture
def database(monkeypatch):
    schema = f"chart_test_{uuid.uuid4().hex}"
    monkeypatch.setattr(config, "DB_SCHEMA", schema)
    yield schema
    db.close()
    with psycopg.connect(config.DATABASE_URL, autocommit=True) as conn:
        conn.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')
