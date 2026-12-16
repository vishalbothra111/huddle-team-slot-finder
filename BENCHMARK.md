# Benchmark results

Environment: supplied Python runtime, deterministic benchmark seed (`7`).
Timings are environment-dependent.

| Version | Queries | p50 | p95 | Max | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Starter (`d2c6893`) | 20 | 791.1 ms | 1,759.3 ms | 2,179.5 ms | over target |
| Updated | 20 | 0.8 ms | 1.2 ms | 1.5 ms | pass |
| Updated (official run) | 200 | 0.7 ms | 1.5 ms | 2.2 ms | pass |

The starter's official 200-query run did not complete within the available
execution window, so the before/after comparison uses the same 20-query quick
run setting. The updated implementation's 200-query result is reported
separately above.
