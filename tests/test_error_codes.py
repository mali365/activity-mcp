import sqlite3

from activity_mcp import server, storage
from activity_mcp.errors import ErrorCode


def test_database_error_gets_db_error_code(monkeypatch):
    def boom(since):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(storage, "sessions_since", boom)
    result = server.recent_activity(60)
    assert result["ok"] is False
    assert result["error"]["code"] == ErrorCode.DB_ERROR


def test_other_error_gets_internal_error_code(monkeypatch):
    def boom(since):
        raise RuntimeError("something odd")

    monkeypatch.setattr(storage, "sessions_since", boom)
    result = server.activity_timeline(60)
    assert result["ok"] is False
    assert result["error"]["code"] == ErrorCode.INTERNAL_ERROR