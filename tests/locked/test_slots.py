"""Locked tests for find_slots. Do not modify."""
from datetime import datetime, timezone

import pytest

from src.slots import find_slots
from tests.locked.oracle import oracle


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def starts(slots):
    return [s.strftime("%H:%M") for s, _ in slots]


@pytest.mark.parametrize("ids", [
    ["u001", "u002"],
    ["u010", "u020", "u030"],
    ["u_touch", "u_berlin"],
])
def test_matches_reference_on_a_single_day(users, ids):
    ws, we = utc(2027, 3, 9), utc(2027, 3, 10)
    assert find_slots(users, ids, 30, ws, we, 50) == oracle(users, ids, 30, ws, we, 50)


def test_returns_at_most_k_sorted_slots(users):
    slots = find_slots(users, ["u_berlin"], 30, utc(2027, 3, 8), utc(2027, 3, 12), 7)
    assert len(slots) == 7
    assert slots == sorted(slots)
    assert all(s.minute % 15 == 0 for s, _ in slots)


def test_touching_events(users):
    slots = find_slots(users, ["u_touch"], 60, utc(2027, 3, 9, 9), utc(2027, 3, 9, 13), 10)
    assert starts(slots) == ["09:00", "12:00"]


def test_nested_events(users):
    slots = find_slots(users, ["u_nested"], 30, utc(2027, 3, 10, 9), utc(2027, 3, 10, 14), 10)
    assert starts(slots) == ["13:00", "13:15", "13:30"]


def test_event_spanning_midnight_utc(users):
    slots = find_slots(users, ["u_sydney"], 30, utc(2027, 3, 9, 22), utc(2027, 3, 10, 2), 20)
    assert starts(slots) == ["22:00", "22:15", "22:30", "22:45", "23:00",
                             "00:30", "00:45", "01:00", "01:15", "01:30"]


def test_dst_berlin_week_of_eu_switch(users):
    # Customer ticket: "Huddle suggested 6:30pm for my Berlin colleague on 30 March."
    ws, we = utc(2027, 3, 26), utc(2027, 4, 1)
    assert find_slots(users, ["u_berlin"], 30, ws, we, 500) == oracle(users, ["u_berlin"], 30, ws, we, 500)


def test_dst_new_york_week_of_us_switch(users):
    ws, we = utc(2027, 3, 12), utc(2027, 3, 17)
    assert find_slots(users, ["u_newyork"], 30, ws, we, 500) == oracle(users, ["u_newyork"], 30, ws, we, 500)


def test_unknown_user_is_rejected(users):
    ws, we = utc(2027, 3, 9), utc(2027, 3, 10)
    assert find_slots(users, ["u_berlin", "u_ghost"], 30, ws, we, 5) == \
        find_slots(users, ["u_berlin"], 30, ws, we, 5)
