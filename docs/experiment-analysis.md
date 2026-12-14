# Experiment analysis

## Development

The development retrieval diagnostic covered 24 questions across all eight tasks, with a 1,024-token evidence budget. Full SelfGraph recalled 11.11% of annotated clauses, versus 12.64% for vanilla vector RAG, 9.72% for temporal vector RAG and 6.94% for the graph ablation. Full SelfGraph recalled more on three cases, vanilla retrieved more on four, and both recalled zero on 16. The graph discovered the gold clause for the scenario about the general regulatory duty on items with a 25% statutory import duty. Vector recovered the clause for a baggage perturbation case that the graph missed. These are selected development illustrations.

The initial development generation run was stopped after six of 36 planned system–case pairs. Four completions spent the output budget on their reasoning string and omitted the required choice. The compact format retained the upstream answer field names and parsers across all systems. The subsequent three-case development smoke completed all 12 pairs with clear parseable outputs. Both vector systems scored two of three, while both graph systems scored zero. The retained diagnostic artifacts include the early format failures.

## Held-out retrieval

The seeded 64-question retrieval sample covered eight questions in each official task. All 256 planned comparisons ran. Full SelfGraph recalled 4.08% of annotated clauses, versus 3.60% for vanilla vector, 2.06% for temporal vector and 1.73% for the graph ablation. The full graph versus vanilla gap was +0.48 percentage points (95% paired thread bootstrap interval −3.19 to +4.61 points). Full SelfGraph recalled evidence in six of 64 cases, while vanilla vector did in nine. Full SelfGraph obtained higher within-case recall on four questions, vanilla on five, and neither retrieved an annotated clause on 53 questions. The highest margins favoring Full SelfGraph were in perturbation detection and scenario questions. Vanilla had higher recall in relative-time and open-ended questions.

A scoring-only audit found that every QA annotation referred to a clause ID present in the permitted source snapshot. The 640-token evidence ceiling and sparse cross-language lexical matches limit coverage, particularly when event descriptions omit instrument IDs. On this sample the full graph resolved 12 query dates, surfaced change or reference edges in four cases, and excluded explicitly future passages in two cases. Temporal selection changed gold-clause recall versus the graph ablation in two cases. The real S.R.O. 182-AIN/2010 demo separately isolates a direct date-boundary effect.

Vanilla vector retrieval took 116 ms p50 and 343 ms p95. Full graph retrieval took 557 ms p50 and 866 ms p95. These were local CPU wall times. Local vector indexing took 837 seconds and full graph building took 239 seconds. Both used local compute with zero API charges.

## Held-out answer scoring

| Configuration | Macro and micro answer accuracy | Temporal MCQ | Exact event order | Perturbation verdict | Macro evidence recall |
|---|---:|---:|---:|---:|---:|
| Vanilla vector RAG | 41.67% | 75.00% | 0.00% | 50.00% | 3.60% |
| Temporal vector RAG | 41.67% | 75.00% | 0.00% | 50.00% | 2.06% |
| SelfGraph ablation | 41.67% | 75.00% | 0.00% | 50.00% | 1.73% |
| Full SelfGraph | 41.67% | 75.00% | 0.00% | 50.00% | 4.08% |

The answer run completed 48 planned comparisons. Full SelfGraph versus vanilla was +0.00 points (95% interval [+0.00, +0.00] points). These results leave the hackathon performance target unestablished. Full SelfGraph was correct on 0 cases where vanilla was incorrect. Vanilla was correct on 0 cases where Full SelfGraph was incorrect. Both were incorrect on 7.

- Both systems incorrect, `event_sorting:1`. Arrange these baggage regulation changes in chronological order. Vanilla evidence recall was 0.00% and Full SelfGraph recall was 0.00%. Open the saved case for the actual predictions and source excerpts.

| Configuration | Answer calls | Generation p50/p95 | Retrieval p50/p95 | Mean evidence tokens | Failures |
|---|---:|---:|---:|---:|---:|
| Vanilla vector RAG | 12 | 15390/17703 ms | 78/171 ms | 622.5 | 0 |
| Temporal vector RAG | 12 | 14932/18213 ms | 112/197 ms | 620.7 | 0 |
| SelfGraph ablation | 12 | 16089/21316 ms | 821/3864 ms | 631.0 | 0 |
| Full SelfGraph | 12 | 925/14912 ms | 550/742 ms | 629.4 | 0 |

Generation and retrieval ran on local CPU. The latency observations include warm-cache effects and shared machine activity. API charges were zero.

In held-out `perturbation_detection:441`, the temporal graph supplied the entire annotated parent-clause set and still predicted the wrong verdict. None of the five cases each system answered correctly contained an annotated parent clause in the sent evidence. This separates the observed answer accuracy from demonstrated grounding.
