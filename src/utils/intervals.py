"""Interval helpers. Intervals are half-open [start, end) tuples of ints."""


def merge(intervals):
    """Merge overlapping or touching intervals. Returns a new sorted list."""
    if not intervals:
        return []
    items = sorted(intervals)
    out = []
    cur_start, cur_end = items[0]
    for s, e in items[1:]:
        if s <= cur_end:
            cur_end = max(cur_end, e)
        else:
            out.append((cur_start, cur_end))
            cur_start, cur_end = s, e
    out.append((cur_start, cur_end))
    return out


def invert(intervals, lo, hi):
    """Gaps inside [lo, hi) not covered by the given merged, sorted intervals."""
    gaps, cur = [], lo
    for s, e in intervals:
        if e <= lo:
            continue
        if s >= hi:
            break
        if s > cur:
            gaps.append((cur, s))
        cur = max(cur, e)
    if cur < hi:
        gaps.append((cur, hi))
    return gaps
