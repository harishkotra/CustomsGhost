# CustomsGhost

**The right regulation. At the right time. With proof.**

CustomsGhost investigates historical Bangladesh customs regulations using original clauses, statutory references and evidence about dates. A regulation can be authentic and relevant while having no legal effect on a shipment's date. CustomsGhost makes that distinction visible when the source supports it and exposes unresolved applicability.

<img width="1211" height="1127" alt="Screenshot at Dec 15 16-56-20" src="https://github.com/user-attachments/assets/76ce6879-ee47-463a-a2e5-9039eed15ce9" />
<img width="3264" height="3216" alt="screencapture-srv2223980-hstgr-cloud-2026-12-15-16_53_41" src="https://github.com/user-attachments/assets/b2b552e6-d310-4570-b4b9-39511a03d382" />
<img width="3264" height="2976" alt="screencapture-srv2223980-hstgr-cloud-2026-12-15-16_53_53" src="https://github.com/user-attachments/assets/92687788-f481-4d73-96e2-7e00f8340611" />
<img width="3264" height="2706" alt="screencapture-srv2223980-hstgr-cloud-2026-12-15-16_53_19" src="https://github.com/user-attachments/assets/30096e40-cd23-44f6-b1aa-034ae8690888" />
<img width="3264" height="2706" alt="screencapture-srv2223980-hstgr-cloud-2026-12-15-16_53_13" src="https://github.com/user-attachments/assets/c771562e-7f93-4399-a134-c1c92eccc888" />
<img width="1609" height="1201" alt="Screenshot at Dec 15 16-57-10" src="https://github.com/user-attachments/assets/3fde1100-d7bf-4d15-8f7f-9f3a2876769b" />

## Architecture

```mermaid
flowchart LR
  T[TIDE source passages] --> V[Vanilla and temporal vector RAG]
  T --> G[SelfGraph regulatory graph]
  G --> H[(HydraDB live workspace)]
  G --> S[(SQLite benchmark snapshot)]
  H --> B[Shared evidence budget and answer generator]
  S --> B
  V --> B[Shared evidence budget and answer generator]
  B --> A[Investigation workspace]
  B --> E[TIDE scoring and artifact export]
  E --> R[Benchmark Arena]
```

SelfGraph owns graph persistence, source evidence, ontology-aware matching and bounded traversal. The legal date policy distinguishes effective dates, OCR dates, issuance and archival dates. The synthetic SDK smoke verifies native relation supersession and historical retrieval. [SelfGraph integration](docs/selfgraph-integration.md) · [Architecture](docs/architecture.md)

## Run locally

### HydraDB workspace

Install Docker, Python 3.11–3.13, and `uv`, then run:

```sh
git clone https://github.com/harishkotra/CustomsGhost.git
cd CustomsGhost
export EMBEDDING_BASE_URL=''
make setup download prepare index-vector
make hydradb-up
curl -fsS http://127.0.0.1:9090/readyz
make index-hydradb-full
CUSTOMSGHOST_HYDRADB_SCOPE=full make dev-hydradb
```

Open [localhost:3000](http://127.0.0.1:3000). After Docker reports ready, the full index imports 4,940 public TIDE passages. For a quick preview, replace the last two commands with `make index-hydradb-demo` and `make dev-hydradb`. The workspace retrieves evidence without an LLM.

Query the live workspace from a second terminal:

```sh
curl -fsS http://127.0.0.1:3000/api/investigate \
  -H 'Content-Type: application/json' \
  -d '{"question":"When does SRO 182-AIN/2010 take effect under the baggage rules?",
       "date":"2010-07-01","systems":["temporal_graph_v2"],"generate":false}'
```

[Full HydraDB manifest](results/demo/hydradb-full-manifest.json) · [Verified API traces](results/demo/hydradb-full-traces.json)

### Technology and code map

| Area | Stack | Entry point |
|---|---|---|
| Graph ingestion and traversal | SelfGraph, HydraDB 0.5.0, Bolt | [`graph.py`](src/customsghost/graph.py), [`backends/hydradb.py`](src/customsghost/backends/hydradb.py) |
| Vector retrieval | multilingual E5, ONNX Runtime, NumPy cosine ranking | [`vector.py`](src/customsghost/vector.py) |
| Temporal evidence and ranking | Python, typed date windows, shared token budget | [`temporal.py`](src/customsghost/temporal.py), [`retrieval.py`](src/customsghost/retrieval.py) |
| API and workspace | FastAPI, Uvicorn, vanilla JavaScript and CSS | [`api.py`](src/customsghost/api.py), [`web/`](src/customsghost/web/) |
| Evaluation | TIDE scoring, Ollama, Qwen2.5, pytest | [`benchmark.py`](src/customsghost/benchmark.py), [`tests/`](tests/) |

### Local benchmark setup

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

The 170-question matched TIDE run used local Qwen2.5:14b, a 2,048-token evidence budget, and the same pinned text across the three arms. All 510 pairs returned answers at $0 in model API spend. The live HydraDB walkthrough and the SQLite-backed experiment have separate manifests.

| System | Answer macro accuracy | Exact event orders | Annotated evidence recall |
|---|---:|---:|---:|
| Vanilla vector | 42.17% | 4/31 | 7.44% |
| Temporal vector | 42.32% | 2/31 | 11.44% |
| Revised SelfGraph | 42.32% | 2/31 | 11.44% |

[Paired intervals and trace analysis](results/runs/tide-mac-fresh-deterministic/analysis.md) · [Per-question latency and API cost](results/runs/tide-mac-fresh-deterministic/latency.md)

### Earlier experiments

The event-evidence experiment tested direct and source-anchored ordering with identical evidence on 24 fresh event threads. [Audit and matched results](docs/event-evidence-follow-up.md)

The temporal follow-up used 36 fresh answer-scored cases and 160 fresh retrieval cases. See the [follow-up analysis](docs/temporal-follow-up.md) for the frozen setting, the matched temporal vector comparison and the paired results.

The frozen held-out answer run scored 12 questions, four per deterministic task, across all four systems. The independent held-out retrieval run used 64 questions across all eight tasks.

| Configuration | Macro and micro answer accuracy | Temporal MCQ | Exact event order | Perturbation verdict | Macro evidence recall |
|---|---:|---:|---:|---:|---:|
| Vanilla vector RAG | 41.67% | 75.00% | 0.00% | 50.00% | 3.60% |
| Temporal vector RAG | 41.67% | 75.00% | 0.00% | 50.00% | 2.06% |
| SelfGraph ablation | 41.67% | 75.00% | 0.00% | 50.00% | 1.73% |
| Full SelfGraph | 41.67% | 75.00% | 0.00% | 50.00% | 4.08% |

Full SelfGraph versus vanilla vector RAG was +0.00 percentage points on macro answer accuracy (95% paired thread bootstrap interval [+0.00, +0.00] points).

[Answer report](results/runs/heldout-deterministic/benchmark_report.md) · [Retrieval report](results/runs/heldout-retrieval/benchmark_report.md) · [Experiment analysis](docs/experiment-analysis.md)

## Try the workspace

- In **Investigation**, compare retrieval for S.R.O. 128-AIN/2017 and inspect its Bengali original passage, identifier and archive date.
- In **Time Machine**, enter a historical date to retrieve a new snapshot. Applicability remains unresolved where the text omits an effective date.
- In **Evidence**, inspect the retrieved relationship, its scope and its source quote.
- In **Benchmark Arena**, choose an experiment, filter cases by outcome and inspect the evidence each system supplied.

![Live investigation workspace with real TIDE evidence](docs/screenshots/investigation.png)

[Benchmark Arena screenshot](docs/screenshots/benchmark.png) · [Date-boundary demo traces](results/demo/)

[Live graph evidence](results/demo/hydradb-full-traces.json) · [Matched evaluation](results/runs/tide-mac-fresh-deterministic/benchmark_report.md) · [Latency and cost](results/runs/tide-mac-fresh-deterministic/latency.md)

## Contribute

Fork the repository, create a branch, and run the Python tests before opening a pull request:

```sh
gh repo fork harishkotra/CustomsGhost --clone
cd CustomsGhost
git switch -c feature/evidence-export
make setup test
```

Good starting points:

- Export a dated evidence packet with excerpts, source links, and the graph path.
- Add bilingual search aliases backed by actual regulation text.
- Visualize partial amendments by affected clause and date.
- Add a reviewer workflow for ambiguous effective dates, with human judgments distinguishable from extracted facts.

For retrieval changes, test on development data first. Preserve corpus/QA separation and include a source-backed example plus the command to reproduce it.

## Upstream credits

TIDE benchmark and evaluation code are published by the TIDE authors under MIT. SelfGraph is Apache-2.0. The pinned multilingual E5 ONNX weights and Qwen2.5 GGUF weights retain their original model licenses and are fetched separately. CustomsGhost is a research prototype for investigating evidence; legal determinations require reviewing the authoritative instruments.

Built by [Harish Kotra](https://harishkotra.me) · [Check out my other builds](https://dailybuild.xyz)
