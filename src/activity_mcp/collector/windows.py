import ctypes
from ctypes import wintypes

import psutil

from ..models import WindowInfo

user32 = ctypes.windll.user32


def get_active_window() -> WindowInfo | None:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None
    length = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    try:
        app = psutil.Process(pid.value).name()
    except psutil.Error:
        app = "unknown"
    return WindowInfo(app=app, title=buf.value)