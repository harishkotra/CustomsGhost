# Architecture

```mermaid
flowchart LR
  T[TIDE regulatory passages] --> C[Canonical corpus and manifest]
  C --> V[Dense multilingual cosine index]
  C --> S[SelfGraph SDK and embedded SQLiteStore]
  V --> A[Vector and temporal vector retrievers]
  S --> G[Graph and temporal graph retrievers]
  A --> B[Shared context budget]
  G --> B
  B --> L[Matched answer model and TIDE prompts]
  Q[Frozen public questions] --> A
  Q --> G
  L --> E[Evaluation artifacts]
  P[Gold provenance and official scoring] --> E
  E --> U[Benchmark Arena]
  B --> I[Investigation and Evidence Inspector]
```

The TIDE simplified source snapshot is the only ingestion input. It carries original clause and source identifiers. The evaluation process constructs a public question payload from a field allowlist, uses the upstream task-dependent query fields, and accesses reference facts only after retrieval and answer generation. The web application reads artifacts and never sends reference answers to the model.

The graph links source passages, documents, statutory identifiers and explicit HS Code mentions. Source-specific statutory change claims point to identifiers, allowing unresolved targets to remain visible. SDK alias and ontology-aware lexical search selects passage nodes, while bounded SDK traversal connects instrument identifiers, documents and neighboring evidence. A small bilingual glossary is used by both graph configurations. Exact instrument matches receive a priority adjustment in both.

Graph storage and special-purpose SQLite checkpoint databases are separate. Source records and their chunks live in the SDK's store. The application retains a canonical passage lookup for shared formatting, consistent windowing, and original provenance. Vector retrieval indexes the same text without graph metadata dependencies, using common source annotations in the strong variant.
