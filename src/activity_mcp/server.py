import time
from .schemas import Minutes
from mcp.server.fastmcp import FastMCP
import sqlite3

from .errors import ErrorCode
from . import storage
from .analysis import _clip, fmt_duration, summarize
from .responses import failure, success

mcp = FastMCP("activity-tracker")

def _failure_from(exc: Exception) -> dict:
    if isinstance(exc, sqlite3.Error):
        return failure(
            code=ErrorCode.DB_ERROR,
            message="Could not read the activity database.",
            hint=(
                "The database may be busy or unreadable. Wait a few "
                "seconds and try again. If it keeps failing, restart "
                "the tracker."
            ),
        )
    return failure(
        code=ErrorCode.INTERNAL_ERROR,
        message="An unexpected error occurred in the server.",
        hint=(
            "This is a server-side problem, not an input problem. "
            "Check the MCP server log for details."
        ),
    )


@mcp.tool()
def recent_activity(minutes: Minutes = 60) -> dict:
    """Summarize what the user did on this computer in the last N minutes,
    grouped by application, with the time spent on each.

    Use this when the user asks what they worked on, which programs or files
    they used, or how long they spent on something. If they want the order
    in which things happened, use activity_timeline instead.

    Args:
                minutes: Size of the time window, counted back from now. Must be
            between 1 and 1440 (24 hours). Default 60.

    Returns:
        Always a dict with the keys "ok", "data" and "error".
        On success: ok is true, error is null, and data contains
        "total_tracked" (total time as text, e.g. "42m 10s") and "apps",
        a list sorted by time spent, longest first. Each app has "app",
        "time", "seconds", and "top_windows" (up to 5 window titles, which
        usually contain file names, each with its own "time").
        On failure: ok is false, data is null, and error contains "code" (DB_ERROR or INTERNAL_ERROR), "message" and "hint"
        Only time recorded since the background tracker started is included.
    """
    try:
        until = time.time()
        since = until - minutes * 60
        sessions = storage.sessions_since(since)
        return success(summarize(sessions, since, until))
    except Exception as exc:
        return _failure_from(exc)


@mcp.tool()
def activity_timeline(minutes: Minutes = 60) -> dict:
    """List what was open on this computer in chronological order over the
    last N minutes.

    Use this when the user asks in what order they did things, or what they
    did at a specific time. For totals per application, use recent_activity
    instead.

    Args:
               minutes: Size of the time window, counted back from now. Must be
            between 1 and 1440 (24 hours). Default 60.

    Returns:
        Always a dict with the keys "ok", "data" and "error".
        On success: ok is true, error is null, and data contains "count"
        and "entries", a list ordered oldest first. Each entry has "from"
        (start time, HH:MM:SS), "app", "title" (window title, usually
        includes the file name) and "duration". Windows shown for less than
        5 seconds are skipped.
        On failure: ok is false, data is null, and error contains "code" (DB_ERROR or INTERNAL_ERROR), "message" and "hint"
    """
    try:
        until = time.time()
        since = until - minutes * 60
        entries = []
        for s in storage.sessions_since(since):
            d = _clip(s, since, until)
            if d >= 5:
                entries.append({
                    "from": time.strftime(
                        "%H:%M:%S", time.localtime(max(s.start, since))
                    ),
                    "app": s.app,
                    "title": s.title,
                    "duration": fmt_duration(d),
                })
        return success({"count": len(entries), "entries": entries})
    except Exception as exc:
        return _failure_from(exc)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()