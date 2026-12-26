# Which GPU calls meet a published response target?

On NL2Bash, long prompts first raised useful throughput from **104.49 to 106.98 tokens/s**. Under a 30-second deadline, 27 of 32 calls passed before the change and 28 after. Two previously timely calls became late and three late calls became timely. Under a 10-second deadline, both orders delivered 8 of 32 on time, yet five calls lost and five regained timely service. A matching count does not identify who was affected.

## What we timed

We rescored the [archived paired GPU measurements](../gpu/README.md). All 16 calls in each block arrive at time zero. The clock includes queueing behind earlier batches of four, prefill and generation on one RTX 4090 running Qwen3-0.6B, with synthetic IDs sized from recorded final calls. No request crosses the network. The timed calls reproduce a small admission-order decision inspired by RSI-Scale. The measurements cover only the model call. We have no end-to-end agent or customer-service guarantee in these logs.

[GitLab Duo's Code Suggestions runbook](https://runbooks.gitlab.com/ai-gateway/code-suggestions/) specifies a code-generation response target below 30 seconds. Its distinct code-completion indicator uses a target below 2.5 seconds and a tolerated time below 10 seconds. Apdex counts non-streaming requests. We transfer these three strict thresholds to completed GPU calls. We report binary threshold attainment, without scoring provider errors or calculating Apdex. Only the code workloads approximate the use case. For all cohorts, the provider, model, queue and hardware differ. This is a retrospective comparison with published criteria, independent of the original policy selection.

## Fixed pairs on held-out calls

Each row uses a policy fixed before timing the held-out calls. The probe is the previously chosen alternative in the first three rows. MBPP applies a frozen policy selected on FreeInference. For retail the prior validation step kept FIFO. Thus the recorded retail alternative is a diagnostic experiment. The retained policy gives 0% change relative to itself. The two τ² cohorts come from a benchmark family used by RSI-Scale.

| Workload | Alternative and status | Calls | Under 30 s, FIFO → probe | Newly late / recovered | Useful tokens/s, FIFO → probe | Full rate change | Rate changes in two repeats |
|---|---|---:|---:|---:|---:|---:|---:|
| FreeInference | Short first, selected | 64 | 43 → 59 | 2 / 18 | 23.29 → 28.48 | +22.26% | +22.33%, +22.18% |
| NL2Bash | Long first, selected | 32 | 27 → 28 | 2 / 3 | 104.49 → 106.98 | +2.38% | +2.57%, +2.19% |
| τ² airline | Long first, selected | 48 | 48 → 48 | 0 / 0 | 64.19 → 66.16 | +3.07% | +2.52%, +3.63% |
| MBPP | Short first, external transfer | 32 | 13 → 14 | 6 / 7 | 99.99 → 102.22 | +2.22% | +2.36%, +2.09% |
| τ² retail | Long first, rejected | 80 | 80 → 80 | 0 / 0 | 62.23 → 68.35 | +9.84% | +9.97%, +9.71% |

**Reading a matched pair.** We compare integer counts over identical requests at the same absolute deadlines. If the counts match, the entire observed throughput change holds at equal attainment. FreeInference, NL2Bash and MBPP improve 30-second attainment, so they satisfy a no-decline constraint without supplying an exact match on the paired mean. The two equal-count results on this threshold are both ceiling effects. We never discard a subset of calls to force a match. No curve interpolation, workload rescaling or held-out policy selection enters the comparison.

Each 16-call block ran twice, reversing policy order. Each call contributes one paired mean completion time. For the 30-second criterion, repeats agree on counts and reversals except MBPP's second pass, when 13 calls met the target under each order with six newly late and six recovered. For each policy we divide total useful output tokens by the sum of the mean elapsed times of whole blocks. Every token counts, including those in late requests. The [earlier summary](../gpu/outcomes.csv) averaged block rates over repeats before aggregation. That changes the MBPP rounded value from +2.22% here to +2.23% there.

The number of independent workloads is small. Neither repeats nor calls in a batch are independent samples of production. In a descriptive leave-one-block-out check, the two single-block estimates for NL2Bash were +0.23% and +4.38%. Neither the repeat span nor the deletion range is a confidence interval.

### One 16-call block on NL2Bash

* Call 1 has 1,562 input and 224 output tokens. Sorting sends it from batch 1 to batch 4. Its finish moves from 7.34 s to 30.15 s, missing both the 10-second and 30-second thresholds.
* Call 16 has 1,606 input and 225 output tokens. It moves from batch 4 to batch 2. Its finish changes from 30.22 s to 14.57 s, inside the 30-second threshold.
* Call 5 has 1,699 input and 202 output tokens. It moves from batch 2 to batch 1. Its finish changes from 14.08 s to 6.73 s, inside the 10-second threshold.

### The shorter completion targets

| Workload | Under 10 s, FIFO → probe | Newly late / recovered | Under 2.5 s, FIFO → probe | Newly late / recovered |
|---|---:|---:|---:|---:|
| FreeInference | 15 → 31 | 7 / 23 | 0 → 10 | 0 / 10 |
| NL2Bash | 8 → 8 | 5 / 5 | 0 → 0 | 0 / 0 |
| τ² airline | 48 → 48 | 0 / 0 | 20 → 18 | 12 / 10 |
| MBPP | 1 → 2 | 1 / 2 | 0 → 0 | 0 / 0 |
| τ² retail diagnostic | 80 → 80 | 0 / 0 | 30 → 18 | 24 / 12 |

The airline order improves throughput but fails the no-decline check at 2.5 seconds. The equality at zero for the coding cohorts is a floor effect. A service requiring high absolute attainment would reject both schedules there.

## How does a length-dependent target change the answer?

[Goel et al., QoServe, ASPLOS 2026, Table 3 and equations 1–3](https://www.microsoft.com/en-us/research/wp-content/uploads/2025/10/QoServe_CC_final_v2.pdf) describe classes representative of production workloads at a large cloud provider. We transfer their criteria as an additional sensitivity check.

* **Q1 interactive.** The paper schedules token number *k*, starting at 1, against a cumulative deadline of **6 + 0.05 × (k − 1) seconds** from arrival. The final-only screen tests the last token at the actual generated length. Meeting this deadline is necessary but insufficient for meeting every deadline. It cannot establish the time to first token or each adjacent token gap.
* **Q2 and Q3 non-interactive.** Completion must occur within 600 or 1,800 seconds respectively. Both orders pass every call in all five cohorts in each repeat. All measured calls finished within 64 seconds. This ceiling makes the longer budgets weak tests of policy safety.

The GPU harness synchronized on each decode step but discarded the full event list. Each batch emitted one token per active call per step. A call with *k* output tokens therefore records the time of step *k* for that batch, also constraining longer calls. The archived rate through 90% of output identifies one additional step time per block by counting useful tokens in the recorded order. The code never imputes a constant decode rate.

If an observed step already missed its deadline, the call cannot have met all deadlines. This gives an upper bound on passes. Between successive observed positions *a* and *b*, if the timestamp at *b* is no later than the deadline for *a + 1*, monotonicity guarantees every intervening step meets its deadline. We use *a = 0* for the first segment. If all segments pass this stronger check, the call is certified. The results bound adherence to cumulative deadlines, which allow earlier tokens to accumulate slack. They do not bound every individual inter-token interval by 50 ms.

| Workload | Q1 final only, FIFO → probe | Newly late / recovered | FIFO all tokens certified to possible | Probe all tokens certified to possible |
|---|---:|---:|---:|---:|
| FreeInference | 16 → 24 | 10 / 18 | 14–16 of 64 | 24 of 64 |
| NL2Bash | 16 → 16 | 7 / 7 | 8–16 of 32 | 0–16 of 32 |
| τ² airline | 48 → 48 | 0 / 0 | 48 of 48 | 48 of 48 |
| MBPP | 8 → 8 | 5 / 5 | 0–8 of 32 | 0–8 of 32 |
| τ² retail diagnostic | 79 → 73 | 7 / 1 | 72–76 of 80 | 72 of 80 |

Equal final-token counts on NL2Bash do not establish equal interactive performance. On τ² airline all cumulative deadlines are provably met under both orders. These intervals reflect missing event times, independent of sampling uncertainty.

## Reproduce offline

From the repository root, run `python3 field/gpu/check.py`, then `python3 field/slo/gpu_slo.py`. Only the Python standard library is needed. [Summary CSV](gpu_slo.csv) · [Per-call clocks and bounds](gpu_calls.csv) · [Paired repeats and deletion sensitivity](gpu_slo.json) · [Code](gpu_slo.py).

The files distinguish `paired_mean`, `first` and `second` observations. Count the paired mean once per call. Blank equal-gain or no-worse cells indicate that the pair failed the indicated comparison. Attainment fields for Q1 score only the final deadline. Bounds always refer to the cumulative Q1 schedule and are repeated alongside each target for convenience.
