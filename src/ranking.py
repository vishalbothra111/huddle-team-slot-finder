"""Preference ranking for otherwise-valid meeting slots.

The default slot finder remains earliest-first for API compatibility. Callers
can use rank_slots when they want a more humane ordering of a larger candidate
pool.
"""
from zoneinfo import ZoneInfo


def _score(slot, users):
    start, end = slot
    scores = []
    for user in users:
        local_start = start.astimezone(ZoneInfo(user.tz))
        local_end = end.astimezone(ZoneInfo(user.tz))
        start_min = local_start.hour * 60 + local_start.minute
        end_min = start_min + int((end - start).total_seconds() // 60)
        midpoint = (start_min + end_min) / 2
        comfort = 1.0 - min(abs(midpoint - 13 * 60) / (4 * 60), 1.0)
        boundary = 1.0 if start_min >= 10 * 60 and end_min <= 16 * 60 else 0.0
        edge = min(start_min - user.work_start, user.work_end - end_min)
        buffer = min(max(edge, 0) / 60, 1.0)
        scores.append(0.55 * comfort + 0.30 * boundary + 0.15 * buffer)
    return sum(scores) / len(scores) if scores else 0.0


def rank_slots(slots, users, user_ids):
    """Sort valid slots by local-hour comfort, core-hours overlap and buffer."""
    members = [users[user_id] for user_id in user_ids if user_id in users]
    return sorted(slots, key=lambda slot: (-_score(slot, members), slot[0]))
