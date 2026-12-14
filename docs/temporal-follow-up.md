# Temporal retrieval follow-up

## Why the original run tied

The original answer run found an annotated clause in one of 12 Full SelfGraph cases and zero vanilla cases. That sole hit was the incorrect verdict in `perturbation_detection:441`. Both systems gave the same parsed prediction on all four multiple-choice questions and all four perturbation statements. Their event orders differed on two cases, but neither system sorted any of the four correctly. The evidence was too sparse to test whether better grounding reliably changed the model's answers.

Development traces show several retrieval bottlenecks. The lexical graph seeds repeatedly surfaced English 1969 Act passages for English descriptions of later bilingual rules. The event sorter searched for one concatenated description, allowing one topic to dominate the evidence. The original development retrieval screen resolved only one as-of date across 24 questions. Longer inputs such as “August 2015 … roughly three months later” require a search window even without a precise cutoff. The indexed change edges also have unresolved effective dates, which limits legal version exclusion.

A post-freeze replay of the 24 original development queries found at least one annotated clause in the raw SDK candidate pool for 11 questions. Only four of those queries sent an annotated clause in the original context. Seven hits were lost between candidate discovery and prompt construction. The vanilla top-ten pool contained evidence for seven questions and the packed context kept it in five. These are stage diagnostics with different candidate-pool definitions. The [replay audit](../results/temporal-development-stage-audit.json) records the affected case and clause IDs.

## Revision

- Retrieve each shuffled event separately. Allocate evidence slots round-robin across events and deduplicate parent clauses.
- Rank evidence using precise dates, month and year windows, and relative offsets from an identifiable anchor. Consider each dated answer option equally when every option supplies a date window. Treat archival and OCR dates as relevance clues. Exclude documents on legal grounds only for explicit historical cutoffs and supported validity bounds.
- Seed SelfGraph with up to 12 multilingual candidates and the existing lexical and instrument anchors. Retrieve reachable source passages through the SDK and rerank the candidates. Use the same multilingual ranking and date signals in a new vector-only arm that isolates the contribution of graph expansion and reranking.
- Use the same shorter source headers and 576-token evidence budget for every arm in the final comparison. Original source IDs, dates and passages remain in the traces.

The 48-case development screen tested the initial routing design. The 64-case development run tested stronger statutory identifier matching, date cues from options, shorter evidence headers and event-aware excerpt allocation. Both screens used the original development split. The follow-up excludes every case from the 64-case previous held-out sample before selecting fresh cases from the existing frozen partition. The 36-answer comparison is a subset of the 160-case retrieval comparison.

## Development decision

The 48-case screen measured 9.69% macro evidence recall for vanilla vector, 6.77% for the original SelfGraph, 10.91% for revised temporal vector and 10.49% for revised SelfGraph. The final 64-case development run measured 9.22%, 5.86%, 12.01% and 12.01%, respectively. The revised systems were carried forward together to test whether the shared temporal changes generalize and whether SDK expansion contributes independently.

## Reproduction

The plan is in [configs/temporal-follow-up.json](../configs/temporal-follow-up.json). Use the same local Qwen2.5-1.5B-Instruct Q4_K_M generator as the first experiment. Scoring uses upstream deterministic TIDE components for multiple choice, exact event ordering and perturbation verdicts. Retrieval diagnostics cover all eight tasks.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
export TIDE_COMPACT_EVIDENCE=1 TIDE_COMPACT_JSON=1
export LLM_BASE_URL=http://127.0.0.1:3111/v1
export LLM_MODEL=qwen2.5-1.5b-instruct-q4_k_m
export LLM_ARTIFACT_SHA256="$(sha256sum data/models/qwen.gguf | cut -d ' ' -f 1)"
export CUSTOMSGHOST_CODE_REVISION=26f10f4d46c21cb86da9b932dd252bf5c5a67374

.venv/bin/python -m customsghost benchmark --run temporal-heldout-answers \
  --split heldout --exclude-cases configs/previous-heldout-cases.json --per-task 12 \
  --tasks temporal_mcq event_sorting perturbation_detection \
  --systems vector temporal_vector_v2 temporal_graph_v2 --budget 576 --output-tokens 64

.venv/bin/python -m customsghost benchmark --run temporal-heldout-retrieval \
  --split heldout --exclude-cases configs/previous-heldout-cases.json --per-task 20 \
  --systems vector temporal_graph temporal_vector_v2 temporal_graph_v2 \
  --budget 576 --output-tokens 64 --retrieval-only
```

## Fresh held-out results

The sealed cohorts contained 36 answer-scored cases and 160 retrieval cases. They had zero overlap with the previous held-out sample. Both runs completed every planned system–case pair.

| System | Macro answer accuracy | Correct / scored | Macro evidence recall | At least one annotated clause | Retrieval p50 / p95 |
|---|---:|---:|---:|---:|---:|
| Vanilla vector | 36.11% | 13/36 | 4.78% | 16.25% | 153 / 312 ms |
| Original SelfGraph | — | — | 8.41% | 18.75% | 622 / 1099 ms |
| Matched temporal vector | 27.78% | 10/36 | 8.47% | 21.25% | 205 / 437 ms |
| Revised SelfGraph | 30.56% | 11/36 | 8.47% | 21.25% | 892 / 2824 ms |

| Revised SelfGraph comparison | Difference | 95% paired thread bootstrap interval | Wins / losses |
|---|---:|---:|---:|
| Answer accuracy against vanilla vector | -5.56 pp | -18.52 to +6.50 pp | 2 / 4 |
| Answer accuracy against matched temporal vector | +2.78 pp | +0.00 to +9.09 pp | 1 / 0 |
| Evidence recall against vanilla vector | +3.69 pp | +0.57 to +7.22 pp | 15 / 6 |
| Evidence recall against matched temporal vector | +0.00 pp | +0.00 to +0.00 pp | 0 / 0 |
| Evidence recall against original SelfGraph | +0.06 pp | -3.60 to +3.21 pp | 18 / 13 |

| Answer-scored task | Vanilla vector | Matched temporal vector | Revised SelfGraph |
|---|---:|---:|---:|
| temporal mcq | 33.33% | 16.67% | 16.67% |
| event sorting | 16.67% | 0.00% | 0.00% |
| perturbation detection | 58.33% | 66.67% | 75.00% |

Revised SelfGraph and the matched temporal vector arm returned identical ordered clause IDs on 155/160 retrieval cases and 34/36 answer-scored cases. In the answer cohort they received the same score on 35 questions. Revised SelfGraph answered 5 correctly with an annotated clause and 6 correctly without one. It answered 2 incorrectly after retrieving an annotated clause.

Revised SelfGraph recorded date windows on 110 retrieval cases and included a graph relationship in the trace on 35 cases. Date windows express evidence relevance. Annotated clause recall does not establish whether an excerpt supported the answer or whether the regulation applied legally.

The follow-up scored three deterministic components. The full TIDE judge-council protocol and free-form answer scoring remain unrun. The local runs incurred zero provider charges.

In fresh event-sorting case `event_sorting:164`, both vanilla vector and revised SelfGraph recovered half of the annotated clauses. Vanilla produced the exact order and the revised graph did not. Across the complete answer sample the revised graph got nine perturbation verdicts right, versus seven for vanilla, while event sorting and multiple choice accounted for the overall drop.

After execution, 15 retrieval case files had unreadable local storage records. Their original prediction and trace exports were intact. The case files were restored from those exports without rerunning cases or changing results. Both benchmark commands then resumed with zero pending pairs.

[Answer run report](../results/runs/temporal-heldout-answers/benchmark_report.md) · [Retrieval run report](../results/runs/temporal-heldout-retrieval/benchmark_report.md) · [Frozen cohort IDs](../results/temporal-frozen-cohorts.json)
