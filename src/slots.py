"""Find common meeting slots using UTC half-open interval arithmetic.

For each participant, local working days are converted to UTC intervals,
then busy intervals are subtracted. The remaining free intervals are
intersected across participants. If W is the number of local dates touched,
E the total number of busy events for the selected users, and F the total
number of resulting free intervals, the cost is O(E log E + W log W + F*n)
(time; interval intersections are linear per participant) and O(E + W + F)
space. Candidate starts are emitted on the required 15-minute UTC grid.
"""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from src.calendar_store import User, from_min, to_min
from src.utils.intervals import merge

GRID = 15


def _intersect(left, right):
    """Intersect two sorted, disjoint interval lists in linear time."""
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        start, end = max(left[i][0], right[j][0]), min(left[i][1], right[j][1])
        if start < end:
            out.append((start, end))
        if left[i][1] <= right[j][1]:
            i += 1
        else:
            j += 1
    return out


def _subtract_busy(work, busy):
    """Remove merged busy intervals from merged working intervals."""
    free, j = [], 0
    for start, end in work:
        cursor = start
        while j < len(busy) and busy[j][1] <= cursor:
            j += 1
        idx = j
        while idx < len(busy) and busy[idx][0] < end:
            b_start, b_end = busy[idx]
            if b_start > cursor:
                free.append((cursor, min(b_start, end)))
            cursor = max(cursor, b_end)
            if cursor >= end:
                break
            idx += 1
        if cursor < end:
            free.append((cursor, end))
    return free


def _working_intervals(user: User, ws: int, we: int):
    """Convert each local working day to UTC, allowing DST offsets to vary."""
    tz = ZoneInfo(user.tz)
    first = from_min(ws).astimezone(tz).date() - timedelta(days=1)
    last = from_min(we).astimezone(tz).date() + timedelta(days=1)
    day, intervals = first, []
    while day <= last:
        if day.weekday() in user.work_days:
            local_start = datetime.combine(day, time(user.work_start // 60, user.work_start % 60), tzinfo=tz)
            local_end = datetime.combine(day, time(user.work_end // 60, user.work_end % 60), tzinfo=tz)
            start, end = max(ws, to_min(local_start)), min(we, to_min(local_end))
            if start < end:
                intervals.append((start, end))
        day += timedelta(days=1)
    return intervals


def find_slots(users, user_ids, duration_min, window_start, window_end, k=5):
    """Return earliest k common slots, each aligned to a 15-minute UTC grid.

    Unknown user IDs are ignored to preserve the starter's documented behavior.
    A slot must fit within one participant-local working day and avoid every
    busy event. Intervals are half-open, so adjacent meetings may touch.
    """
    if duration_min <= 0 or k <= 0:
        return []
    ws, we = to_min(window_start), to_min(window_end)
    if we <= ws:
        return []
    members = [users[user_id] for user_id in user_ids if user_id in users]
    if not members:
        return []
    common = None
    for user in members:
        work = _working_intervals(user, ws, we)
        busy = merge([(max(a, ws), min(b, we)) for a, b in user.events if a < we and b > ws])
        free = _subtract_busy(work, busy)
        common = free if common is None else _intersect(common, free)
        if not common:
            return []
    first_start = ws + (-ws) % GRID
    results = []
    for start, end in common:
        candidate = max(start, first_start)
        candidate += (-candidate) % GRID
        while candidate + duration_min <= end:
            results.append((from_min(candidate), from_min(candidate + duration_min)))
            if len(results) >= k:
                return results
            candidate += GRID
    return results
