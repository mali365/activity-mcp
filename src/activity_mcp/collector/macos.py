import subprocess

from ..models import WindowInfo

SCRIPT = '''
tell application "System Events"
  set p to first application process whose frontmost is true
  set appName to name of p
  try
    set t to name of front window of p
  on error
    set t to ""
  end try
end tell
return appName & "|||" & t
'''


def get_active_window() -> WindowInfo | None:
    try:
        out = subprocess.check_output(["osascript", "-e", SCRIPT], text=True).strip()
    except subprocess.SubprocessError:
        return None
    app, _, title = out.partition("|||")
    return WindowInfo(app=app, title=title)