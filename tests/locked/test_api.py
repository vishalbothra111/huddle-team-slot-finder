"""Locked tests for the HTTP API. Do not modify."""
import json
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from src.calendar_store import parse_iso
from tests.locked.oracle import slot_ok
from src.calendar_store import to_min


def get(url):
    with urllib.request.urlopen(url) as r:
        return r.status, json.loads(r.read())


def post(url, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


PAIR = ["u_berlin", "u_newyork"]
SLOT = {"start": "2027-03-10T14:00:00Z", "end": "2027-03-10T14:30:00Z"}  # 15:00 Berlin, 09:00 New York


def test_get_slots(server):
    status, body = get(f"{server}/slots?users=u_berlin,u_newyork&duration=30"
                       f"&start=2027-03-10T00:00:00Z&end=2027-03-11T00:00:00Z&k=3")
    assert status == 200
    assert [s["start"] for s in body["slots"]] == [
        "2027-03-10T14:00:00Z", "2027-03-10T14:15:00Z", "2027-03-10T14:30:00Z"]


def test_booking_succeeds(server):
    status, body = post(f"{server}/bookings", {"user_ids": PAIR, **SLOT})
    assert status == 201
    assert "id" in body


def test_booked_slot_no_longer_offered(server):
    assert post(f"{server}/bookings", {"user_ids": PAIR, **SLOT})[0] == 201
    _, body = get(f"{server}/slots?users=u_berlin&duration=30"
                  f"&start=2027-03-10T13:30:00Z&end=2027-03-10T15:30:00Z&k=10")
    offered = [s["start"] for s in body["slots"]]
    assert "2027-03-10T14:00:00Z" not in offered
    assert "2027-03-10T13:45:00Z" not in offered  # would overlap 14:00-14:30
    assert "2027-03-10T14:30:00Z" in offered


def test_conflict_returns_three_valid_alternatives(server, users):
    assert post(f"{server}/bookings", {"user_ids": PAIR, **SLOT})[0] == 201
    status, body = post(f"{server}/bookings", {"user_ids": ["u_berlin"], **SLOT})
    assert status == 409
    alts = body["alternatives"]
    assert len(alts) == 3
    booked = (to_min(parse_iso(SLOT["start"])), to_min(parse_iso(SLOT["end"])))
    for a in alts:
        s, e = to_min(parse_iso(a["start"])), to_min(parse_iso(a["end"]))
        assert e - s == 30
        assert slot_ok(users["u_berlin"], s, e)
        assert not (s < booked[1] and booked[0] < e)


def test_concurrent_bookings_same_slot(server):
    with ThreadPoolExecutor(max_workers=50) as ex:
        results = list(ex.map(lambda _: post(f"{server}/bookings", {"user_ids": PAIR, **SLOT})[0], range(50)))
    assert results.count(201) == 1
    assert results.count(409) == 49


def test_concurrent_overlapping_bookings_sharing_one_person(server):
    a = {"user_ids": ["u_berlin"], "start": "2027-03-10T14:00:00Z", "end": "2027-03-10T14:30:00Z"}
    b = {"user_ids": ["u_newyork", "u_berlin"], "start": "2027-03-10T14:15:00Z", "end": "2027-03-10T14:45:00Z"}
    with ThreadPoolExecutor(max_workers=40) as ex:
        results = list(ex.map(lambda i: post(f"{server}/bookings", a if i % 2 else b)[0], range(40)))
    assert results.count(201) == 1
