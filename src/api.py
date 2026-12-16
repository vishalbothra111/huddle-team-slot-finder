"""Tiny HTTP API for common-slot lookup and atomic booking."""
import json
import threading
from dataclasses import replace
from datetime import timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from src import calendar_store
from src.calendar_store import to_min
from src.db import BookingStore
from src.slots import find_slots


def _fmt(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_server(users=None, port=0):
    users = users if users is not None else calendar_store.load()
    store = BookingStore()
    booking_lock = threading.RLock()

    def users_with_bookings(user_ids):
        effective = dict(users)
        for user_id in set(user_ids):
            if user_id in users:
                booked = store.bookings_for(user_id)
                effective[user_id] = replace(users[user_id], events=users[user_id].events + booked)
        return effective

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, code, payload):
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlparse(self.path)
            if url.path != "/slots":
                return self._send(404, {"error": "not found"})
            q = {key: value[0] for key, value in parse_qs(url.query).items()}
            try:
                user_ids = q["users"].split(",")
                duration = int(q["duration"])
                start = calendar_store.parse_iso(q["start"])
                end = calendar_store.parse_iso(q["end"])
                k = int(q.get("k", 5))
                with booking_lock:
                    effective = users_with_bookings(user_ids)
                slots = find_slots(effective, user_ids, duration, start, end, k)
            except (KeyError, ValueError, TypeError) as exc:
                return self._send(400, {"error": f"bad request: {exc}"})
            self._send(200, {"slots": [{"start": _fmt(s), "end": _fmt(e)} for s, e in slots]})

        def do_POST(self):
            if urlparse(self.path).path != "/bookings":
                return self._send(404, {"error": "not found"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                user_ids = body["user_ids"]
                if not isinstance(user_ids, list) or not user_ids or not all(isinstance(x, str) for x in user_ids):
                    raise ValueError("user_ids must be a non-empty list of strings")
                start_dt = calendar_store.parse_iso(body["start"])
                end_dt = calendar_store.parse_iso(body["end"])
                start, end = to_min(start_dt), to_min(end_dt)
                if end <= start:
                    raise ValueError("end must be after start")
                duration = end - start
            except (KeyError, ValueError, TypeError, json.JSONDecodeError) as exc:
                return self._send(400, {"error": f"bad request: {exc}"})

            with booking_lock:
                effective = users_with_bookings(user_ids)
                valid = find_slots(effective, user_ids, duration, start_dt, end_dt, 1)
                if valid and to_min(valid[0][0]) == start:
                    booking_id = store.insert(user_ids, start, end)
                    return self._send(201, {"id": booking_id, "start": _fmt(start_dt), "end": _fmt(end_dt)})
                alternatives = find_slots(
                    effective, user_ids, duration, start_dt,
                    start_dt.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=14), 3
                )
                return self._send(409, {"error": "conflict", "alternatives": [
                    {"start": _fmt(s), "end": _fmt(e)} for s, e in alternatives
                ]})

    class Server(ThreadingHTTPServer):
        request_queue_size = 128
        daemon_threads = True

    server = Server(("127.0.0.1", port), Handler)
    server.users = users
    server.store = store
    return server


if __name__ == "__main__":
    srv = make_server(port=8080)
    print("Huddle API on http://127.0.0.1:8080")
    srv.serve_forever()
