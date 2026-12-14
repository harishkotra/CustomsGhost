# Full TIDE release evaluation

## Scope and comparison

Evaluate all 3,050 public questions across the eight TIDE tasks. Compare vanilla vector RAG, the matched temporal vector control and revised SelfGraph. All three arms use the same pinned source corpus, GPT-5.2 generator, upstream answer templates, top ten evidence candidates, 2,048 shared evidence tokens and a 512-output-token limit. The question, options and event descriptions are the only benchmark inputs to retrieval and generation. Keep TIDE answers and reference provenance in the grading stage. The revised graph uses the same multilingual vector index as the matched temporal control.

The published RAG judge council uses native Gemini 3.5 Flash and OpenRouter seats for Claude Opus 4.6 and GPT-5.1. The runner uses the pinned upstream atomic prompts, two-of-three quorum, date gates, exact event-order scoring and the conditional perturbation explanation rubric. Strict macro accuracy counts full-credit answers on each task and averages the eight task scores. The raw partial rubric and separate perturbation explanation grades are retained. The event policies from the evidence-use experiment remain separate, since applying them to one arm would confound the matched retrieval experiment.

The release-wide result includes 603 development items. The runner reports the original 2,447-item held-out partition separately and retains per-case traces. Treat the release-wide score as a matched evaluation on the public benchmark. The published upstream RAG run uses its own vector index and unbounded context assembly, so a matched result under this configuration cannot be substituted for an official leaderboard entry. [Pinned TIDE RAG protocol](https://github.com/icsetepa44/TIDE/blob/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/RAG%20evaluation%20pipeline/RAG.py)

## Credentials, budget and scale

Bind a paid `GEMINI_API_KEY` privately to the Cloud environment for native Gemini access at `generativelanguage.googleapis.com`. Bind a paid `OPENROUTER_API_KEY` privately for `openrouter.ai`, with access to Claude Opus 4.6, GPT-5.1 and GPT-5.2. Gemini requires about 6,744 judge requests before repair and retry calls under the conservative plan. Set suitable per-project quotas for the intended evaluation window.

The full comparison requires 9,150 initial answers, up to 1,494 perturbation explanation generations, and up to 6,744 council decisions before repairs and optional event-order parsing. The council has three seats per decision. Using published token rates and assumptions of 275 mean answer output tokens and 800 mean judge output tokens, the no-retry estimate is **$398.13**. The planning split is **$63.70 Gemini** and **$334.43 OpenRouter**, excluding billing fees. A **$600** overall ceiling offers headroom, for example about $100 funded on the Gemini side and $500 on OpenRouter. Actual charges depend on model usage including reasoning tokens, retry rates and provider pricing. Set provider-side spend controls as well as the harness's estimated-spend limit. [Google Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing) · [OpenRouter model pricing](https://openrouter.ai/models)

The runner makes serial provider requests and persists outputs. A full run will require a sustained worker and can span multiple days depending on provider latency and quotas. Before the full run, verify model access and one adjudication per task with a small development smoke run inside the approved budget. Readiness and cost estimation are local operations with zero paid requests.

## Run and resume

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
export TIDE_COMPACT_EVIDENCE=0 TIDE_COMPACT_JSON=0
.venv/bin/python scripts/plan_official_tide.py

# After binding both keys privately and approving this amount.
export MAX_RUN_BUDGET_USD=600
.venv/bin/python -m customsghost benchmark --run tide-official-release \
  --split release --official-council --budget 2048 --top-k 10 --output-tokens 512 \
  --systems vector temporal_vector_v2 temporal_graph_v2
```

Use the same invocation to resume. Add `--retry-failures` to retry unresolved failures and reuse already persisted successful generations. The local spend ledger persists estimated reservations across retries and resumes. It checks each paid request against the configured dollar limit and settles the reservation using provider token counts when available. It estimates charges rather than replacing provider billing controls. The official path fails before starting retrieval if credentials or a positive budget are missing.

For a submission assessment, compare strict macro accuracy on the common set, inspect unresolved council errors, and report the paired differences against both vector baselines. Treat missing grading coverage or ambiguous gains as inconclusive. The prior local runs establish an evidence-retrieval gain against vanilla vector RAG and a task-specific event-ordering gain from the evidence-use prompt. They leave the overall SelfGraph answer-accuracy requirement unverified.
