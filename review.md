# Review of the agent serving seminar

Five AI reviewers independently assessed the original 56-slide draft. Each took a different technical perspective and raised five concerns. No external human expert reviewed or endorsed this material. The 25 entries below retain overlapping findings so readers can see where reviewers independently flagged the same problem.

The current edition has 63 slides. It adds three maps of the research area on slides 6–8 and four explanations on slides 12, 18, 25 and 42. All references below use **current slide numbers**. The review covered the original draft. The new maps, English narration and additional simulations came later.

## 1. Workflow planning and optimization

| Concern | Revision and remaining question |
| --- | --- |
| 1. CARTA appeared to wait for cache loss. | Slide 10 shows two alternatives at first allocation. Three cached units preserve the original input. Two allow the edit. A queue delay can change the lookup result. |
| 2. The throughput gain looked attributable to eviction order alone. | Slides 11–13 separate admission, eviction scoring and full-system replay. The eviction-only timing model estimated a 1.6% gain over least-recently-used eviction. Estimating future waits from past data alone still needs testing. |
| 3. Murakkab appeared to save a GPU by adding parallelism. | Slides 14–16 show the existing parallel paths and how moving speech recognition overlaps its extra time with code generation. The 1,164 to 912 GPU estimate combines joint planning and sharing. Their individual contributions remain unresolved. |
| 4. SymbioSys looked like it replanned one task three times. | Slides 17–20 distinguish offline alternatives from one live plan informed by recent load. Removing serving state gives 64% in 43 seconds, compared with 66% in 34 seconds for full adaptation. |
| 5. Different evaluation budgets and quality metrics invited a ranking. | Slides 19–20 and 46 identify the capped Murakkab search and the six-benchmark mean. The 63% in 33 seconds and 66% in 34 seconds are rounded group means. They leave individual task outcomes open. |

## 2. Simulation and live policy updates

| Concern | Revision and remaining question |
| --- | --- |
| 1. Three cache protection rules were easy to confuse. | Slides 21 and 23–24 distinguish a learned protection interval, a handwritten pressure rule and a fixed interval. The same pressure rule has different effects under different queue orders. |
| 2. Priority appeared to change while a request was already queued. | Slides 22–25 compare states at queue entry. The 2.8% improvement belongs to a combined priority rule. A paired GPU test of the policy ranking remains open. |
| 3. ShadowSched’s model validation and live trial blurred together. | Slides 26–27 and 45 separate a 12-hour shadow test, a 24-hour live trial of tuned weights and a simulation of generated code. The live 90th-percentile gain and simulated 95th-percentile gain have different baselines. |
| 4. A high RSI-Scale search score seemed sufficient for deployment. | Slides 29–30 add checks on held-out arrival orders, replay of actual placements, discarded shadow decisions and rollback. They illustrate how memory pressure can reverse the preferred input length. |
| 5. A comparison with another system was used to estimate the value of live updates. | Slide 32 compares frozen and updated policies in the same gateway. Slide 46 keeps the separate 31.5% comparison with llm-d. Neither comparison measures answer quality. |

## 3. Cache management and sparse attention

| Concern | Revision and remaining question |
| --- | --- |
| 1. SHADOWPREFILL’s switch latency could be mistaken for whole-task speedup. | Slide 40 uses one model pair. Time to the first token after switching fell 65.9%, while total model time per task barely changed. |
| 2. Tandem’s queue order and choice of server were conflated. | Slides 41–42 separate the weighted queue example from the measured class tradeoff. Raising premium priority reduced the longest completed premium time by 13% and raised the standard maximum by 21%. Unfinished jobs require separate accounting. |
| 3. Mosaic’s memory placement and comparison baseline were unclear. | Slide 36 identifies the first 64 and latest 256 tokens kept on the GPU and the groups needing older data. It pairs the 128K speed result with the specific Quest configuration and both RULER scores. |
| 4. OasisKV’s retained block count looked like its transfer count. | Slides 37–38 distinguish missing remote blocks from selected slices copied to the GPU. Reducing retained blocks per head from 192 to 64 increased throughput by about 50% and reduced the score by five points. |
| 5. CARTA mixed arriving sessions, completed requests and quality baselines. | Slides 11–13 distinguish planned memory from available memory. Replay compares requests per second with Concur. Quality uses the unmasked baseline. A cold return means less than 5% of the prompt was cached. |

## 4. Experimental design and causal interpretation

| Concern | Revision and remaining question |
| --- | --- |
| 1. Completed agents might be counted as solved problems. | Slide 32 reports output tokens per second and explains the 24 rollouts per task. It omits the ambiguous completion counts. Accuracy and the isolated effect of code rewriting remain open for this comparison. |
| 2. Different cache estimates need not reverse Tandem’s ranking. | Slide 41 gives the actual boundary. At weight two, A moves ahead below 600 uncached tokens. At 600, the scores tie and arrival order decides. |
| 3. Replay error and a real policy change needed different controls. | Slides 43–47 recognize prior joint routing work and propose matched live runs against predicted differences. A separate test varies retention at fixed capacity. These are proposed experiments. |
| 4. The synthesis lost the evidence type and denominator. | Slides 46–47 label estimates, replays, simulations and live measurements. The proposed outcome counts correct answers by deadline across all arrivals, including those that never finish. |
| 5. Our R6 appendix needed the time origin, comparison groups and learning control. | Slides 49–52 measure deadlines from dispatch and identify the 12 matched groups in the capacity test. Neutral and Relay each achieved 97 timely answers out of 180, with different routing decisions. Equal totals leave equivalence unproven. |

## 5. Exposition and animation

| Concern | Revision and remaining question |
| --- | --- |
| 1. The answer to the live-update question was buried in notes. | Slide 32 displays 12,437 and 18,170 output tokens per second side by side. The same-gateway improvement is 46.1%. |
| 2. The arriving job obscured the cache label and the 9-second return was unexplained. | Slide 2 separates the occupied spans and shows both sums. An unchanged two-second tool call returns at six or nine seconds depending on when it starts. |
| 3. The CARTA drawing and text implied conflicting actions. | Slide 10 labels two alternative allocation states. The second state illustrates a different cache lookup before execution. |
| 4. The Tandem animation needed a numerical reason for the reversal. | Slide 41 shows A moving from 800 ÷ 2 = 400 to 400 ÷ 2 = 200 while B stays at 300. The smaller score runs first. |
| 5. Our R6 illustration made one eviction look inevitable. | Slide 49 separates the required 86-block shortfall from one possible allocation. The diagram labels the eight blocks B keeps. Slide 50 then counts outcomes across all five users. |

[Experimental evidence and sources](evidence.md) · [Limitations and proposed tests](limitations.md)
