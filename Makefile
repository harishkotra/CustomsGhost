PY := PYTHONPATH=src OPENBLAS_NUM_THREADS=1 .venv/bin/python
CLI := $(PY) -m customsghost
TASKS ?= temporal_mcq event_sorting perturbation_detection
RUN ?= final
ARGS ?=
PORT ?= 3000

EVAL_RUN ?= tide-mac-reproduction

.PHONY: setup download models prepare audit smoke index-vector index-graph hydradb-up index-hydradb-demo index-hydradb-full benchmark-dev benchmark-final eval report test dev dev-hydradb
setup:
	uv sync --locked
download:
	$(CLI) download
models:
	$(CLI) download --model
prepare:
	$(CLI) prepare
audit:
	$(CLI) audit
smoke:
	$(PY) scripts/smoke.py
index-vector:
	$(CLI) index-vector
index-graph:
	$(CLI) index-graph $(ARGS)
hydradb-up:
	sh scripts/start_hydradb.sh
index-hydradb-demo:
	CUSTOMSGHOST_HYDRADB_URI=$${CUSTOMSGHOST_HYDRADB_URI:-bolt://127.0.0.1:7687} $(PY) -m customsghost.backends.hydradb
index-hydradb-full:
	CUSTOMSGHOST_HYDRADB_URI=$${CUSTOMSGHOST_HYDRADB_URI:-bolt://127.0.0.1:7687} $(PY) -m customsghost.backends.hydradb --scope full
benchmark-dev:
	$(CLI) benchmark --run dev --split dev --tasks $(TASKS) $(ARGS)
benchmark-final:
	$(CLI) benchmark --run $(RUN) --split heldout --tasks $(TASKS) $(ARGS)
eval:
	EMBEDDING_BASE_URL='' TIDE_COMPACT_JSON=0 TIDE_COMPACT_EVIDENCE=0 LLM_JSON_SCHEMA=1 LLM_MODEL=qwen2.5:14b \
	  $(CLI) benchmark --local-ollama --run $(EVAL_RUN) --split heldout \
	  --exclude-cases configs/local-fresh-excluded-cases.json \
	  --tasks temporal_mcq event_sorting perturbation_detection \
	  --systems vector temporal_vector_v2 temporal_graph_v2 --budget 2048 --top-k 10 --output-tokens 512
	$(PY) scripts/report_eval_latency.py "$${CUSTOMSGHOST_RUNS:-results/runs}/$(EVAL_RUN)"
report:
	$(CLI) report $(RUN)
test:
	$(PY) -m pytest -q
dev:
	$(PY) -m uvicorn customsghost.api:app --host 0.0.0.0 --port $(PORT)
dev-hydradb:
	CUSTOMSGHOST_HYDRADB_URI=$${CUSTOMSGHOST_HYDRADB_URI:-bolt://127.0.0.1:7687} \
	  EMBEDDING_BASE_URL='' LLM_BASE_URL='' \
	  $(PY) -m uvicorn customsghost.api:app --host 127.0.0.1 --port $(PORT)
