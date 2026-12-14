# Implementation checklist

- [x] Pin SelfGraph, HydraDB and TIDE. Inspect public hackathon information, corpus, QA schema, scorer and 24 task examples.
- [x] Exercise actual SDK writes, attributed source passages, alias resolution, answerability and historical version retrieval.
- [x] Normalize 4,940 passages, freeze thread-grouped splits, and test ingestion isolation.
- [x] Build full-source vector and SelfGraph indexes, and implement temporal comparators and ablation.
- [x] Run development retrieval over all tasks. Diagnose lexical coverage and truncated local answers. Verify compact response format.
- [x] Run the frozen held-out answer and retrieval samples.
- [x] Connect Investigation, Time Machine, Evidence and Benchmark Arena to real APIs and stored artifacts.
- [x] Finalize measured results, screenshots and demo evidence. Verify completed-run resumption, all four browser views and the archive.
- [x] Verify cloud-disabled Ollama, locked dependencies, local E5 and full-corpus indexes on the Mac. Confirm the fresh selection contains 483 questions across 52 threads, with zero overlap with development or excluded threads; 170 questions are deterministically scorable.
- [x] Complete the Mac matched deterministic evaluation and audit frozen event-order traces. [Results](../results/runs/tide-mac-fresh-deterministic/analysis.md)
- [x] Verify HydraDB-backed SelfGraph ingestion, cited repeal traversal, and the commencement-date boundary through the live workspace API. The demonstration covers two instruments.
- [x] Provide `make eval` for the frozen deterministic comparison and a per-question latency and API-cost report.
- [ ] Validate the three-seat local council on development data and complete the fresh eight-task matched evaluation.
- [ ] Full held-out answer evaluation with the official council. The completed runs use deterministic answer scoring and retrieval-only diagnostics.
