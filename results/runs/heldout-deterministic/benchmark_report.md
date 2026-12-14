# CustomsGhost benchmark report

Run `heldout-deterministic` · heldout · 48/48 planned system–case pairs processed.

Scope includes 12 questions across 3 selected tasks.
Generation model: qwen2.5-1.5b-instruct-q4_k_m
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | 41.67% | 41.67% | 12/12 | 0.00% | 78/171 |
| temporal_vector | 41.67% | 41.67% | 12/12 | 0.00% | 112/197 |
| graph | 41.67% | 41.67% | 12/12 | 0.00% | 821/3864 |
| temporal_graph | 41.67% | 41.67% | 12/12 | 8.33% | 550/742 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 4/4 | 75.00% | 0.00% | 0 |
| vector | event_sorting | 4/4 | 0.00% | 0.00% | 0 |
| vector | perturbation_detection | 4/4 | 50.00% | 0.00% | 0 |
| temporal_vector | temporal_mcq | 4/4 | 75.00% | 0.00% | 0 |
| temporal_vector | event_sorting | 4/4 | 0.00% | 0.00% | 0 |
| temporal_vector | perturbation_detection | 4/4 | 50.00% | 0.00% | 0 |
| graph | temporal_mcq | 4/4 | 75.00% | 0.00% | 0 |
| graph | event_sorting | 4/4 | 0.00% | 0.00% | 0 |
| graph | perturbation_detection | 4/4 | 50.00% | 0.00% | 0 |
| temporal_graph | temporal_mcq | 4/4 | 75.00% | 0.00% | 0 |
| temporal_graph | event_sorting | 4/4 | 0.00% | 0.00% | 0 |
| temporal_graph | perturbation_detection | 4/4 | 50.00% | 25.00% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector vs vector | answer_accuracy | 12 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_vector vs vector | evidence_recall | 12 | +0.00 pp | [+0.00, +0.00] pp |
| graph vs vector | answer_accuracy | 12 | +0.00 pp | [+0.00, +0.00] pp |
| graph vs vector | evidence_recall | 12 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph vs vector | answer_accuracy | 12 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph vs vector | evidence_recall | 12 | +8.33 pp | [+0.00, +33.33] pp |
| temporal_graph vs temporal_vector | answer_accuracy | 12 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph vs temporal_vector | evidence_recall | 12 | +8.33 pp | [+0.00, +33.33] pp |
| temporal_graph vs graph | answer_accuracy | 12 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph vs graph | evidence_recall | 12 | +8.33 pp | [+0.00, +33.33] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
