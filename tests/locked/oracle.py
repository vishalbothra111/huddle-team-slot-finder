"""Slow, obviously-correct reference used by the locked tests. Do not modify."""
from datetime import timedelta
from zoneinfo import ZoneInfo

from src.calendar_store import from_min, to_min

GRID = 15


def slot_ok(user, s, e):
    tz = ZoneInfo(user.tz)
    ls, le = from_min(s).astimezone(tz), from_min(e).astimezone(tz)
    if (le - timedelta(minutes=1)).date() != ls.date():  # must fit in one local day
        return False
    if ls.weekday() not in user.work_days:
        return False
    start_m = ls.hour * 60 + ls.minute
    end_m = start_m + (e - s)
    if start_m < user.work_start or end_m > user.work_end:
        return False
    return not any(a < e and s < b for a, b in user.events)


def oracle(users, user_ids, duration, window_start, window_end, k):
    ws, we = to_min(window_start), to_min(window_end)
    members = [users[u] for u in user_ids if u in users]
    out = []
    s = ws + (-ws) % GRID
    while s + duration <= we and len(out) < k:
        if all(slot_ok(u, s, s + duration) for u in members):
            out.append((from_min(s), from_min(s + duration)))
        s += GRID
    return out
