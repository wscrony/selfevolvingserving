# Equal deadlines on the full trace

[Change the target](https://selfserving.streamlit.app/?view=study&tab=scope) · [Recompute](populations.py) · [Full results](populations.json)

What fraction of a throughput gain remains depends on the unit being protected, which periods are included, and how arrival gaps are chosen. All rates below count useful output through the last completion. We use the two-worker replay and recorded call durations described in the [main protocol](README.md). The 90% and 95% shares are our sensitivity settings. These results describe a transferred scheduling mechanism, with no production SLA attached.

## Direct comparisons at identical counts

We first select the lowest on-time count that both policies achieve at one tested load each, subject to the percentage floor. At that count we maximize the rate of each independently. The eligible counts and workloads match. Arrival spacings can differ. Repeated turns across evaluation periods are counted each time. None of the rows chooses a count to maximize the difference.

| FreeInference sample | Deadline | Same number on time | Seed → updated output tokens/s | Change |
|---|---|---:|---:|---:|
| All 132 blocks | Call under 30 s | 62,671 / 69,586 | 8.574 → 8.986 | +4.80% |
| All 132 blocks | Turn within 900 s | 3,802 / 4,224 | 4.776 → 5.222 | +9.33% |
| All 132 blocks | Turn within 3,600 s | 4,017 / 4,224 | 17.506 → 17.206 | −1.71% |
| 65 changed blocks | Call under 30 s | 30,685 / 34,070 | 7.390 → 8.082 | +9.36% |
| 65 changed blocks | Turn within 900 s | 1,872 / 2,080 | 5.082 → 4.583 | −9.81% |
| 65 changed blocks | Turn within 3,600 s | 1,976 / 2,080 | 14.644 → 13.997 | −4.42% |
| 27 non-overlapping changes | Turn within 900 s | 778 / 864 | 5.082 → 4.987 | −1.86% |

The 67 retained blocks influence the pooled deadline count and the spacing that attains it. At unchanged arrival times they add no new difference. All 132 blocks give 3,534 → 3,475 timely turns by 900 seconds, 58,452 → 59,293 calls under 30 seconds, and −0.134% total throughput. Restricting to the 65 changes leaves the same −59 turns and +841 calls. That does not imply the same rate difference when gaps can vary.

## What if the required *share* is identical in expectation?

For each policy we also allow up to two whole-workload spacings. We minimize expected elapsed time at the required on-time share before dividing identical tokens by that time. Using one discrete load and requiring one particular integer count can exclude a faster policy setting that finishes **more** requests in time. In the 132-block 900 s case this restriction excludes several options, especially for the seed. The initial apparent +9.33% becomes −0.87% when both schedules can mix. If we require only a 90% floor with one load each, the chosen counts can differ.

| Population and deadline | 218 gaps | 434 | 866 | 1,730 | 1,730 with gap variation |
|---|---:|---:|---:|---:|---:|
| All, 90% calls under 30 s | +2.37% | +1.93% | +1.93% | +2.06% | +2.33% |
| All, 90% turns by 900 s | +2.89% | +1.99% | +2.94% | −0.87% | +0.97% |
| All, 95% turns by 3,600 s | −1.65% | −1.65% | −1.63% | −1.63% | −1.83% |
| Changes, 90% calls under 30 s | +10.56% | +10.63% | +10.10% | +10.13% | +10.52% |
| Changes, 90% turns by 900 s | −8.76% | −9.20% | −8.08% | −11.65% | −10.16% |
| Changes, 95% turns by 3,600 s | −4.00% | −3.99% | −3.99% | −3.94% | −4.22% |
| Non-overlapping, 90% turns by 900 s | −1.31% | −1.31% | +2.33% | −3.71% | −1.10% |

**The full-workload 900-second effect changes sign.** An isolated gain on the finite grid does not establish an online improvement. The changed blocks show a more consistent conflict between calls and whole turns. None of the estimates is an upper bound on arbitrary policies or continuous spacings.

Each grid includes zero and powers of two from 1/32 to 16. Each refinement halves the log interval. The sensitivity column first averages elapsed time and counts over 29 equally weighted log-spaced factors from 2^(−14/192) to 2^(14/192) per nonzero center, roughly ±5%. Centers requiring extrapolation are excluded. All arrivals in a block use the same factor. Zero remains zero. This is a common shift of offered load, not per-request noise.

To reproduce, prepare field/traces.json using [the data instructions](../README.md), then run python3 field/slo/populations.py. The lower convex hull in count–time space is checked against the exhaustive two-point solver on the original 218-gap grid. Every count and elapsed time for the 65 changes is cross-checked at those spacings. The fixed input traces, causal cutoff and chosen policy pairs are unchanged.
