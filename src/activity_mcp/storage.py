import sqlite3

from .config import DB_PATH
from .models import Session

def delete_older_than(cutoff: float) -> int:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM sessions WHERE end_ts < ?", (cutoff,))
        return cur.rowcount

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    start_ts REAL NOT NULL,
    end_ts REAL NOT NULL,
    app TEXT NOT NULL,
    title TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sessions_end ON sessions(end_ts);
"""


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    return conn


def insert_session(start: float, end: float, app: str, title: str) -> int:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO sessions (start_ts, end_ts, app, title) VALUES (?, ?, ?, ?)",
            (start, end, app, title),
        )
        return cur.lastrowid


def update_session_end(session_id: int, end: float) -> None:
    with _connect() as conn:
        conn.execute("UPDATE sessions SET end_ts = ? WHERE id = ?", (end, session_id))


def sessions_since(since: float) -> list[Session]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT start_ts, end_ts, app, title FROM sessions "
            "WHERE end_ts >= ? ORDER BY start_ts",
            (since,),
        ).fetchall()
    return [Session(*r) for r in rows]