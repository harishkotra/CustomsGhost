# Engineering decisions

- Use SelfGraph's embedded SQLiteStore to ship a reproducible local prototype. Pin the actual inspected Git revision. The SDK reserves `HAS_VERSION` internally, so the historical smoke uses `HAS_LEGAL_VERSION`.
- Match on the published RAG source snapshot. Preserve parsed clause IDs and leave two instruments with empty parsed contents outside retrieval. Independently extract links from the text. Avoid QA-construction graph inputs.
- Read dated source headings before constructing instrument aliases when a filename lacks the year. Archive dates, explicit effective dates and values taken from OCR identifiers remain separate. The audit found dated SRO headings that the filename alone would miss.
- Treat validity conservatively. Leave ambiguous changes, expiry and commencement unresolved. A partial amendment is not evidence that an entire older instrument expired. Only a supported, dated, whole-instrument repeal may exclude older evidence.
- Use E5 for a fully local semantic baseline and a dense plus character-ngram fusion for the stronger vector comparator. Match generation with one model, original upstream task templates, a shared Qwen-token budget and identical request retry policy.
- Use upstream scorers directly. With no council, run deterministic components and report free-form evidence retrieval separately. Date gating remains enabled when three judges are configured.
- Serve the investigation workspace with FastAPI and browser-native modules. The minimal static client reads the benchmark artifacts and uses the same application retrieval interface.
