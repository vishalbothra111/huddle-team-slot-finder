# Benchmark results

Environment: Python 3.11, supplied deterministic calendar fixture, seed `7`.
The starter and optimized versions were run in the same environment with the
same 20-query benchmark settings for the before/after comparison.

| Version | Queries | p50 | p95 | Max | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Starter (`d2c6893`) | 20 | 1,364.7 ms | 2,747.2 ms | 3,441.3 ms | over target |
| Optimized | 20 | 0.6 ms | 1.9 ms | 1.9 ms | pass |
| Optimized (official run) | 200 | 0.8 ms | 1.5 ms | 2.5 ms | pass |

The starter's official 200-query run did not complete within the available
execution window, so the comparable before/after result uses 20 queries on
both versions. The optimized implementation was also run with the full
200-query setting required by the brief.

Commands:
- Starter: `python bench.py --n 20`
- Optimized comparison: `python bench.py --n 20`
- Optimized official run: `python bench.py`

Results are machine- and load-dependent; the measured optimized p95 is well
below the assignment's 50 ms threshold.
