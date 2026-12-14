# Measured latency and model API spend

Per-question latency sums timed retrieval and generation, including generation retries. The run used a fixed serial arm order, so prefix-cache reuse can affect comparisons.

| System | Answers timed | Mean (s) | Median (s) | P95 (s) | Model API cost per timed question |
|---|---:|---:|---:|---:|---:|
| temporal_graph_v2 | 170 | 4.31 | 4.26 | 7.23 | $0.0000 |
| temporal_vector_v2 | 170 | 13.97 | 15.20 | 20.18 | $0.0000 |
| vector | 170 | 18.04 | 18.38 | 21.56 | $0.0000 |
