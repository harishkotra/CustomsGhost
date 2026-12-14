# CustomsGhost benchmark report

Run `temporal-heldout-retrieval` · heldout · 640/640 planned system–case pairs processed.

Scope includes 160 questions across 8 selected tasks.
Generation model: none (retrieval diagnostic)
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | — | — | 0/160 | 4.78% | 153/312 |
| temporal_graph | — | — | 0/160 | 8.41% | 622/1099 |
| temporal_vector_v2 | — | — | 0/160 | 8.47% | 205/437 |
| temporal_graph_v2 | — | — | 0/160 | 8.47% | 892/2824 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 0/20 | — | 5.53% | 0 |
| vector | event_sorting | 0/20 | — | 10.83% | 0 |
| vector | perturbation_detection | 0/20 | — | 6.83% | 0 |
| vector | scenario_short_answer | 0/20 | — | 3.96% | 0 |
| vector | temporal_scenario_short_answer | 0/20 | — | 4.85% | 0 |
| vector | relative_time_qa | 0/20 | — | 2.67% | 0 |
| vector | open_ended | 0/20 | — | 0.00% | 0 |
| vector | context_misalignment | 0/20 | — | 3.61% | 0 |
| temporal_graph | temporal_mcq | 0/20 | — | 10.00% | 0 |
| temporal_graph | event_sorting | 0/20 | — | 4.17% | 0 |
| temporal_graph | perturbation_detection | 0/20 | — | 8.15% | 0 |
| temporal_graph | scenario_short_answer | 0/20 | — | 1.01% | 0 |
| temporal_graph | temporal_scenario_short_answer | 0/20 | — | 3.72% | 0 |
| temporal_graph | relative_time_qa | 0/20 | — | 12.67% | 0 |
| temporal_graph | open_ended | 0/20 | — | 11.00% | 0 |
| temporal_graph | context_misalignment | 0/20 | — | 16.60% | 0 |
| temporal_vector_v2 | temporal_mcq | 0/20 | — | 15.53% | 0 |
| temporal_vector_v2 | event_sorting | 0/20 | — | 3.75% | 0 |
| temporal_vector_v2 | perturbation_detection | 0/20 | — | 10.06% | 0 |
| temporal_vector_v2 | scenario_short_answer | 0/20 | — | 4.41% | 0 |
| temporal_vector_v2 | temporal_scenario_short_answer | 0/20 | — | 3.85% | 0 |
| temporal_vector_v2 | relative_time_qa | 0/20 | — | 7.67% | 0 |
| temporal_vector_v2 | open_ended | 0/20 | — | 4.17% | 0 |
| temporal_vector_v2 | context_misalignment | 0/20 | — | 18.33% | 0 |
| temporal_graph_v2 | temporal_mcq | 0/20 | — | 15.53% | 0 |
| temporal_graph_v2 | event_sorting | 0/20 | — | 3.75% | 0 |
| temporal_graph_v2 | perturbation_detection | 0/20 | — | 10.06% | 0 |
| temporal_graph_v2 | scenario_short_answer | 0/20 | — | 4.41% | 0 |
| temporal_graph_v2 | temporal_scenario_short_answer | 0/20 | — | 3.85% | 0 |
| temporal_graph_v2 | relative_time_qa | 0/20 | — | 7.67% | 0 |
| temporal_graph_v2 | open_ended | 0/20 | — | 4.17% | 0 |
| temporal_graph_v2 | context_misalignment | 0/20 | — | 18.33% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_graph vs vector | evidence_recall | 160 | +3.63 pp | [-0.35, +7.65] pp |
| temporal_vector_v2 vs vector | evidence_recall | 160 | +3.69 pp | [+0.57, +7.22] pp |
| temporal_graph_v2 vs vector | evidence_recall | 160 | +3.69 pp | [+0.57, +7.22] pp |
| temporal_graph_v2 vs temporal_graph | evidence_recall | 160 | +0.06 pp | [-3.60, +3.21] pp |
| temporal_graph_v2 vs temporal_vector_v2 | evidence_recall | 160 | +0.00 pp | [+0.00, +0.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
