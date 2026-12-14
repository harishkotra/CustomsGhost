# Working on CustomsGhost

- Prioritize source provenance, reproducible experiments, and actual SelfGraph SDK behavior.
- Keep corpus normalization independent of QA, gold answers and benchmark annotations. Gold provenance is available only to evaluation code. Freeze thread-grouped splits before development experiments.
- Compare the same evaluation items with identical answer-generation settings, prompt policy and evidence budgets. Report coverage, failures and any scorer deviations.
- Preserve original Bengali, English, tables and identifiers. Record publication, issuance, legal validity and graph ingestion as different concepts. Unknown legal dates remain unknown.
- Use SDK-backed storage, retrieval and traversal. Cite the exact source passage for every extracted relationship. Preserve historical instruments and partial amendment scope.
- Keep credentials, downloaded data, models and generated indexes outside version control. Keep optional product work behind working retrieval and evaluation.
- Report measured results, including negative results, and keep the implementation checklist current.
