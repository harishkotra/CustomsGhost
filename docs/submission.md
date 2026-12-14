# CustomsGhost · Prove It submission

**Which rule applied when this shipment arrived?** CustomsGhost helps Bangladesh customs brokers and import compliance teams trace a document to the regulation it changes, check commencement against a shipment date, and show the original Bengali clause behind the finding. An archive date alone does not establish legal applicability.

The live application uses **HydraDB 0.5.0 with SelfGraph** for graph persistence and traversal. We indexed all 4,940 passages from public TIDE and verified the walkthrough against the full graph. It retains a repeal reference to an instrument absent from the corpus. The go-to-market hypothesis is that a brokerage operations lead or an importer’s compliance lead would pay to reduce the time senior staff spend verifying dated rules and assembling evidence for reviews. A pilot would compare time to a source-backed decision and reviewer acceptance against the team's current workflow. Willingness to pay has not been validated.

## Run the demo

With Docker running and the repository's dependencies and public data available:

```sh
make setup download prepare index-vector
make hydradb-up
curl -fsS http://127.0.0.1:9090/readyz
make index-hydradb-full
CUSTOMSGHOST_HYDRADB_SCOPE=full make dev-hydradb
```

Open [localhost:3000](http://127.0.0.1:3000). The demo runs without model calls. To verify the live API from a second terminal, run:

```sh
PYTHONPATH=src .venv/bin/python scripts/verify_hydradb_demo.py
```

For a quick walkthrough with only the two demonstration instruments, use `make index-hydradb-demo` and `make dev-hydradb`. [Full index manifest](../results/demo/hydradb-full-manifest.json) · [Verified full-graph traces](../results/demo/hydradb-full-traces.json)

## Walkthrough

1. In **Investigation Room**, run the prefilled S.R.O. 128-AIN/2017 question at July 1, 2017. Expand the original Bengali passage in the graph result.
2. In **Evidence Inspector**, expand the `REPEALS` edge to S.R.O. 135-AIN/2012. The graph connects the identified instrument through its clause to the repealed instrument’s identifier. The quote shows the repeal and the duty concession above 1%; the target instrument itself is absent from the corpus and the repeal date is unresolved.
3. In **Time Machine**, retrieve the prefilled S.R.O. 182-AIN/2010 question on June 30, 2010. The commencement clause is excluded. Change the date to July 1; the same clause appears with its explicit effective date and original source. Other passages can still have unresolved legal validity.
4. In **Benchmark Arena**, choose `tide-mac-fresh-deterministic`. Show the matched arms, the outcome, and a failure such as `event_sorting:166`, where the correct graph clause was retrieved but the filing requirement was clipped.

## Benchmark result and reproduction

Run `make setup download prepare index-vector index-graph` with `EMBEDDING_BASE_URL=''`, use [cloud-disabled local Ollama](local-tide-run.md) with `qwen2.5:14b`, then run `make eval`. The target writes a separate `tide-mac-reproduction` run by default and resumes it on subsequent invocations. It emits the benchmark report and per-question latency and cost table under `results/runs/`.

The full-corpus benchmark predates the HydraDB demo and uses SelfGraph’s SQLite backend. On 170 fresh questions from our thread-disjoint public TIDE partition, SelfGraph retrieved **11.44%** of annotated evidence versus vanilla vector’s **7.44%** (+4.01 percentage points; 95% paired interval +1.28 to +7.17). The temporal vector control tied SelfGraph. Answer macro accuracy was **42.32% versus 42.17%** (+0.16 points; 95% interval −5.56 to +6.10). The model API cost was **$0 per question**. This evidence does not establish an answer-accuracy gain or an official split result. The selected HydraDB walkthrough is a product demonstration, not a scored benchmark. [Live API trace](../results/demo/hydradb-live-traces.json) · [Analysis](../results/runs/tide-mac-fresh-deterministic/analysis.md) · [Latency](../results/runs/tide-mac-fresh-deterministic/latency.md) · [Official event](https://luma.com/hlswhrnt)
