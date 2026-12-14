# CustomsGhost benchmark report

Run `dev-retrieval` · dev · 96/96 planned system–case pairs processed.

Scope includes 24 questions across 8 selected tasks.
Generation model: none (retrieval diagnostic)
Judge models: none

Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. Event sorting uses exact order. Free-form grading is unavailable without the council. Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.

| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |
|---|---:|---:|---:|---:|---:|
| vector | — | — | 0/24 | 12.64% | 154/394 |
| temporal_vector | — | — | 0/24 | 9.72% | 198/402 |
| graph | — | — | 0/24 | 6.94% | 790/2199 |
| temporal_graph | — | — | 0/24 | 11.11% | 630/919 |

| System | Task | Scored | Accuracy | Evidence recall | Failures |
|---|---|---:|---:|---:|---:|
| vector | temporal_mcq | 0/3 | — | 27.78% | 0 |
| vector | event_sorting | 0/3 | — | 0.00% | 0 |
| vector | perturbation_detection | 0/3 | — | 33.33% | 0 |
| vector | scenario_short_answer | 0/3 | — | 0.00% | 0 |
| vector | temporal_scenario_short_answer | 0/3 | — | 6.67% | 0 |
| vector | relative_time_qa | 0/3 | — | 0.00% | 0 |
| vector | open_ended | 0/3 | — | 33.33% | 0 |
| vector | context_misalignment | 0/3 | — | 0.00% | 0 |
| temporal_vector | temporal_mcq | 0/3 | — | 11.11% | 0 |
| temporal_vector | event_sorting | 0/3 | — | 0.00% | 0 |
| temporal_vector | perturbation_detection | 0/3 | — | 33.33% | 0 |
| temporal_vector | scenario_short_answer | 0/3 | — | 0.00% | 0 |
| temporal_vector | temporal_scenario_short_answer | 0/3 | — | 0.00% | 0 |
| temporal_vector | relative_time_qa | 0/3 | — | 0.00% | 0 |
| temporal_vector | open_ended | 0/3 | — | 33.33% | 0 |
| temporal_vector | context_misalignment | 0/3 | — | 0.00% | 0 |
| graph | temporal_mcq | 0/3 | — | 0.00% | 0 |
| graph | event_sorting | 0/3 | — | 0.00% | 0 |
| graph | perturbation_detection | 0/3 | — | 0.00% | 0 |
| graph | scenario_short_answer | 0/3 | — | 0.00% | 0 |
| graph | temporal_scenario_short_answer | 0/3 | — | 22.22% | 0 |
| graph | relative_time_qa | 0/3 | — | 0.00% | 0 |
| graph | open_ended | 0/3 | — | 33.33% | 0 |
| graph | context_misalignment | 0/3 | — | 0.00% | 0 |
| temporal_graph | temporal_mcq | 0/3 | — | 0.00% | 0 |
| temporal_graph | event_sorting | 0/3 | — | 0.00% | 0 |
| temporal_graph | perturbation_detection | 0/3 | — | 0.00% | 0 |
| temporal_graph | scenario_short_answer | 0/3 | — | 33.33% | 0 |
| temporal_graph | temporal_scenario_short_answer | 0/3 | — | 22.22% | 0 |
| temporal_graph | relative_time_qa | 0/3 | — | 0.00% | 0 |
| temporal_graph | open_ended | 0/3 | — | 33.33% | 0 |
| temporal_graph | context_misalignment | 0/3 | — | 0.00% | 0 |

| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |
|---|---|---:|---:|---:|
| temporal_vector vs vector | evidence_recall | 24 | -2.92 pp | [-7.86, +0.00] pp |
| graph vs vector | evidence_recall | 24 | -5.69 pp | [-18.12, +2.78] pp |
| temporal_graph vs vector | evidence_recall | 24 | -1.53 pp | [-15.36, +10.94] pp |
| temporal_graph vs temporal_vector | evidence_recall | 24 | +1.39 pp | [-11.68, +13.54] pp |
| temporal_graph vs graph | evidence_recall | 24 | +4.17 pp | [+0.00, +12.50] pp |

See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.
