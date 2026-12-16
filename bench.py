"""Benchmark for find_slots.

    python bench.py            # 200 queries (the official number)
    python bench.py --n 20     # quick run while iterating

Each query: a group of 2-20 people from the same region, a 30/45/60-minute
meeting, a 14-day window, k=5. Prints p50 / p95 / max latency.
"""
import argparse
import random
import statistics
import time
from datetime import datetime, timedelta, timezone

from src import calendar_store
from src.slots import find_slots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    raw_regions = {}
    import json
    with open(calendar_store.DEFAULT_PATH) as f:
        for u in json.load(f)["users"]:
            if u["region"] != "trap":
                raw_regions.setdefault(u["region"], []).append(u["id"])
    users = calendar_store.load()
    rng = random.Random(args.seed)
    queries = []
    for _ in range(args.n):
        region = rng.choice(sorted(raw_regions))
        group = rng.sample(raw_regions[region], rng.randint(2, 20))
        start = datetime(2027, 3, 8, tzinfo=timezone.utc) + timedelta(days=rng.randint(0, 13))
        queries.append((group, rng.choice([30, 45, 60]), start, start + timedelta(days=14)))
    times, found = [], 0
    for i, (group, dur, ws, we) in enumerate(queries, 1):
        t0 = time.perf_counter()
        slots = find_slots(users, group, dur, ws, we, 5)
        times.append((time.perf_counter() - t0) * 1000)
        found += bool(slots)
        if i % 20 == 0:
            print(f"  {i}/{len(queries)} done", flush=True)
    times.sort()
    p95 = times[max(0, int(len(times) * 0.95) - 1)]
    print(f"queries={len(times)}  with_slots={found}")
    print(f"p50={statistics.median(times):.1f} ms  p95={p95:.1f} ms  max={times[-1]:.1f} ms")
    print("PASS" if p95 < 50 else "FAIL", "(target: p95 < 50 ms)")


if __name__ == "__main__":
    main()
