# Huddle Team Slot Finder

Implementation of the Huddle take-home assignment.

## Setup

Python 3.11+ is required.

```bash
pip install -r requirements.txt
python scripts/generate_data.py
python -m pytest tests
python bench.py
python -m src.api
```

The deterministic fixture generator recreates 500 synthetic calendar users and
the fixed DST/interval edge-case users in `data/calendars.json`. Generate this
file before running tests or the benchmark.

## Implementation

- Interval-based common availability: convert each local working day to UTC,
  subtract merged busy intervals, intersect participants' free intervals, and
  emit starts on a 15-minute grid.
- DST-safe working hours: use each participant's IANA timezone independently
  for every local date.
- Booking API: `POST /bookings` rechecks availability and inserts while holding
  a process-local lock; conflicts return HTTP 409 with up to three alternatives.
- Optional ranking: comfort around local midday, core-hours fit, and buffer
  from working-day edges. The default slot finder remains earliest-first.

## Project notes

- `DECISIONS.md`: algorithm, concurrency, ranking, and trade-offs.
- `AGENT_SESSION.md`: reconstructed Huddle-specific implementation log and
  five-line override list.
- `BENCHMARK.md`: before/after and optimized benchmark results.
- `tests/locked/`: supplied locked tests; left unchanged.

The booking lock protects a single server process. A multi-process deployment
must enforce the same invariant transactionally in the database.
