# Activity MCP

An MCP server that tells Claude what you did on your computer recently:
which applications and windows (usually file names) you used, and for how long.

## How it works

Two separate processes share one SQLite database:

```
[tracker]  --writes-->  activity.db  <--reads--  [MCP server]  <--  Claude
(runs in background)                              (started by Claude Desktop)
```

- **Tracker** (`activity-tracker`): samples the active window every 2 seconds
  and stores continuous use of the same window as one session.
- **MCP server** (`activity-mcp`): reads the database and answers Claude's
  questions through two tools.

The server can only report what the tracker recorded, so the tracker must be
running before you ask.

## Requirements

- Python 3.10+
- Windows (full support). macOS and Linux (X11 with `xdotool`) have a basic
  implementation that is less tested.

## Installation

```
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

The `mcp` library is pinned to version 1 (`mcp<2`), because version 2 renamed
`FastMCP`.

## Running the tracker

```
python -m activity_mcp.tracker
```

Keep it running. To start it automatically at login on Windows, press
`Win+R`, run `shell:startup`, and create a shortcut there with this target
(adjust the path):

```
"C:\path\to\projectMcp\.venv\Scripts\pythonw.exe" -m activity_mcp.tracker
```

and set the shortcut's "Start in" to the project folder.
Do not run it manually at the same time, or data will be recorded twice.

## Connecting to Claude Desktop

Copy the `mcpServers` entry from `examples/claude_desktop_config.example.json`
into your `claude_desktop_config.json` (Settings > Developer > Edit Config),
replace `C:\\path\\to\\projectMcp` with your real path, save, fully quit
Claude Desktop (tray icon > Quit) and reopen it.

The `env` block with `PYTHONPATH` is only needed if the package was not
installed with `pip install -e .`.

## Tools

Both tools take one argument: `minutes` (integer, 1 to 1440, default 60).

### `recent_activity(minutes=60)`

Summary per application for the last N minutes. Use it for "what did I work
on" and "how long did I spend on X".

`data` contains:
- `total_tracked`: total tracked time as text, e.g. `"42m 10s"`
- `apps`: list sorted by time, longest first. Each item has `app`, `time`,
  `seconds` and `top_windows` (up to 5 window titles, each with `time`).

### `activity_timeline(minutes=60)`

Chronological list of what was open. Use it for "in what order" and "what
did I do at a given time".

`data` contains:
- `count`: number of entries
- `entries`: oldest first. Each has `from` (HH:MM:SS), `app`, `title` and
  `duration`. Windows shown for under 5 seconds are skipped.

## Responses and errors

Every tool returns the same envelope:

```json
{"ok": true,  "data": {}, "error": null}
{"ok": false, "data": null, "error": {"code": "...", "message": "...", "hint": "..."}}
```

| Code | Meaning |
|---|---|
| `DB_ERROR` | The database could not be read (busy or unreadable). Retry, or restart the tracker. |
| `INTERNAL_ERROR` | Unexpected server error. Details are in the MCP server log. |

Invalid `minutes` values (outside 1-1440 or not an integer) are rejected
before the tool runs, with a validation message that states the allowed range.

## Privacy

The database (`~/.activity_mcp/activity.db`) stores application names and
window titles, which can contain file names and page titles. It stays on your
computer and is excluded from git.

## Limitations

- Only the active window is tracked, sampled every 2 seconds.
- "Files" are window titles, so a file name appears only if the application
  shows it in the title.
- Idle time is not detected: a window left open counts as in use.

## Tests

```
pip install pytest
pytest
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Server shows `failed` in Claude Desktop | Open `%APPDATA%\Claude\logs\mcp-server-activity.log` |
| `No module named 'mcp.server.fastmcp'` | Install `mcp[cli]<2` |
| `No module named activity_mcp` | Run `pip install -e .` or add the `PYTHONPATH` env entry |
| `.exe` blocked by Device Guard | Use `python.exe -m ...` as in the example config |
| Empty results | Check that the tracker is running (`pythonw.exe` in Task Manager > Details) |