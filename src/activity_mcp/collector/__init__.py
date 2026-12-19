import sys

from ..models import WindowInfo


def get_active_window() -> WindowInfo | None:
    if sys.platform == "win32":
        from .windows import get_active_window as impl
    elif sys.platform == "darwin":
        from .macos import get_active_window as impl
    else:
        from .linux import get_active_window as impl
    return impl()