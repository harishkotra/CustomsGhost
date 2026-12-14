# Fresh Mac deterministic comparison

SelfGraph did not establish an answer-accuracy gain on the 170 fresh deterministic questions. It tied the temporal vector control on every case, and its +0.16 percentage-point macro difference versus vanilla vector has a 95% paired thread-bootstrap interval of −5.56 to +6.10 points. There were 9 wins, 7 losses and 154 ties against vanilla; all 170 pairs tied against the temporal control (95% interval [0, 0]). The pairs span 42 threads. SelfGraph's evidence recall rose 4.01 points against vanilla (95% interval +1.28 to +7.17) and tied the temporal control.

| Task | Vanilla vector | Temporal vector | SelfGraph |
|---|---:|---:|---:|
| Temporal MCQ | 25/52 | 28/52 | 28/52 |
| Exact event order | 4/31 | 2/31 | 2/31 |
| Perturbation verdict | 57/87 | 58/87 | 58/87 |
| Three-task macro | 42.17% | 42.32% | 42.32% |

All 510 pairs returned answers and were scored. Seven malformed MCQ answers were scored incorrect (3 vanilla, 2 temporal vector, 2 SelfGraph); no event orders failed parsing. There were no request failures or unresolved pairs. Maximum reported generation prompt size was 2,338 tokens and maximum output was 256 tokens. There were no judges in this run. The manifest records `qwen2.5:14b` at digest `7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6` and local multilingual E5. Elapsed: 1h 43m 17s, or 4.94 pairs/minute. Total model API spend: $0.

## Frozen event-order traces

- **Decisive evidence missing — `event_sorting:41`.** SelfGraph sent none of the three annotated baggage declaration clauses. One excerpt contained a seven-day extension for an audit, a different legal action. SelfGraph reversed all three events: `0,2,1` versus `1,2,0`.
- **Evidence retrieved but cut before the decisive text — `event_sorting:166`.** The SelfGraph trace includes SRO 193/2025 clause 5, showing that inspection leads to a report and approval, but clips the text before the certified copy must be filed with each Bill of Entry. SelfGraph put that filing first (`0,2,1` versus `2,1,0`). Vanilla vector's trace includes the complete filing requirement and its answer was exactly correct. The missing tail makes this a failure of supplied evidence even though clause-ID recall registers a hit.
- **Relevant evidence present, order still wrong — `event_sorting:135`.** SelfGraph displayed the baggage rule requiring a Schedule-1 declaration from all arriving passengers and procedures for unaccompanied baggage, including the operative language of the annotated clause. It still put that event after the later terminology/forms update (`1,0,2` versus `1,2,0`). The latter event's annotated clause was absent, so this is partial evidence, not a demonstration that the entire timeline was recoverable from the excerpts.

The fixed-evidence prompting experiment is separate. This deterministic comparison does not support a hackathon accuracy claim. The eight-task strict comparison requires the local replacement council, whose acceptance by the organizers is unverified.
