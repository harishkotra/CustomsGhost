# Runtime data

`make download` fetches pinned upstream regulatory passages, public QA files, official scorers and the local embedding model. `make models` also obtains the optional local generation model. `make prepare` writes `corpus.jsonl`, `corpus_manifest.json` and the frozen thread split. Generated datasets, model weights and graph/vector databases stay outside Git.

The source pipeline reads only `upstream/simplified_corpus.json`. The independent evaluation pipeline reads `upstream/qa/`; only allowlisted benchmark inputs reach retrieval or generation. Gold clause IDs are used after retrieval for evidence scoring.
