# Results

Each run writes a manifest, JSONL predictions, retrieval traces, failures, a per-task CSV, a paired comparison CSV and a Markdown report under `runs/<run>/`. Those outputs are generated locally and included in the experiment archive. All QA gold answers remain in upstream evaluation inputs.

The original TIDE README reports 57.06% macro accuracy for GPT-5.2 RAG, 58.05% for Claude Sonnet 4.5 RAG and 68.49% for GPT-5.2 with gold evidence. The local comparisons use different models, a frozen subset and more limited judge coverage. [Published results](https://github.com/icsetepa44/TIDE/blob/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/README.md)

## Experiment runs

- [heldout-deterministic](runs/heldout-deterministic/benchmark_report.md) · Held-out local answers, 12 questions and 48 system–case pairs
- [heldout-retrieval](runs/heldout-retrieval/benchmark_report.md) · Held-out evidence retrieval, 64 questions and 256 system–case pairs
- [dev-compact](runs/dev-compact/benchmark_report.md) · Development compact answer format check, 3 questions and 12 system–case pairs
- [dev-retrieval](runs/dev-retrieval/benchmark_report.md) · Development evidence retrieval, 24 questions and 96 system–case pairs
- [dev-deterministic](runs/dev-deterministic/benchmark_report.md) · Interrupted answer-format diagnostic, retained for inspection

## Temporal follow-up

- [Analysis and reproduction commands](../docs/temporal-follow-up.md)
- [36-case answer report](runs/temporal-heldout-answers/benchmark_report.md)
- [160-case retrieval report](runs/temporal-heldout-retrieval/benchmark_report.md)
- [Machine-readable validation summary](temporal-follow-up-summary.json)

## Event evidence follow-up

- [Audit, policy selection and held-out results](../docs/event-evidence-follow-up.md)
- [24-case matched answer report](runs/event-evidence-heldout/benchmark_report.md)
- [Machine-readable held-out summary](event-evidence-heldout-summary.json)

## Official-council full release

The paid 3,050-question run is pending credentials and budget approval. See the
[runbook and cost estimate](../docs/official-tide-run.md) and the
[matched configuration](../configs/tide-full-release.json).
