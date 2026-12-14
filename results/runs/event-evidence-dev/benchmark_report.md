# CustomsGhost benchmark report

Run `event-evidence-dev` · dev · 30/30 planned system–case pairs processed.

Scope includes 10 questions across 1 selected tasks.
Generation model: qwen2.5-1.5b-instruct-q4_k_m
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| direct | 0.00% | 0.00% | 10/10 | 5.83% | 2574/6078 |
| timeline | 0.00% | 0.00% | 10/10 | 5.83% | 2574/6078 |
| pairwise | 0.00% | 0.00% | 10/10 | 5.83% | 2574/6078 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| direct | event_sorting | 10/10 | 0.00% | 5.83% | 0 |
| timeline | event_sorting | 10/10 | 0.00% | 5.83% | 0 |
| pairwise | event_sorting | 10/10 | 0.00% | 5.83% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| timeline vs direct | answer_accuracy | 10 | +0.00 pp | [+0.00, +0.00] pp |
| timeline vs direct | event_pairwise_accuracy | 10 | +3.33 pp | [-5.00, +15.00] pp |
| pairwise vs direct | answer_accuracy | 10 | +0.00 pp | [+0.00, +0.00] pp |
| pairwise vs direct | event_pairwise_accuracy | 10 | +1.67 pp | [-16.67, +20.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
