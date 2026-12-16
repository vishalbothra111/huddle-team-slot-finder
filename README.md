# Huddle Team Slot Finder

Implementation of the Huddle take-home assignment.

## Setup

Python 3.11+ is required. The original supplied calendar dataset is committed
at `data/calendars.json`; no fixture generation step is needed.

```bash
pip install -r requirements.txt
python -m pytest tests
python bench.py
python -m src.api
```

The application and tests load the committed dataset directly. Its SHA-256 is
`0b96c2cc618a15862a532c18b3507ccf9269c65cea6cd0c431a94d1da950288`.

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
- `tests/locked/`: supplied locked tests.
