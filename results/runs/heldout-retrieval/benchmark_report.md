# CustomsGhost benchmark report

Run `heldout-retrieval` · heldout · 256/256 planned system–case pairs processed.

Scope includes 64 questions across 8 selected tasks.
Generation model: none (retrieval diagnostic)
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | — | — | 0/64 | 3.60% | 116/343 |
| temporal_vector | — | — | 0/64 | 2.06% | 168/395 |
| graph | — | — | 0/64 | 1.73% | 592/1138 |
| temporal_graph | — | — | 0/64 | 4.08% | 557/866 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 0/8 | — | 0.00% | 0 |
| vector | event_sorting | 0/8 | — | 0.00% | 0 |
| vector | perturbation_detection | 0/8 | — | 2.50% | 0 |
| vector | scenario_short_answer | 0/8 | — | 0.00% | 0 |
| vector | temporal_scenario_short_answer | 0/8 | — | 1.79% | 0 |
| vector | relative_time_qa | 0/8 | — | 10.42% | 0 |
| vector | open_ended | 0/8 | — | 6.25% | 0 |
| vector | context_misalignment | 0/8 | — | 7.84% | 0 |
| temporal_vector | temporal_mcq | 0/8 | — | 0.00% | 0 |
| temporal_vector | event_sorting | 0/8 | — | 0.00% | 0 |
| temporal_vector | perturbation_detection | 0/8 | — | 5.00% | 0 |
| temporal_vector | scenario_short_answer | 0/8 | — | 0.00% | 0 |
| temporal_vector | temporal_scenario_short_answer | 0/8 | — | 0.00% | 0 |
| temporal_vector | relative_time_qa | 0/8 | — | 6.25% | 0 |
| temporal_vector | open_ended | 0/8 | — | 0.00% | 0 |
| temporal_vector | context_misalignment | 0/8 | — | 5.23% | 0 |
| graph | temporal_mcq | 0/8 | — | 0.00% | 0 |
| graph | event_sorting | 0/8 | — | 0.00% | 0 |
| graph | perturbation_detection | 0/8 | — | 5.00% | 0 |
| graph | scenario_short_answer | 0/8 | — | 0.00% | 0 |
| graph | temporal_scenario_short_answer | 0/8 | — | 0.00% | 0 |
| graph | relative_time_qa | 0/8 | — | 0.00% | 0 |
| graph | open_ended | 0/8 | — | 0.00% | 0 |
| graph | context_misalignment | 0/8 | — | 8.85% | 0 |
| temporal_graph | temporal_mcq | 0/8 | — | 0.00% | 0 |
| temporal_graph | event_sorting | 0/8 | — | 0.00% | 0 |
| temporal_graph | perturbation_detection | 0/8 | — | 17.50% | 0 |
| temporal_graph | scenario_short_answer | 0/8 | — | 6.25% | 0 |
| temporal_graph | temporal_scenario_short_answer | 0/8 | — | 0.00% | 0 |
| temporal_graph | relative_time_qa | 0/8 | — | 0.00% | 0 |
| temporal_graph | open_ended | 0/8 | — | 0.00% | 0 |
| temporal_graph | context_misalignment | 0/8 | — | 8.85% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector vs vector | evidence_recall | 64 | -1.54 pp | [-3.65, +0.39] pp |
| graph vs vector | evidence_recall | 64 | -1.87 pp | [-4.20, +0.29] pp |
| temporal_graph vs vector | evidence_recall | 64 | +0.48 pp | [-3.19, +4.61] pp |
| temporal_graph vs temporal_vector | evidence_recall | 64 | +2.02 pp | [-1.62, +6.30] pp |
| temporal_graph vs graph | evidence_recall | 64 | +2.34 pp | [+0.00, +6.14] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
