"""Generate the deterministic synthetic Huddle calendar fixture.

Run from the repository root with: python scripts/generate_data.py
"""
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import random

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "calendars.json"
START = date(2027, 3, 8)
DAYS = 28
ZONES = ["Asia/Kolkata", "Asia/Tokyo", "Europe/Berlin", "Europe/London",
         "America/New_York", "America/Los_Angeles", "Australia/Sydney"]
FIRST = ["Alex", "Sam", "Jordan", "Taylor", "Morgan", "Riley", "Casey", "Jamie", "Avery", "Quinn"]
LAST = ["Shah", "Mehta", "Brown", "Chen", "Patel", "Garcia", "Khan", "Singh", "Miller", "Jones"]

def iso_utc(value):
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def main():
    rng = random.Random(20270308)
    users = []
    for index in range(1, 501):
        zone = ZoneInfo(ZONES[(index - 1) % len(ZONES)])
        work_start = rng.choice(["09:00", "09:30", "10:00"])
        work_end = rng.choice(["17:30", "18:00", "18:30"])
        sh, sm = map(int, work_start.split(":"))
        eh, em = map(int, work_end.split(":"))
        start_min, end_min, events = sh*60+sm, eh*60+em, []
        weekdays = [START+timedelta(days=o) for o in range(DAYS) if (START+timedelta(days=o)).weekday()<5]
        for _ in range(100):
            day = rng.choice(weekdays)
            duration = rng.choice([15,30,45,60,90])
            minute = rng.randrange(start_min, end_min-duration+1)
            local_start = datetime.combine(day, time(minute//60, minute%60), zone)
            local_end = local_start + timedelta(minutes=duration)
            events.append({"start":iso_utc(local_start), "end":iso_utc(local_end)})
        users.append({"id":f"u{index:03d}", "name":f"{rng.choice(FIRST)} {rng.choice(LAST)}",
            "region":"synthetic", "tz":zone.key, "work_start":work_start, "work_end":work_end,
            "work_days":[0,1,2,3,4], "events":events})
    traps = [
        ("u_berlin","Berlin Colleague","Europe/Berlin",[]),
        ("u_newyork","New York Colleague","America/New_York",[]),
        ("u_touch","Back To Back","Europe/London",[("2027-03-09T10:00:00Z","2027-03-09T11:00:00Z"),("2027-03-09T11:00:00Z","2027-03-09T12:00:00Z")]),
        ("u_nested","Nested Meetings","Europe/London",[("2027-03-10T09:00:00Z","2027-03-10T13:00:00Z"),("2027-03-10T10:00:00Z","2027-03-10T11:00:00Z")]),
        ("u_sydney","Sydney Colleague","Australia/Sydney",[("2027-03-09T23:30:00Z","2027-03-10T00:30:00Z")])]
    for user_id,name,tz,events in traps:
        users.append({"id":user_id,"name":name,"region":"trap","tz":tz,"work_start":"09:00",
            "work_end":"18:00","work_days":[0,1,2,3,4],
            "events":[{"start":s,"end":e} for s,e in events]})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({"generated_for":"huddle-takehome","range_start":START.isoformat(),
        "range_end":(START+timedelta(days=DAYS)).isoformat(),"users":users},separators=(",",":"))+"\n")
    print(f"Wrote {len(users)} users to {OUTPUT}")

if __name__ == "__main__":
    main()
