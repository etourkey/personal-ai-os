# Performance notes

Run the benchmark from the repository root (with dependencies installed):

```bash
PYTHONPATH=. python scripts/benchmark_workspace.py
```

It generates 10,000 synthetic memory records and 2,000 synthetic six-agent runs in a temporary directory, then measures five repeated local TestClient requests/recall operations. Use `--memories`, `--runs`, and `--repeats` to vary the load. No real workspace state or model service is used.

Example baseline vs. optimized measurements on one development machine:

| Operation | Original implementation | Optimized implementation |
| --- | ---: | ---: |
| Initial workspace endpoints, response bytes | 15,565,625 | 75 |
| Initial workspace endpoints, median sequential time | 608.9 ms | 13.2 ms |
| Memory collection, response bytes | 3,137,657 | 15,611 |
| Memory collection, median time | 139.4 ms | 51.9 ms |
| Top-k lexical recall, median time | 293.7 ms (access-time rewrite) | 105.6 ms (read-only recall) |

Both recall checks selected the matching "unique orchard apples" record. These local API timings are not browser-rendering times or a performance guarantee. The initial Today card in this benchmark has no active goal; non-empty workspaces have additional bounded response bytes. The original UI fetched its initial endpoints concurrently; sequential timing provides a reproducible comparison of aggregate API work, not the original page-load wall clock. Model latency depends on the selected provider and is intentionally not measured here.

To independently compare with the previous implementation, check out the earlier commit (`e21588397901da2fe1063938280c06fb4708292f`) in a separate workspace and run this script with the earlier checkout as the working directory and `PYTHONPATH=.`, passing `--legacy`. This selects the original endpoints and access-time behavior; the same synthetic workload is generated.

## What's still intentionally unchanged

- Persistent JSON is still read on demand and atomic writes replace entire files. Memory usage and latency at high scale warrant separate benchmarks before any SQLite migration. No user data migration is required for these optimizations.
- Recall is lexical, not embedding-based; semantic retrieval can be a separate local-first contribution.
- Browser speech recognition remains browser-dependent and may use a service; offline speech engines are a separate feature.
- The full six-agent pipeline remains explicit; simple local commands use deterministic routing and optional ordinary conversation uses a single model call. Model context consent and proposal approval remain independent.
