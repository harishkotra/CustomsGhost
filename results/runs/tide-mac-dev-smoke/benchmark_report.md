# CustomsGhost benchmark report

Run `tide-mac-dev-smoke` · dev · 9/9 planned system–case pairs processed.

Scope includes 3 questions across 3 selected tasks.
Generation model: qwen2.5:14b
Judge models: none
Answer scoring: upstream deterministic; perturbation verdict only.

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | 100.00% | 100.00% | 3/3 | 44.44% | 25/40 |
| temporal_vector_v2 | 100.00% | 100.00% | 3/3 | 66.67% | 43/64 |
| temporal_graph_v2 | 100.00% | 100.00% | 3/3 | 66.67% | 1294/2417 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 1/1 | 100.00% | 33.33% | 0 |
| vector | event_sorting | 1/1 | 100.00% | 0.00% | 0 |
| vector | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |
| temporal_vector_v2 | temporal_mcq | 1/1 | 100.00% | 100.00% | 0 |
| temporal_vector_v2 | event_sorting | 1/1 | 100.00% | 0.00% | 0 |
| temporal_vector_v2 | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |
| temporal_graph_v2 | temporal_mcq | 1/1 | 100.00% | 100.00% | 0 |
| temporal_graph_v2 | event_sorting | 1/1 | 100.00% | 0.00% | 0 |
| temporal_graph_v2 | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector_v2 vs vector | answer_accuracy | 3 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_vector_v2 vs vector | evidence_recall | 3 | +22.22 pp | [+0.00, +66.67] pp |
| temporal_graph_v2 vs vector | answer_accuracy | 3 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph_v2 vs vector | evidence_recall | 3 | +22.22 pp | [+0.00, +66.67] pp |
| temporal_graph_v2 vs temporal_vector_v2 | answer_accuracy | 3 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph_v2 vs temporal_vector_v2 | evidence_recall | 3 | +0.00 pp | [+0.00, +0.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
