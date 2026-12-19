import time

from . import storage
from .collector import get_active_window
from .config import CLEANUP_INTERVAL_SEC, RETENTION_DAYS, SAMPLE_INTERVAL_SEC


def main() -> None:
    current_id: int | None = None
    current_key: tuple[str, str] | None = None
    last_cleanup = 0.0

    while True:
        now = time.time()

        if now - last_cleanup > CLEANUP_INTERVAL_SEC:
            storage.delete_older_than(now - RETENTION_DAYS * 86400)
            last_cleanup = now

        win = get_active_window()

        if win is None:
            current_id, current_key = None, None
        else:
            key = (win.app, win.title)
            if key == current_key and current_id is not None:
                storage.update_session_end(current_id, now)
            else:
                current_id = storage.insert_session(now, now, win.app, win.title)
                current_key = key

        time.sleep(SAMPLE_INTERVAL_SEC)


if __name__ == "__main__":
    main()