"""Regression coverage for local working hours across DST boundaries."""
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from src.calendar_store import load
from src.slots import find_slots


def test_berlin_workday_uses_new_offset_after_europe_dst_switch():
    users = load()
    start = datetime(2027, 3, 30, 0, tzinfo=timezone.utc)
    end = datetime(2027, 3, 31, 0, tzinfo=timezone.utc)
    slots = find_slots(users, ["u_berlin"], 30, start, end, 100)
    assert slots
    # The ticket reports a 6:30pm suggestion, outside the 9:00-18:00 local day.
    assert all(slot_end.astimezone(ZoneInfo("Europe/Berlin")).hour <= 18
               for _, slot_end in slots)
    assert all(slot_start.astimezone(ZoneInfo("Europe/Berlin")).date()
               == slot_end.astimezone(ZoneInfo("Europe/Berlin")).date()
               for slot_start, slot_end in slots)


def test_booking_response_format_is_utc_for_offset_input():
    from src.api import _fmt
    local = datetime(2027, 3, 30, 16, 0, tzinfo=timezone(timedelta(hours=2)))
    assert _fmt(local) == "2027-03-30T14:00:00Z"
