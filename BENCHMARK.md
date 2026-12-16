# Benchmark results

Environment: Python 3.11, original supplied `data/calendars.json`, seed `7`.

| Version | Queries | p50 | p95 | Max | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Starter baseline (recorded before optimization) | 20 | 791.1 ms | 1,759.3 ms | 2,179.5 ms | over target |
| Optimized, original dataset | 200 | 0.8 ms | 1.6 ms | 2.4 ms | pass |

The starter's official 200-query run did not complete in the available
execution window. The recorded before/after comparison therefore uses the
same 20-query quick-run setting for the baseline; the optimized implementation
was also measured with the full 200-query setting against the original dataset.

Commands:
- Starter baseline: `python bench.py --n 20`
- Optimized official run: `python bench.py`

Results are machine- and load-dependent. The optimized p95 is below the
assignment's 50 ms threshold.
