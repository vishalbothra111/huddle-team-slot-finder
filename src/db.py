"""Bookings storage.

Pretend this is a remote database: every call pays network latency (simulated
below). You may change this file, including adding constraints or locking, but
keep the latency on each read and write.
"""
import itertools
import time

LATENCY_S = 0.003


class BookingStore:
    def __init__(self):
        self._rows = []
        self._ids = itertools.count(1)

    def bookings_for(self, user_id: str) -> list[tuple[int, int]]:
        time.sleep(LATENCY_S)
        return [(r["start"], r["end"]) for r in self._rows if user_id in r["user_ids"]]

    def insert(self, user_ids: list[str], start: int, end: int) -> int:
        time.sleep(LATENCY_S)
        bid = next(self._ids)
        self._rows.append({"id": bid, "user_ids": list(user_ids), "start": start, "end": end})
        return bid
