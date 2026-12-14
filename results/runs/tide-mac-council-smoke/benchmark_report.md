# CustomsGhost benchmark report

Run `tide-mac-council-smoke` · dev · 24/24 planned system–case pairs processed.

Scope includes 8 questions across 8 selected tasks.
Generation model: qwen2.5:14b
Judge models: gemma3:12b, phi4:14b, mistral-nemo:12b
Answer scoring: TIDE strict accuracy; local replacement council/date-gating; partial scores retained.

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | 50.00% | 50.00% | 8/8 | 16.67% | 43/129 |
| temporal_vector_v2 | 50.00% | 50.00% | 8/8 | 25.00% | 60/73 |
| temporal_graph_v2 | 50.00% | 50.00% | 8/8 | 25.00% | 1337/2095 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 1/1 | 100.00% | 33.33% | 0 |
| vector | event_sorting | 1/1 | 100.00% | 0.00% | 0 |
| vector | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |
| vector | scenario_short_answer | 1/1 | 0.00% | 0.00% | 0 |
| vector | temporal_scenario_short_answer | 1/1 | 100.00% | 0.00% | 0 |
| vector | relative_time_qa | 1/1 | 0.00% | 0.00% | 0 |
| vector | open_ended | 1/1 | 0.00% | 0.00% | 0 |
| vector | context_misalignment | 1/1 | 0.00% | 0.00% | 0 |
| temporal_vector_v2 | temporal_mcq | 1/1 | 100.00% | 100.00% | 0 |
| temporal_vector_v2 | event_sorting | 1/1 | 100.00% | 0.00% | 0 |
| temporal_vector_v2 | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |
| temporal_vector_v2 | scenario_short_answer | 1/1 | 0.00% | 0.00% | 0 |
| temporal_vector_v2 | temporal_scenario_short_answer | 1/1 | 100.00% | 0.00% | 0 |
| temporal_vector_v2 | relative_time_qa | 1/1 | 0.00% | 0.00% | 0 |
| temporal_vector_v2 | open_ended | 1/1 | 0.00% | 0.00% | 0 |
| temporal_vector_v2 | context_misalignment | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph_v2 | temporal_mcq | 1/1 | 100.00% | 100.00% | 0 |
| temporal_graph_v2 | event_sorting | 1/1 | 100.00% | 0.00% | 0 |
| temporal_graph_v2 | perturbation_detection | 1/1 | 100.00% | 100.00% | 0 |
| temporal_graph_v2 | scenario_short_answer | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph_v2 | temporal_scenario_short_answer | 1/1 | 100.00% | 0.00% | 0 |
| temporal_graph_v2 | relative_time_qa | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph_v2 | open_ended | 1/1 | 0.00% | 0.00% | 0 |
| temporal_graph_v2 | context_misalignment | 1/1 | 0.00% | 0.00% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector_v2 vs vector | answer_accuracy | 8 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_vector_v2 vs vector | evidence_recall | 8 | +8.33 pp | [+0.00, +16.67] pp |
| temporal_graph_v2 vs vector | answer_accuracy | 8 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph_v2 vs vector | evidence_recall | 8 | +8.33 pp | [+0.00, +16.67] pp |
| temporal_graph_v2 vs temporal_vector_v2 | answer_accuracy | 8 | +0.00 pp | [+0.00, +0.00] pp |
| temporal_graph_v2 vs temporal_vector_v2 | evidence_recall | 8 | +0.00 pp | [+0.00, +0.00] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
