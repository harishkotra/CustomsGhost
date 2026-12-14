# CustomsGhost benchmark report

Run `temporal-heldout-answers` · heldout · 108/108 planned system–case pairs processed.

Scope includes 36 questions across 3 selected tasks.
Generation model: qwen2.5-1.5b-instruct-q4_k_m
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | 36.11% | 36.11% | 36/36 | 6.11% | 64/190 |
| temporal_vector_v2 | 27.78% | 27.78% | 36/36 | 8.14% | 121/331 |
| temporal_graph_v2 | 30.56% | 30.56% | 36/36 | 8.14% | 958/3385 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 12/12 | 33.33% | 0.00% | 0 |
| vector | event_sorting | 12/12 | 16.67% | 6.94% | 0 |
| vector | perturbation_detection | 12/12 | 58.33% | 11.39% | 0 |
| temporal_vector_v2 | temporal_mcq | 12/12 | 16.67% | 8.33% | 0 |
| temporal_vector_v2 | event_sorting | 12/12 | 0.00% | 4.17% | 0 |
| temporal_vector_v2 | perturbation_detection | 12/12 | 66.67% | 11.91% | 0 |
| temporal_graph_v2 | temporal_mcq | 12/12 | 16.67% | 8.33% | 0 |
| temporal_graph_v2 | event_sorting | 12/12 | 0.00% | 4.17% | 0 |
| temporal_graph_v2 | perturbation_detection | 12/12 | 75.00% | 11.91% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector_v2 vs vector | answer_accuracy | 36 | -8.33 pp | [-21.62, +5.13] pp |
| temporal_vector_v2 vs vector | evidence_recall | 36 | +2.03 pp | [-2.47, +9.09] pp |
| temporal_graph_v2 vs vector | answer_accuracy | 36 | -5.56 pp | [-18.52, +6.50] pp |
| temporal_graph_v2 vs vector | evidence_recall | 36 | +2.03 pp | [-2.47, +9.09] pp |
| temporal_graph_v2 vs temporal_vector_v2 | answer_accuracy | 36 | +2.78 pp | [+0.00, +9.09] pp |
| temporal_graph_v2 vs temporal_vector_v2 | evidence_recall | 36 | +0.00 pp | [+0.00, +0.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
