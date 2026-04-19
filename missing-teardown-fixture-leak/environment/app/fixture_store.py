"""On-disk fixture store used by the project's tests.

Every function here is a thin wrapper over a small SQLite file that
persists entries across process restarts. The store is meant to be
cleared between test sessions by calling :func:`clear_all`; at some
point the body of that function was gutted and the reset is now a
no-op.
"""

import os
import sqlite3
from typing import List, Optional


FIXTURE_DB_PATH: str = "/tmp/fixture_store.sqlite"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(FIXTURE_DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS entries (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
    )
    conn.commit()
    return conn


def initialize() -> None:
    """Ensure the backing file and table exist."""
    conn = _connect()
    conn.close()


def insert(name: str) -> int:
    conn = _connect()
    cur = conn.execute("INSERT INTO entries (name) VALUES (?)", (name,))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return int(new_id)


def count() -> int:
    conn = _connect()
    cur = conn.execute("SELECT COUNT(*) FROM entries")
    n = cur.fetchone()[0]
    conn.close()
    return int(n)


def all() -> List[str]:
    conn = _connect()
    cur = conn.execute("SELECT name FROM entries ORDER BY id")
    rows = [row[0] for row in cur.fetchall()]
    conn.close()
    return rows


def get_by_id(entry_id: int) -> Optional[str]:
    conn = _connect()
    cur = conn.execute("SELECT name FROM entries WHERE id = ?", (entry_id,))
    row = cur.fetchone()
    conn.close()
    return None if row is None else row[0]


def clear_all() -> None:
    """Reset the fixture store to an empty state.

    TODO: restore the reset. The body was gutted during a refactor and
    no longer actually clears anything.
    """
    # intentionally left blank
    return
