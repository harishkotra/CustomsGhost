# CustomsGhost benchmark report

Run `dev-deterministic` · dev · 6/36 planned system–case pairs processed.

Scope includes 9 questions across 3 selected tasks.
Generation model: qwen2.5-1.5b-instruct-q4_k_m
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | 0.00% | 0.00% | 2/2 | 16.67% | 73/75 |
| temporal_vector | 0.00% | 0.00% | 2/2 | 16.67% | 112/120 |
| graph | 0.00% | 0.00% | 1/1 | 0.00% | 7284/7284 |
| temporal_graph | 0.00% | 0.00% | 1/1 | 0.00% | 914/914 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 2/2 | 0.00% | 16.67% | 0 |
| vector | event_sorting | 0/0 | — | — | 0 |
| vector | perturbation_detection | 0/0 | — | — | 0 |
| temporal_vector | temporal_mcq | 2/2 | 0.00% | 16.67% | 0 |
| temporal_vector | event_sorting | 0/0 | — | — | 0 |
| temporal_vector | perturbation_detection | 0/0 | — | — | 0 |
| graph | temporal_mcq | 1/1 | 0.00% | 0.00% | 0 |
| graph | event_sorting | 0/0 | — | — | 0 |
| graph | perturbation_detection | 0/0 | — | — | 0 |
| temporal_graph | temporal_mcq | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph | event_sorting | 0/0 | — | — | 0 |
| temporal_graph | perturbation_detection | 0/0 | — | — | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector vs vector | answer_accuracy | 2 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_vector vs vector | evidence_recall | 2 | +0.00 pp | [+0.00, +0.00] pp |
| graph vs vector | answer_accuracy | 1 | +0.00 pp | — |
| graph vs vector | evidence_recall | 1 | -33.33 pp | — |
| temporal_graph vs vector | answer_accuracy | 1 | +0.00 pp | — |
| temporal_graph vs vector | evidence_recall | 1 | -33.33 pp | — |
| temporal_graph vs temporal_vector | answer_accuracy | 1 | +0.00 pp | — |
| temporal_graph vs temporal_vector | evidence_recall | 1 | -33.33 pp | — |
| temporal_graph vs graph | answer_accuracy | 1 | +0.00 pp | — |
| temporal_graph vs graph | evidence_recall | 1 | +0.00 pp | — |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
