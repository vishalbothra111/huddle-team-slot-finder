"""Loads calendars.json into memory.

All times inside the app are integer *epoch minutes* in UTC (minutes since
1970-01-01T00:00Z). Use to_min / from_min to convert.
"""
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "calendars.json"


def to_min(dt: datetime) -> int:
    if dt.tzinfo is None:
        raise ValueError("naive datetime; pass an aware datetime")
    return int(dt.timestamp()) // 60


def from_min(m: int) -> datetime:
    return datetime.fromtimestamp(m * 60, tz=timezone.utc)


def parse_iso(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _hm(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)


@dataclass
class User:
    id: str
    name: str
    tz: str
    work_start: int
    work_end: int
    work_days: list[int]
    events: list[tuple[int, int]] = field(default_factory=list)


def load(path=DEFAULT_PATH) -> dict[str, User]:
    with open(path) as f:
        raw = json.load(f)
    users = {}
    for u in raw["users"]:
        users[u["id"]] = User(
            id=u["id"], name=u["name"], tz=u["tz"],
            work_start=_hm(u["work_start"]), work_end=_hm(u["work_end"]),
            work_days=u["work_days"],
            events=[(to_min(parse_iso(e["start"])), to_min(parse_iso(e["end"]))) for e in u["events"]],
        )
    return users
