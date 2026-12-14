# Evidence use and event ordering

## Why the earlier answer experiment regressed

The aggregate evidence recall gain came from the larger 160-case retrieval cohort. In the 36-case answer cohort, revised SelfGraph's macro recall rose from 6.11% to 8.14%, while accuracy fell from 13/36 to 11/36. Multiple-choice accuracy fell from 4/12 to 2/12 and perturbation accuracy rose from 7/12 to 9/12. The event-ordering subset went in the opposite direction on retrieval. Clause recall fell from 6.94% to 4.17%, the fraction of pairwise relationships ordered correctly fell from 59.72% to 52.78%, and exact order fell from 2/12 to 0/12.

Only nine of the 42 annotated event-date slots appeared anywhere in revised SelfGraph’s displayed excerpts or date metadata, versus 11 for vanilla. No revised-graph case displayed all of its annotated dates. A matching date can still belong to a different event. The [date-coverage audit](../results/event-evidence-prior-audit.json) records the counts.

The previous order responses were parseable. Revised SelfGraph copied the input sequence on 11 of 12 questions. Vanilla vector did so on 10. The two exact-order regressions had different evidence problems.

- In event_sorting:149, both systems missed every annotated clause. Revised SelfGraph sent baggage passages that discussed land travelers or other baggage categories. The question asked about airline crew allowances. The model returned the input sequence.
- In event_sorting:164, both systems covered 50% of the annotated clause IDs. Revised SelfGraph sent an excerpt about unrelated 2020 tax rules alongside older provisions and a dated 2017 clause. The chronology requires recognizing that enactment precedes first and second amendments. Clause-ID recall did not measure support for every event or whether the model knew which nearby dates belonged to which events.

The earlier experiment changed evidence selection and the resulting answer inputs together. These observed failures motivate a comparison with evidence held fixed.

## Development protocol

Cache one revised SelfGraph trace per public question at the previous 576-token allowance. Send the same excerpts, order and date metadata to the same local Qwen model in every policy. Gold order and clause IDs enter only the scoring step. Compare direct ordering, an evidence-first timeline note followed by the order, and pairwise comparisons aggregated into a maximum-agreement order. The two alternatives explicitly distinguish event identity, statutory prerequisites and the roles of nearby dates.

The pairwise policy alternates the displayed orientation of each pair. A null vote contributes no ordering constraint. A deterministic maximum-agreement sort resolves cyclic votes and uses input indices for remaining ties. Score answers with the pinned TIDE exact-order parser and report mean pairwise accuracy as a secondary metric.

The second development screen reuses the same byte-identical traces and tests two additional policies. Binary pairwise ordering uses A or B in place of event IDs because out-of-pair numeric responses appeared in the first screen. Source-anchored ordering has the model name one supporting document or abstain per event. The program then orders uniquely cited events by typed source dates while preserving the model's slots for unresolved events. Archive and OCR dates cannot trigger these corrections. A citation remains the model's attribution and can still be wrong.

A final development variant sends each A/B comparison as a separate request with the same evidence. This tests whether smaller comparisons reduce position copying and invalid votes. Select the best alternative by exact development accuracy, then mean pairwise accuracy, then the fixed preference order timeline, anchored, independent pairs, binary pairwise, numeric pairwise. Compare the selected alternative with the direct policy on 24 frozen event-ordering cases. Exclude every event case whose thread appeared in any previous held-out run. The unchanged original split also excludes development threads. The task-specific experiment uses event ordering as its primary endpoint.

## Development decision

| Policy | Exact order | Mean pairwise accuracy | Copied input order | Model calls |
|---|---:|---:|---:|---:|
| Direct | 0/10 | 36.67% | 9/10 | 10 |
| Timeline note | 0/10 | 40.00% | 8/10 | 10 |
| Numeric pairwise | 0/10 | 38.33% | 3/10 | 10 |
| Binary pairwise | 0/10 | 48.33% | 4/10 | 10 |
| Independent pairs | 0/10 | 38.33% | 2/10 | 48 |
| Source-anchored | 2/10 | 56.67% | 5/10 | 10 |

Every development policy used the same cached evidence for each question. Source-anchored ordering won on the prespecified exact-order metric and advanced to the fresh held-out test. Its cited-date correction changed one development prediction. Its two exact matches were already correct in the preceding model order, so those exact matches arose before the program reordered any dates. The experiment tests the complete evidence-use policy.

The frozen plan is in [configs/event-evidence-holdout.json](../configs/event-evidence-holdout.json). It excludes 110 event cases from already seen held-out threads. The 24 selected cases belong to 24 distinct threads. They share zero threads with the earlier held-out runs or the development cohort.

## Reproduction

The tested implementation was frozen at revision e1b629aac1bcbcd9188e76e7df31f2b210258b80. Run the same local model using the environment below. Use the pinned artifacts and the existing frozen TIDE split and evidence indexes.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 TIDE_COMPACT_EVIDENCE=1 TIDE_COMPACT_JSON=1
export LLM_BASE_URL=http://127.0.0.1:3111/v1 LLM_MODEL=qwen2.5-1.5b-instruct-q4_k_m
export LLM_ARTIFACT_SHA256="$(sha256sum data/models/qwen.gguf | cut -d ' ' -f 1)"
export CUSTOMSGHOST_CODE_REVISION=e1b629aac1bcbcd9188e76e7df31f2b210258b80
.venv/bin/python -m customsghost.event_benchmark \
  --run event-evidence-heldout --split heldout --per-task 24 \
  --exclude-cases configs/event-evidence-excluded-cases.json --policies direct anchored
```

Set the live investigation environment variable EVENT_ORDER_POLICY=anchored to enable source-anchored event answers. The saved benchmark exposes both policies without adjusting the default.

## Matched held-out results

All 48 predictions completed across 24 fresh threads. The two policies used the same cached evidence bytes per question.

| Policy | Exact order | Mean pairwise accuracy | Copied input order | Mean input tokens |
|---|---:|---:|---:|---:|
| Direct | 0/24 | 46.81% | 19/24 | 798 |
| Source-anchored | 4/24 | 53.75% | 5/24 | 896 |

The exact-order difference was +16.67 pp, 95% paired thread bootstrap interval +4.17 to +33.33 pp. The mean pairwise difference was +6.94 pp, 95% paired thread bootstrap interval -8.33 to +23.61 pp. The source-anchored policy won 4 cases and lost 0 on exact order. Both policies used 24 model requests. The exact paired two-sided test gives p = 0.125 for 4 wins and 0 losses. This small sample leaves the answer-accuracy gain uncertain.

The model supplied 46 usable dated citations across 16 questions. Typed-date sorting revised 11 model orders. The provisional model order scored 5/24 before sorting. The date rule added three exact matches and removed four. The measured improvement over direct ordering came from the policy as a whole. The date correction reduced exact accuracy relative to its own provisional answer on this cohort.

An exact day in a passage can refer to a different legal action. The typed-date correction constrains that risk by requiring a model attribution, a unique cited excerpt and an appropriate date field. It does not independently verify the attribution.

Case IDs where the alternative alone was correct are event_sorting:108, event_sorting:176, event_sorting:40, event_sorting:90. Cases where direct ordering alone was correct are none.

[Full scored run](../results/runs/event-evidence-heldout/benchmark_report.md) · [Machine-readable summary](../results/event-evidence-heldout-summary.json) · [Frozen settings and case IDs](../configs/event-evidence-holdout.json)

The run resumed with zero pending predictions. A reporting-only fix preserves each policy ID and its separate retrieval-system ID in trace exports. The original inference revision, cached evidence and scores were retained.
