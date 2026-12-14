# CustomsGhost benchmark report

Run `temporal-dev-final` · dev · 256/256 planned system–case pairs processed.

Scope includes 64 questions across 8 selected tasks.
Generation model: none (retrieval diagnostic)
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | — | — | 0/64 | 9.22% | 103/234 |
| temporal_graph | — | — | 0/64 | 5.86% | 662/1183 |
| temporal_vector_v2 | — | — | 0/64 | 12.01% | 135/336 |
| temporal_graph_v2 | — | — | 0/64 | 12.01% | 818/2950 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 0/8 | — | 10.42% | 0 |
| vector | event_sorting | 0/8 | — | 0.00% | 0 |
| vector | perturbation_detection | 0/8 | — | 16.67% | 0 |
| vector | scenario_short_answer | 0/8 | — | 6.68% | 0 |
| vector | temporal_scenario_short_answer | 0/8 | — | 6.67% | 0 |
| vector | relative_time_qa | 0/8 | — | 0.00% | 0 |
| vector | open_ended | 0/8 | — | 29.17% | 0 |
| vector | context_misalignment | 0/8 | — | 4.17% | 0 |
| temporal_graph | temporal_mcq | 0/8 | — | 0.00% | 0 |
| temporal_graph | event_sorting | 0/8 | — | 0.00% | 0 |
| temporal_graph | perturbation_detection | 0/8 | — | 4.17% | 0 |
| temporal_graph | scenario_short_answer | 0/8 | — | 18.75% | 0 |
| temporal_graph | temporal_scenario_short_answer | 0/8 | — | 8.33% | 0 |
| temporal_graph | relative_time_qa | 0/8 | — | 3.12% | 0 |
| temporal_graph | open_ended | 0/8 | — | 12.50% | 0 |
| temporal_graph | context_misalignment | 0/8 | — | 0.00% | 0 |
| temporal_vector_v2 | temporal_mcq | 0/8 | — | 14.58% | 0 |
| temporal_vector_v2 | event_sorting | 0/8 | — | 3.12% | 0 |
| temporal_vector_v2 | perturbation_detection | 0/8 | — | 16.67% | 0 |
| temporal_vector_v2 | scenario_short_answer | 0/8 | — | 19.18% | 0 |
| temporal_vector_v2 | temporal_scenario_short_answer | 0/8 | — | 9.17% | 0 |
| temporal_vector_v2 | relative_time_qa | 0/8 | — | 0.00% | 0 |
| temporal_vector_v2 | open_ended | 0/8 | — | 29.17% | 0 |
| temporal_vector_v2 | context_misalignment | 0/8 | — | 4.17% | 0 |
| temporal_graph_v2 | temporal_mcq | 0/8 | — | 14.58% | 0 |
| temporal_graph_v2 | event_sorting | 0/8 | — | 3.12% | 0 |
| temporal_graph_v2 | perturbation_detection | 0/8 | — | 16.67% | 0 |
| temporal_graph_v2 | scenario_short_answer | 0/8 | — | 19.18% | 0 |
| temporal_graph_v2 | temporal_scenario_short_answer | 0/8 | — | 9.17% | 0 |
| temporal_graph_v2 | relative_time_qa | 0/8 | — | 0.00% | 0 |
| temporal_graph_v2 | open_ended | 0/8 | — | 29.17% | 0 |
| temporal_graph_v2 | context_misalignment | 0/8 | — | 4.17% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_graph vs vector | evidence_recall | 64 | -3.36 pp | [-12.05, +3.13] pp |
| temporal_vector_v2 vs vector | evidence_recall | 64 | +2.79 pp | [+0.26, +6.93] pp |
| temporal_graph_v2 vs vector | evidence_recall | 64 | +2.79 pp | [+0.26, +6.93] pp |
| temporal_graph_v2 vs temporal_graph | evidence_recall | 64 | +6.15 pp | [+0.46, +14.04] pp |
| temporal_graph_v2 vs temporal_vector_v2 | evidence_recall | 64 | +0.00 pp | [+0.00, +0.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
