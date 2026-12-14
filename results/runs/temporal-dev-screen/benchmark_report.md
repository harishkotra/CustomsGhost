# CustomsGhost benchmark report

Run `temporal-dev-screen` · dev · 192/192 planned system–case pairs processed.

Scope includes 48 questions across 8 selected tasks.
Generation model: none (retrieval diagnostic)
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | — | — | 0/48 | 9.69% | 85/302 |
| temporal_graph | — | — | 0/48 | 6.77% | 663/1034 |
| temporal_vector_v2 | — | — | 0/48 | 10.91% | 128/267 |
| temporal_graph_v2 | — | — | 0/48 | 10.49% | 824/2094 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 0/6 | — | 9.72% | 0 |
| vector | event_sorting | 0/6 | — | 0.00% | 0 |
| vector | perturbation_detection | 0/6 | — | 16.67% | 0 |
| vector | scenario_short_answer | 0/6 | — | 8.91% | 0 |
| vector | temporal_scenario_short_answer | 0/6 | — | 8.89% | 0 |
| vector | relative_time_qa | 0/6 | — | 0.00% | 0 |
| vector | open_ended | 0/6 | — | 33.33% | 0 |
| vector | context_misalignment | 0/6 | — | 0.00% | 0 |
| temporal_graph | temporal_mcq | 0/6 | — | 0.00% | 0 |
| temporal_graph | event_sorting | 0/6 | — | 0.00% | 0 |
| temporal_graph | perturbation_detection | 0/6 | — | 0.00% | 0 |
| temporal_graph | scenario_short_answer | 0/6 | — | 25.00% | 0 |
| temporal_graph | temporal_scenario_short_answer | 0/6 | — | 8.33% | 0 |
| temporal_graph | relative_time_qa | 0/6 | — | 4.17% | 0 |
| temporal_graph | open_ended | 0/6 | — | 16.67% | 0 |
| temporal_graph | context_misalignment | 0/6 | — | 0.00% | 0 |
| temporal_vector_v2 | temporal_mcq | 0/6 | — | 15.28% | 0 |
| temporal_vector_v2 | event_sorting | 0/6 | — | 4.17% | 0 |
| temporal_vector_v2 | perturbation_detection | 0/6 | — | 16.67% | 0 |
| temporal_vector_v2 | scenario_short_answer | 0/6 | — | 8.91% | 0 |
| temporal_vector_v2 | temporal_scenario_short_answer | 0/6 | — | 8.89% | 0 |
| temporal_vector_v2 | relative_time_qa | 0/6 | — | 0.00% | 0 |
| temporal_vector_v2 | open_ended | 0/6 | — | 33.33% | 0 |
| temporal_vector_v2 | context_misalignment | 0/6 | — | 0.00% | 0 |
| temporal_graph_v2 | temporal_mcq | 0/6 | — | 15.28% | 0 |
| temporal_graph_v2 | event_sorting | 0/6 | — | 4.17% | 0 |
| temporal_graph_v2 | perturbation_detection | 0/6 | — | 16.67% | 0 |
| temporal_graph_v2 | scenario_short_answer | 0/6 | — | 8.91% | 0 |
| temporal_graph_v2 | temporal_scenario_short_answer | 0/6 | — | 5.56% | 0 |
| temporal_graph_v2 | relative_time_qa | 0/6 | — | 0.00% | 0 |
| temporal_graph_v2 | open_ended | 0/6 | — | 33.33% | 0 |
| temporal_graph_v2 | context_misalignment | 0/6 | — | 0.00% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_graph vs vector | evidence_recall | 48 | -2.92 pp | [-12.48, +5.26] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
