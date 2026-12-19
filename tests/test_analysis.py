from activity_mcp.analysis import summarize
from activity_mcp.models import Session


def test_clips_to_window_and_groups_by_app():
    sessions = [
        Session(0, 100, "code.exe", "main.py"),     # חצי מחוץ לטווח
        Session(100, 160, "chrome.exe", "Docs"),
    ]
    r = summarize(sessions, since=50, until=200)
    assert r["apps"][0]["app"] == "code.exe"
    assert r["apps"][0]["seconds"] == 50
    assert r["apps"][1]["seconds"] == 60