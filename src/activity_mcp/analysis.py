from collections import defaultdict

from .config import TOP_TITLES_PER_APP
from .models import Session


def _clip(s: Session, since: float, until: float) -> float:
    return max(0.0, min(s.end, until) - max(s.start, since))


def fmt_duration(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}h {m}m"
    return f"{m}m {s}s" if m else f"{s}s"


def summarize(sessions: list[Session], since: float, until: float) -> dict:
    per_app: dict[str, float] = defaultdict(float)
    per_title: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))

    for s in sessions:
        d = _clip(s, since, until)
        if d <= 0:
            continue
        per_app[s.app] += d
        per_title[s.app][s.title] += d

    apps = []
    for app, total in sorted(per_app.items(), key=lambda x: -x[1]):
        titles = sorted(per_title[app].items(), key=lambda x: -x[1])[:TOP_TITLES_PER_APP]
        apps.append({
            "app": app,
            "time": fmt_duration(total),
            "seconds": round(total),
            "top_windows": [
                {"title": t, "time": fmt_duration(sec)} for t, sec in titles
            ],
        })

    return {
        "total_tracked": fmt_duration(sum(per_app.values())),
        "apps": apps,
    }