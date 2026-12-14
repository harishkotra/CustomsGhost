# CustomsGhost benchmark report

Run `dev-compact` · dev · 12/12 planned system–case pairs processed.

Scope includes 3 questions across 3 selected tasks.
Generation model: qwen2.5-1.5b-instruct-q4_k_m
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | 66.67% | 66.67% | 3/3 | 44.44% | 56/109 |
| temporal_vector | 66.67% | 66.67% | 3/3 | 44.44% | 96/138 |
| graph | 0.00% | 0.00% | 3/3 | 0.00% | 671/7132 |
| temporal_graph | 0.00% | 0.00% | 3/3 | 0.00% | 510/1085 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 1/1 | 100.00% | 33.33% | 0 |
| vector | event_sorting | 1/1 | 0.00% | 0.00% | 0 |
| vector | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |
| temporal_vector | temporal_mcq | 1/1 | 100.00% | 33.33% | 0 |
| temporal_vector | event_sorting | 1/1 | 0.00% | 0.00% | 0 |
| temporal_vector | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |
| graph | temporal_mcq | 1/1 | 0.00% | 0.00% | 0 |
| graph | event_sorting | 1/1 | 0.00% | 0.00% | 0 |
| graph | perturbation_detection | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph | temporal_mcq | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph | event_sorting | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph | perturbation_detection | 1/1 | 0.00% | 0.00% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector vs vector | answer_accuracy | 3 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_vector vs vector | evidence_recall | 3 | +0.00 pp | [+0.00, +0.00] pp |
| graph vs vector | answer_accuracy | 3 | -66.67 pp | [-100.00, +0.00] pp |
| graph vs vector | evidence_recall | 3 | -44.44 pp | [-100.00, +0.00] pp |
| temporal_graph vs vector | answer_accuracy | 3 | -66.67 pp | [-100.00, +0.00] pp |
| temporal_graph vs vector | evidence_recall | 3 | -44.44 pp | [-100.00, +0.00] pp |
| temporal_graph vs temporal_vector | answer_accuracy | 3 | -66.67 pp | [-100.00, +0.00] pp |
| temporal_graph vs temporal_vector | evidence_recall | 3 | -44.44 pp | [-100.00, +0.00] pp |
| temporal_graph vs graph | answer_accuracy | 3 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph vs graph | evidence_recall | 3 | +0.00 pp | [+0.00, +0.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
