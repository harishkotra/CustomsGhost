# TIDE dataset audit

## Pinned upstream resources

| Resource | Revision | License and runtime |
|---|---|---|
| TIDE GitHub | `5b54d67949571f1aaa6e88c7ee4f496ebd17378f` | MIT repository. The original materials are Bangladesh government instruments. |
| TIDE Hugging Face | `beb93beca1c420d0d99b07ff2ed15704bae6272f` | MIT dataset card. The Parquet download returned HTTP 401 and the dataset is gated. Every listed partition is called `test`. |
| TIDE paper | arXiv `2608.08512` | The public abstract reports 3,050 expert-verified questions spanning 1969–2025. |
| SelfGraph | `1f57df63f6f69d7388754f42d68a7a4a29744171` | Apache-2.0, SDK `0.3.1.dev0`, Python ≥3.10, Pydantic and Neo4j client dependency. Embedded SQLite needs no database server. |
| HydraDB | `0deffbc91d262b34048e55af75ed08c80fab4449` | Elastic License 2.0, Rust crate `0.5.0`. Inspected; database backend integration was optional and untested. |

[SelfGraph](https://github.com/hydra-db/selfgraph/tree/1f57df63f6f69d7388754f42d68a7a4a29744171) · [HydraDB](https://github.com/hydra-db/hydradb/tree/0deffbc91d262b34048e55af75ed08c80fab4449) · [TIDE GitHub](https://github.com/icsetepa44/TIDE/tree/5b54d67949571f1aaa6e88c7ee4f496ebd17378f) · [Dataset card](https://huggingface.co/datasets/mahbubhimel/TIDE/tree/beb93beca1c420d0d99b07ff2ed15704bae6272f) · [Paper](https://arxiv.org/abs/2608.08512)

## Corpus and provenance

The RAG pipeline's `JSON/merged_ec_output_canon_subentities.json` contains 644 document records spanning 3 Acts, 20 government orders, 12 rules and 609 SROs. Two SROs have empty `processed_clauses` lists: `20130606_160-AIN_2013_2447-Customs` and `20180626_196-AIN_2018_35_Customs`. The official `JSON/simplified_corpus.json` contains 4,940 passages across the remaining 642 source files, with 3,219 clauses and 1,721 metadata records. Every one appears in the local corpus. The stored Chroma SQLite snapshot contains 6,939 indexed embedding records in `customs_corpus`.

The canonical export preserves the original `resolved_text`, `text_id`, source path and merged clause ID. Language heuristics identify 3,016 Bengali passages, 1,496 with Bengali and Latin text, 427 English and one undetermined. The corpus contains 5,530,602 characters. The local encoder measured 2,256,930 E5 tokens over 8,408 overlapping chunks. These counts are tokenizer- and chunking-specific.

Original PDFs are staged under `Document Parsing/Custom_Data/Data/customs_*`. Corresponding OCR JSON appears under `customs_*_OCR`, with one path in the extraction mirror. The source OCR path resolves original instrument evidence and allows checking the table layout against the corresponding PDF. The benchmark thread metadata came from QA generation and was used solely to divide questions by thread.

[Upstream source OCR and PDFs](https://github.com/icsetepa44/TIDE/tree/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/Document%20Parsing) · [Pinned RAG files](https://github.com/icsetepa44/TIDE/tree/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/RAG%20evaluation%20pipeline)

## Task counts, partition and representative review

The GitHub RAG QA files contain 3,050 cases, 265 unique `thread_id` values and 157 unique `cluster_id` values. The public GitHub task exports have no separate development partition. The freeze algorithm assigns whole threads at seed 42 and takes the best task balance over 3,000 predetermined random proposals. The following audit examined original examples at zero-based positions 0, floor(N/3), and floor(2N/3) in each file, 24 examples in total. This was a task-shape audit, before development selection.

| Task | Total | Development | Held out | Observed evidence requirements across three inspected examples |
|---|---:|---:|---:|---|
| Temporal MCQ | 354 | 72 | 282 | Identify the notification repealed by SRO 128/2017, locate the commissioner's electronic submission authority, and distinguish jurisdiction under the 2016 licensing rules. |
| Event sorting | 207 | 42 | 165 | Reconstruct machinery and electronics exemptions, tariff table edits, and expansion of selection by official orders. Each uses multiple dated instruments. |
| Perturbation detection | 498 | 94 | 404 | Verify an asserted baggage scanning percentage, isolate an HS entry amendment, and check the 2025 definition of passenger. Requires exact details and contradiction handling. |
| Scenario short answer | 562 | 111 | 451 | Read a copper tariff table, verify 2016 manufacturer conditions, and source the enabling section of the 1969 Act. Mixes single- and multi-document evidence. |
| Temporal scenario short answer | 363 | 72 | 291 | Trace feed exemption updates, distinguish a BUET assessment from transit fees, and compare 2019 requirements with 2025 rules. |
| Relative-time QA | 463 | 95 | 368 | Match a 2017 computer-manufacturing exemption, locate payment changes nearly three years after 2021, and identify a subsequent official-orders expansion. Offsets sometimes express approximate framing. |
| Open-ended QA | 487 | 95 | 392 | Compare agricultural tariff frameworks, explain the role of a CNG certification authority, and distinguish 2018 and 2024 tax-evasion provisions. |
| Context misalignment | 116 | 22 | 94 | Verify a computer materials duty threshold, child baggage allowances, and historical license conditions against misleading supplied text. |

[QA and evaluator files](https://github.com/icsetepa44/TIDE/tree/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/RAG%20evaluation%20pipeline)

## Evaluator and vector baseline

`build_vector_db.py` uses store IDs based on `text_id` or `merged_metadata_number`. `rag_lib/config.py` pins `gemini-embedding-002` at 3,072 dimensions with separate document and query task modes. `rag_retriever.py` uses cosine distance, top 10 after deduplication and chunk-to-parent expansion. The local baseline uses quantized multilingual E5, a flat cosine index, independent E5 chunking and a common token budget. The official stored vectors were inspected, and a compatible Gemini query embedder would require provider access.

`RAG.py` and `rag_lib/eval_lib.py` define the answering prompts and deterministic MCQ, exact sorting and perturbation-verdict parsers. Official sorting can fall back to a single judge to parse unstructured answers. The five free-form tasks use `llm_council.py` and `rubric_scoring.py`. The three seats are Gemini 3.5 Flash, Claude Opus 4.6 and GPT-5.1. Atom votes require a 2-of-3 quorum. The deterministic rubric gates wrong dates and combines date matches with meaning; relative-time granularity can follow the supplied offset. Perturbation also separately judges why an incorrect statement is wrong.

At the pinned revision, GPT-5.2 RAG is 57.06%, Claude Sonnet 4.5 RAG is 58.05%, and GPT-5.2 gold context is 68.49% macro accuracy. These are upstream external reference points.

[Published TIDE results](https://github.com/icsetepa44/TIDE/blob/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/README.md) · [Scoring source](https://github.com/icsetepa44/TIDE/tree/5b54d67949571f1aaa6e88c7ee4f496ebd17378f/RAG%20evaluation%20pipeline)

## Hackathon listing

The public event page lists the SelfGraph, industry and public-benchmark objective, with an event window of December 13–15, 2026 UTC. It exposed no separate public submission form or detailed rules. The listing indicates Discord access is registration-dependent. Submission materials were prepared locally. [Official event](https://luma.com/hlswhrnt)
