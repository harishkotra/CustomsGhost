# CustomsGhost benchmark report

Run `tide-mac-fresh-deterministic` · heldout · 510/510 planned system–case pairs processed.

Scope includes 170 questions across 3 selected tasks.
Generation model: qwen2.5:14b
Judge models: none
Answer scoring: upstream deterministic; perturbation verdict only.

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | 42.17% | 50.59% | 170/170 | 7.44% | 24/59 |
| temporal_vector_v2 | 42.32% | 51.76% | 170/170 | 11.44% | 36/83 |
| temporal_graph_v2 | 42.32% | 51.76% | 170/170 | 11.44% | 357/1240 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 52/52 | 48.08% | 2.93% | 0 |
| vector | event_sorting | 31/31 | 12.90% | 5.91% | 0 |
| vector | perturbation_detection | 87/87 | 65.52% | 13.46% | 0 |
| temporal_vector_v2 | temporal_mcq | 52/52 | 53.85% | 7.40% | 0 |
| temporal_vector_v2 | event_sorting | 31/31 | 6.45% | 7.26% | 0 |
| temporal_vector_v2 | perturbation_detection | 87/87 | 66.67% | 19.67% | 0 |
| temporal_graph_v2 | temporal_mcq | 52/52 | 53.85% | 7.40% | 0 |
| temporal_graph_v2 | event_sorting | 31/31 | 6.45% | 7.26% | 0 |
| temporal_graph_v2 | perturbation_detection | 87/87 | 66.67% | 19.67% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector_v2 vs vector | answer_accuracy | 170 | +0.16 pp | [-5.56, +6.10] pp |
| temporal_vector_v2 vs vector | evidence_recall | 170 | +4.01 pp | [+1.28, +7.17] pp |
| temporal_graph_v2 vs vector | answer_accuracy | 170 | +0.16 pp | [-5.56, +6.10] pp |
| temporal_graph_v2 vs vector | evidence_recall | 170 | +4.01 pp | [+1.28, +7.17] pp |
| temporal_graph_v2 vs temporal_vector_v2 | answer_accuracy | 170 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph_v2 vs temporal_vector_v2 | evidence_recall | 170 | +0.00 pp | [+0.00, +0.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
