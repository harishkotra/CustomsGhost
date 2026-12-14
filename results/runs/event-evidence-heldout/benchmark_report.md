# CustomsGhost benchmark report

Run `event-evidence-heldout` · heldout · 48/48 planned system–case pairs processed.

Scope includes 24 questions across 1 selected tasks.
Generation model: qwen2.5-1.5b-instruct-q4_k_m
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| direct | 0.00% | 0.00% | 24/24 | 10.76% | 1951/3574 |
| anchored | 16.67% | 16.67% | 24/24 | 10.76% | 1951/3574 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| direct | event_sorting | 24/24 | 0.00% | 10.76% | 0 |
| anchored | event_sorting | 24/24 | 16.67% | 10.76% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| anchored vs direct | answer_accuracy | 24 | +16.67 pp | [+4.17, +33.33] pp |
| anchored vs direct | event_pairwise_accuracy | 24 | +6.94 pp | [-8.33, +23.61] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
