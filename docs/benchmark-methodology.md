# Benchmark methodology

## Matched systems

| Configuration | Candidate retrieval | Temporal policy |
|---|---|---|
| Vanilla Vector RAG | Multilingual E5 embeddings and cosine similarity. Maximum chunk score per unique parent clause. | Rank by cosine. |
| Temporal Vector RAG | Same dense candidates, fused with a character-ngram sparse ranking. Boost matching statutory identifiers. | Use source date metadata and demote later archive dates. Apply explicit clause validity bounds for single-date applicability queries. |
| SelfGraph ablation | Native ontology-aware SDK lexical search, bounded BFS and statutory identifier anchors. | Keep graph candidate order, with exact instrument priority. |
| Full SelfGraph | Same SDK seeding and traversal. | Apply the date-aware selection, and allow exclusion supported by an explicit dated whole-instrument repeal edge. |

Temporal comparison questions can require both older and newer sources. The temporal systems preserve such evidence by skipping single-date exclusion where the query refers to changes across time and supplies no separate historical snapshot date. Dates resolved from question text are heuristic. User-entered dates supply the application snapshot date directly.

All systems index 4,940 permitted passages and share source IDs, top-k and token limits. The primary local runs use up to 10 parent passages with a 640-token evidence ceiling. Some passages fit as contiguous excerpts, with original character offsets recorded. Early retrieval diagnostics used 1,024 tokens. Token counts use the pinned Qwen tokenizer throughout. The answer prompt renders the same metadata fields for every arm. Gold clause provenance enters only after retrieval and generation. The scorer counts recall of parent clauses represented in the sent context, which can overestimate support when an excerpt misses the critical line.

## Answer generation and scoring

Answer prompts follow the pinned upstream templates. With `TIDE_COMPACT_JSON=1`, MCQ and perturbation ask for only the respective choice and verdict JSON fields. This matched adaptation followed observed small-model truncation of long JSON explanations. It does not change either scoring field or the questions. Event sorting keeps upstream event numbering and the exact-order target. The original templates remain available by clearing the flag.

The local answer engine is the pinned Qwen2.5-1.5B-Instruct Q4_K_M distribution served through llama.cpp, with temperature 0 for every arm. The API accepts OpenAI-compatible endpoints. Per-arm traces record retrieval and generation time, sent tokens, model requests and zero API-cost local runs. CPU service time is part of runtime cost, distinct from API spending. Retries use the same transient-error policy across arms.

MCQ and event sorting use the upstream deterministic functions. Perturbation reports the upstream binary verdict component. The local runs did not grade perturbation explanations or employ the assisted event parser. With three separate judge configurations, the runner calls TIDE's council and its deterministic rubric/date gate for supported free-form tasks, and scores perturbation explanations through the original localization gate. This option was wired against upstream and was not used for the measured local runs.

## Coverage and interpretation

The frozen split assigns 603 questions to development and 2,447 to held out. Subsamples take the first items in a seeded SHA-256 ranking inside each requested task, independent of reference answers or results. User-visible run manifests give the exact IDs and scope. Completed status refers to the run's planned sample. The four systems see every planned case. Failed answer calls count as zero in the expected scored aggregate and are also reported separately. Case-level judge or reference failures remain visible in the data.

Answer macro averages the available task scores. Micro averages the eligible cases. Paired comparisons resample entire benchmark threads with fixed seed 42 and report percentile intervals. Small samples and shared sources limit inference even when point estimates favor one method. Gold provenance supports evidence recall and evidence hit rate. It does not establish exact legally applicable versions, so a separate correct-version accuracy is unavailable.

The published leaderboard uses a different embedding model, much larger prompting budget, different generators and the full three-judge protocol. The local samples provide a matched internal comparison.
