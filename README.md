# CustomsGhost

**The right regulation. At the right time. With proof.**

**Hackathon submission:** [live HydraDB walkthrough, evidence, benchmark results, and reproduction](docs/submission.md).

CustomsGhost investigates historical Bangladesh customs regulations using original clauses, statutory references and evidence about dates. A regulation can be authentic and relevant while having no legal effect on a shipment's date. CustomsGhost makes that distinction visible when the source supports it and exposes unresolved applicability.

The [Prove It hackathon](https://luma.com/hlswhrnt) asks entrants to build on SelfGraph, choose an industry and beat vector RAG on a public benchmark. We test whether SelfGraph ontology grounding, amendment traversal and temporal evidence selection improve performance against matched vector retrievers on [TIDE](https://github.com/icsetepa44/TIDE).

## Architecture

```mermaid
flowchart LR
  T[TIDE source passages] --> V[Vanilla and temporal vector RAG]
  T --> G[SelfGraph SQLiteStore and regulatory traversal]
  V --> B[Shared evidence budget and answer generator]
  G --> B
  B --> A[Investigation workspace]
  B --> E[TIDE scoring and artifact export]
  E --> R[Benchmark Arena]
```

SelfGraph owns graph persistence, source evidence, ontology-aware matching and bounded traversal. The legal date policy distinguishes effective dates, OCR dates, issuance and archival dates. The synthetic SDK smoke verifies native relation supersession and historical retrieval. [SelfGraph integration](docs/selfgraph-integration.md) · [Architecture](docs/architecture.md)

## Run locally

For the live HydraDB-backed investigation demo, see the [submission walkthrough](docs/submission.md).

Install Python 3.11 or newer and `uv`. The first setup downloads the pinned toolkit and roughly 130 MB of source snapshots and local embedding weights. The optional local generator adds roughly 1.12 GB.

```sh
make setup
make download
make prepare
make audit
make smoke
make index-vector
make index-graph
make test
make dev
```

Open `http://localhost:3000`. Retrieval works without an answer provider. To generate answers, copy `.env.example` to `.env` and configure an OpenAI-compatible endpoint. The measured local setup can be reproduced using a CPU build of [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171) and the pinned generator from `make models`:

```sh
llama-server -m data/models/qwen.gguf --alias qwen2.5-1.5b-instruct-q4_k_m \
  --host 127.0.0.1 --port 3111 -c 4096 -np 1 -t 3 -tb 3 --no-webui
```

The corpus is the pinned TIDE RAG snapshot with 4,940 passages and 642 source paths. The upstream merged corpus has 644 instruments, including two SROs without processed passages. The separate QA files include 3,050 items grouped into 265 threads. Hugging Face access is optional for this GitHub-based reproduction. [Dataset audit](docs/dataset-audit.md)

The graph and vector builds keep checkpoints in `data/`. To rebuild into a fresh directory, move the generated graph database, graph manifest and graph checkpoint together, or move `data/vectors/` for a fresh embedding run. The graph storage uses SQLite WAL. Stop any process using the graph before moving those files.

## Benchmark reproduction

For a zero-provider-fee evaluation on Apple Silicon, use the [local Ollama guide](docs/local-tide-run.md).
With the full SQLite benchmark indexes and cloud-disabled Ollama in place, `make eval` reproduces the fresh deterministic comparison and its latency/cost table in a separate run.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
PY=.venv/bin/python

$PY -m customsghost benchmark --run dev-retrieval --split dev \
  --retrieval-only --per-task 3 --budget 1024

export TIDE_COMPACT_JSON=1
export LLM_ARTIFACT_SHA256="$(sha256sum data/models/qwen.gguf | cut -d ' ' -f 1)"
$PY -m customsghost benchmark --run dev-compact --split dev \
  --tasks temporal_mcq event_sorting perturbation_detection \
  --per-task 1 --budget 640 --output-tokens 48

$PY -m customsghost benchmark --run heldout-deterministic --split heldout \
  --tasks temporal_mcq event_sorting perturbation_detection \
  --per-task 4 --budget 640 --output-tokens 48

$PY -m customsghost benchmark --run heldout-retrieval --split heldout \
  --retrieval-only --per-task 8 --budget 640
```

Omit `--per-task` for a whole-partition run. Choose the configurations with `--systems` or add `--council` and configure three distinct judge models to grade the free-form tasks. The reference council uses Gemini 3.5 Flash, Claude Opus 4.6 and GPT-5.1. Resume with the exact same invocation and run name. Each answer and independently stored retrieval trace survive interruption, and exports go to `results/runs/<name>/`. Use `make report RUN=<name>` to rebuild exported metrics.

Every matched systems comparison uses the same questions, answer model, prompts, output limits, retry policy and evidence ceiling. The local experiments use multilingual E5 rather than TIDE's Gemini embeddings and apply a shared token ceiling. Deterministic metrics preserve upstream choice parsing, exact event order and perturbation verdicts. The council, legal date gate and optional assisted parsing are available through the upstream modules. [Methodology](docs/benchmark-methodology.md)

## Measured results

The event-evidence experiment tested direct and source-anchored ordering with identical evidence on 24 fresh event threads. [Audit and matched results](docs/event-evidence-follow-up.md)

The temporal follow-up used 36 fresh answer-scored cases and 160 fresh retrieval cases. See the [follow-up analysis](docs/temporal-follow-up.md) for the frozen setting, the matched temporal vector comparison and the paired results.

The frozen held-out answer run scored 12 questions, four per deterministic task, across all four systems. The independent held-out retrieval run used 64 questions across all eight tasks.

| Configuration | Macro and micro answer accuracy | Temporal MCQ | Exact event order | Perturbation verdict | Macro evidence recall |
|---|---:|---:|---:|---:|---:|
| Vanilla vector RAG | 41.67% | 75.00% | 0.00% | 50.00% | 3.60% |
| Temporal vector RAG | 41.67% | 75.00% | 0.00% | 50.00% | 2.06% |
| SelfGraph ablation | 41.67% | 75.00% | 0.00% | 50.00% | 1.73% |
| Full SelfGraph | 41.67% | 75.00% | 0.00% | 50.00% | 4.08% |

Full SelfGraph versus vanilla vector RAG was +0.00 percentage points on macro answer accuracy (95% paired thread bootstrap interval [+0.00, +0.00] points). These results leave the hackathon performance target unestablished. Free-form answer accuracy requires the judge council.

[Answer report](results/runs/heldout-deterministic/benchmark_report.md) · [Retrieval report](results/runs/heldout-retrieval/benchmark_report.md) · [Experiment analysis](docs/experiment-analysis.md)

## Demo

- In **Investigation**, compare retrieval for S.R.O. 128-AIN/2017 and inspect its Bengali original passage, identifier and archive date.
- In **Time Machine**, enter a historical date to retrieve a new snapshot. Applicability remains unresolved where the text omits an effective date.
- In **Evidence**, inspect the retrieved relationship, its scope and its source quote.
- In **Benchmark Arena**, choose an experiment, filter cases by outcome and inspect the evidence each system supplied.

![Live investigation workspace with real TIDE evidence](docs/screenshots/investigation.png)

[Benchmark Arena screenshot](docs/screenshots/benchmark.png) · [Date-boundary demo traces](results/demo/)

[Demo script](docs/submission.md) · [Limitations](docs/limitations.md) · [Implementation checklist](docs/checklist.md)

## Upstream credits

TIDE benchmark and evaluation code are published by the TIDE authors under MIT. SelfGraph is Apache-2.0. The pinned multilingual E5 ONNX weights and Qwen2.5 GGUF weights retain their original model licenses and are fetched separately. CustomsGhost is a research prototype for investigating evidence; legal determinations require reviewing the authoritative instruments.
