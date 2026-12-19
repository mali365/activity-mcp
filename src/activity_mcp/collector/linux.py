import subprocess

import psutil

from ..models import WindowInfo


def get_active_window() -> WindowInfo | None:
    try:
        title = subprocess.check_output(
            ["xdotool", "getactivewindow", "getwindowname"], text=True
        ).strip()
        pid = subprocess.check_output(
            ["xdotool", "getactivewindow", "getwindowpid"], text=True
        ).strip()
        app = psutil.Process(int(pid)).name()
    except (subprocess.SubprocessError, psutil.Error, ValueError, FileNotFoundError):
        return None
    return WindowInfo(app=app, title=title)