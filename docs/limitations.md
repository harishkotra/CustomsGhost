# Limitations

- The official RAG snapshot covers 642 of the 644 instruments, with no processed passages for two SROs. It is a static Bangladesh customs corpus. Some OCR text contains scan defects, ambiguous document dates or irregular tables.
- Explicit commencement is recognized with a narrow Gregorian parser. Many provision dates remain unresolved. The Bangla calendar is preserved in the original text. It is not converted. Publication, OCR identifier dates and archive dates have separate fields.
- Deterministic relationship extraction misses some Bengali legal phrasing. Detected replacements and repeals can be clause-scoped or unresolved. The historical view reports this scope and shows the source quote. The prototype does not independently establish a complete amendment chain or consolidated legal text.
- Lexical graph seeding struggles when English questions have no strong overlap with Bengali passages. The shared 640-token budget in the local answer runs also limits multi-document and table coverage.
- The local generator is a 1.5B quantized model. Its chosen answers are sensitive to context and output formatting. Evidence retrieval cannot establish correctness without a scored answer.
- The local benchmark grades three deterministic components on a frozen sample. The five free-form tasks are retrieval diagnostics unless the judge council runs. No official leaderboard equivalence, legal assurance or cross-jurisdictional generalization follows from these experiments.
