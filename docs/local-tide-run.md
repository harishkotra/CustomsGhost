# Run TIDE on an Apple Silicon Mac

A 64 GB Mac mini can run the suggested quantized 12–14B models locally. Install Ollama with Apple Silicon acceleration and leave enough free disk space for the model downloads. The run uses no provider credentials or paid API calls. It reuses the public TIDE questions and scoring code with a local generator and, when requested, three local judges. Describe it as a matched TIDE evaluation with a local judge council. The published TIDE council uses Gemini, Claude and GPT.

## Set up the Mac

Install or update Ollama and install `uv`. Quit any running Ollama app or background service, then leave this terminal open while the server runs. Use a current Ollama release that exposes `/api/status`.

```sh
brew install ollama uv
OLLAMA_NO_CLOUD=1 OLLAMA_NUM_PARALLEL=1 OLLAMA_CONTEXT_LENGTH=8192 ollama serve
```

In a second terminal, from the extracted `CustomsGhost` folder, download the public assets and build the same graph and vector indexes for all arms.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
export EMBEDDING_BASE_URL='' TIDE_COMPACT_JSON=0 TIDE_COMPACT_EVIDENCE=0 LLM_JSON_SCHEMA=1
make setup download prepare index-vector index-graph
export LLM_MODEL=qwen2.5:14b
ollama pull "$LLM_MODEL"
```

The local flag checks that Ollama reports cloud access disabled, checks the requested model tags against its installed models, and pins model digests in the run manifest. All inference requests go directly to `127.0.0.1` without credentials or proxies. The embedding model runs in-process. Public model and benchmark downloads need internet access.

## Start with deterministic scoring

Smoke-test all three arms on one development case per task. Check that the report shows nine processed pairs and inspect format and request failures before continuing. Keep the same setup when moving to the held-out split.

```sh
.venv/bin/python -m customsghost benchmark --local-ollama \
  --run tide-mac-dev-smoke --split dev --per-task 1 \
  --tasks temporal_mcq event_sorting perturbation_detection \
  --systems vector temporal_vector_v2 temporal_graph_v2 --output-tokens 512

.venv/bin/python -m customsghost benchmark --local-ollama \
  --run tide-mac-fresh-deterministic --split heldout \
  --exclude-cases configs/local-fresh-excluded-cases.json \
  --tasks temporal_mcq event_sorting perturbation_detection \
  --systems vector temporal_vector_v2 temporal_graph_v2 --output-tokens 512
```

The fresh cohort removes whole threads already touched by the five previous held-out experiments. Of the 483 remaining questions, 170 can be graded directly: 52 temporal multiple-choice, 31 exact event orders and 87 perturbation verdicts. The comparison makes 510 answer requests. Use the per-task and paired CSVs to assess gains against both baselines, paying particular attention to exact event-order accuracy and failures.

## Score free-form answers with a local council

If running the full eight-task comparison, install three independent judge models. Run a timed council smoke over all eight tasks on development data before starting a long run. Check coverage, unresolved judge pairs and the per-case traces. Model switching and longer judge outputs can dominate runtime.

```sh
export EVAL_JUDGE_1_MODEL=gemma3:12b EVAL_JUDGE_2_MODEL=phi4:14b EVAL_JUDGE_3_MODEL=mistral-nemo:12b
for model in "$EVAL_JUDGE_1_MODEL" "$EVAL_JUDGE_2_MODEL" "$EVAL_JUDGE_3_MODEL"; do
  ollama pull "$model"
done

time .venv/bin/python -m customsghost benchmark --local-ollama --council \
  --run tide-mac-council-smoke --split dev --per-task 1 \
  --systems vector temporal_vector_v2 temporal_graph_v2 --output-tokens 512

.venv/bin/python -m customsghost benchmark --local-ollama --council \
  --run tide-mac-fresh-council --split heldout \
  --exclude-cases configs/local-fresh-excluded-cases.json \
  --systems vector temporal_vector_v2 temporal_graph_v2 --output-tokens 512
```

For descriptive coverage of all 3,050 public questions, use a new run name, `--split release`, and omit `--exclude-cases`. The release includes the development questions and generates 9,150 initial answers plus separate explanation and council requests. Use the fresh held-out run for claims about generalization. Repeat an identical command to resume. Add `--retry-failures` to revisit failed pairs while reusing saved generations. Each run exports its manifest, benchmark report, per-task results and paired comparisons to `results/runs/<run>/`.

For a submission claim, verify the organizers accept a matched public-benchmark comparison with a local council and check whether the fresh paired results establish a SelfGraph gain. Organizer acceptance and a measured answer-accuracy gain are both still open. [Ollama cloud settings](https://docs.ollama.com/faq#how-do-i-disable-ollama-s-cloud-features) · [Pinned TIDE scoring pipeline](https://github.com/icsetepa44/TIDE/tree/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/RAG%20evaluation%20pipeline)
