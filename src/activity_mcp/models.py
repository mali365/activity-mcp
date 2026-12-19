from dataclasses import dataclass


@dataclass(frozen=True)
class WindowInfo:
    app: str
    title: str


@dataclass
class Session:
    start: float   # timestamp
    end: float
    app: str
    title: str