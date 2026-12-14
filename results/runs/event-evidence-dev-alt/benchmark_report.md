# CustomsGhost benchmark report

Run `event-evidence-dev-alt` · dev · 20/20 planned system–case pairs processed.

Scope includes 10 questions across 1 selected tasks.
Generation model: qwen2.5-1.5b-instruct-q4_k_m
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| anchored | 20.00% | 20.00% | 10/10 | 5.83% | 2574/6078 |
| pairwise_binary | 0.00% | 0.00% | 10/10 | 5.83% | 2574/6078 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| anchored | event_sorting | 10/10 | 20.00% | 5.83% | 0 |
| pairwise_binary | event_sorting | 10/10 | 0.00% | 5.83% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
