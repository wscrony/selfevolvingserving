# What survives at equal service attainment?

[Watch the 12 min 37 s study](https://selfserving.streamlit.app/?compare=field-slo) · [Compare capacity](https://selfserving.streamlit.app/?view=study&tab=capacity) · [Fix the arrival times](https://selfserving.streamlit.app/?view=study&tab=slo) · [Inspect repeated misses](https://selfserving.streamlit.app/?view=study&tab=accounts) · [GPU timelines](https://selfserving.streamlit.app/?view=study&tab=gpucheck)

**[New GPU load test](live.md)** · [Inspect first-token times and later token speeds](https://selfserving.streamlit.app/?view=study&tab=live). On one RTX 4090, 48 held-out length records yield 768 executions. At 32/32 completions under 30 seconds, measured gains range from 0.34% to 18.98%. The two streaming limits yield different outcomes.

**[Full-workload check](populations.md)** · [Compare all 132 blocks, the 65 updates and the 27 non-overlapping periods](https://selfserving.streamlit.app/?view=study&tab=scope). With exactly 1,872 of 2,080 turns on time across the 65 updates, throughput falls 9.81%. Across all 132 blocks, the sign is sensitive to load matching. The 218-gap results below describe the initial grid. The follow-up checks 1,730 gaps.

**At 90% on-time service in the 65 changed FreeInference blocks, the sign depends on what users wait for.** In our two-worker replay with recorded gateway durations, matching the share of model calls completed in under 30 seconds gives a 10.56% gain. Matching the share of complete agent turns within 900 seconds gives an 8.76% loss. At the unmodified arrival times, the measured difference in replay throughput is small (−0.21%). The comparisons answer different questions.

## What we test

[Lan et al., RSI-Scale, §§4–6](https://arxiv.org/pdf/2612.40527v1) optimize offline synthesis. We reuse the [independently implemented admission, concurrency and placement search](../rsi/), its selected seed and promoted policy, and the original validation rules. A finite grammar supplies proposals. The paper's policy writer, distributed simulator, disaggregated runtime, continuous batching, controller overhead and full deployment are outside this study. No customer deadlines are in the traces. This test examines what happens if we transfer those decisions to a service with an added deadline. It cannot measure a failure rate for the deployed system.

### Sources and scope

| Source | Published event | How it enters our experiment |
|---|---|---|
| [GitLab Duo Code Suggestions runbook](https://runbooks.gitlab.com/ai-gateway/code-suggestions/) | Generation response under 30 s. Separate completion target under 2.5 s and tolerance under 10 s. | One ready-to-finish model call, including queue time. We transfer binary thresholds. GitLab's Apdex covers non-streaming requests. We have no GitLab traffic, error stream or Apdex score. |
| [Huawei Cloud xDeepServe, §7.2](https://arxiv.org/html/2508.02520v6) | Production target in most cases for DeepSeek and K2, first token under 2 s and about 35 ms per subsequent token. | Both tests per call. We use mean time per later token ≤35 ms. The single-call model emits every 12.5 ms, so only first-token delay binds there. The direct gateway check uses observed times. We separate inputs ≤65,536 tokens because very long requests can take another service path. |
| [AWS AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html) and [harness](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/harness-operations.html) | 900 s synchronous cap, 3,600 s default harness timeout, 28,800 s limit for asynchronous microVM jobs. | Treat a complete turn as one invocation. These limits do not specify an attainment percentage. We let late work drain so output counts stay matched. |
| [QoServe, Table 3](https://www.microsoft.com/en-us/research/wp-content/uploads/2025/10/QoServe_CC_final_v2.pdf#page=8) | Production-representative study settings of 6 s and 50 ms for interactive calls, 600 or 1,800 s for relaxed calls. | Separate sensitivity tests at the call level. The older GPU archive only permits bounds on token-level deadlines. |
| [OpenAI Batch](https://developers.openai.com/api/docs/guides/batch) | Example completion window of 24 h, with expiration of unfinished work. | One separate simultaneous-block screen. Agent calls have dependencies, so this is only a batch-duration analogy. |
| [OpenAI Fast mode](https://openai.com/api-fast-mode/) | Model-dependent latency SLA based on window medians. | Excluded from individual deadlines. An interval median cannot certify an individual task. |

We set the required on-time percentages in this study. The records come from outside the services whose thresholds we borrow. No vendor promises those rates for these jobs.

## 1. Match attainment by changing the offered load

We test the same tasks at multiple spacings between starts. Each policy handles all tokens. The numerator is all useful output tokens. The denominator sums elapsed time from first arrival to final completion in each independent block, including idle gaps. This differs from the previous arithmetic mean of percentage changes across blocks and its time-to-90%-output metric.

**Exact expected match** repeats the same full workload at two tested load levels. If their on-time shares are a and b, the fraction of repeats at the lower share is (b − target)/(b − a). We minimize combined elapsed time over all bracketing pairs separately per policy. This is an offline capacity estimate. With a single equality plus normalization, an optimal mixture has at most two nonzero weights. **Single-load floor** instead uses the fastest single replay meeting or exceeding the stated target. Its realized shares can differ. Neither procedure retunes the scheduler on test outcomes.

| Workload and test | Share | Exact mix, seed → updated tok/s | Change | Single-load floor change |
|---|---:|---:|---:|---:|
| FreeInference, call <30 s | 90% | 7.475 → 8.264 | +10.56% | +8.47% |
| FreeInference, turn ≤900 s | 90% | 5.010 → 4.571 | −8.76% | −12.66% |
| FreeInference, turn ≤3,600 s | 95% | 14.644 → 14.058 | −4.00% | −4.43% |
| BurstGPT, call <30 s | 90% | 95.900 → 97.590 | +1.76% | +1.82% |
| BurstGPT, call <30 s | 95% | 79.362 → 79.445 | +0.11% | −0.08% |
| BurstGPT, first token and token pace | 99% | 7.347 → 7.376 | +0.39% | +0.95% |
| Mooncake Conversation and ToolAgent | 90% | Neither reaches either target | Unavailable | Unavailable |

The two BurstGPT single-load winners both have 8,617 timely calls out of 8,704 at the 99% first-token and token-pace floor. Their recorded gap multipliers differ. Using the seed's exact load gives essentially zero rate change. The [refined grid](capacity.md) reduced the coarse-grid estimate from +12.2% to +0.95%. In Mooncake, many requests have identical timestamps. Even an optimistic simultaneous-work bound caps the number that can finish under 30 seconds at 699/800 for Conversation and 1,295/1,440 for ToolAgent. These limits depend on the two modeled workers and timestamp resolution.

FreeInference uses 218 spacings including simultaneous arrivals and powers of two from 1/32 to 16 with 24 divisions per octave. A coarser 56-point check gave +10.96%, −9.82% and −4.00% in the first three rows. The sign was stable. Even the best 900-second load was below 91% on both sides. At equal 90% call attainment, the share of timely turns fell from 88.52% to 86.32%. At equal 90% turn attainment, the on-time call share rose from 92.17% to 92.55%.

[FreeInference grid](fi_grid.json) · [Exact mixes and qualifying peaks](fi_capacity.json) · [External traces](capacity.json) · [Exact external mixes and controls](diagnosis.json)

## 2. Hold demand fixed and vary the rollout

Among the 65 earlier updates we use 32 turns starting after each calibration ends. At recorded gaps this gives 2,080 evaluations, 34,070 calls and 16,912,675 useful output tokens per pass. We use one recorded call duration per model request as a fixed gateway cost. This can already contain network and upstream waiting. The two additional queues do not capture changes to cache service, batch interference or model output. For each next call the timer starts at the preceding completion plus its recorded gap. The first call starts waiting at turn arrival.

| Rule | Changes | By 900 s | Newly late / recovered | Full rate change |
|---|---:|---:|---:|---:|
| Seed | 0 | 1,760 | — | — |
| Use every promotion | 65 | 1,701 | 100 / 41 | −0.210% |
| Keep only changes that do at least as well on earlier records | 46 | 1,754 | 23 / 17 | −0.006% |
| Require exact equality on earlier records | 41 | 1,756 | 17 / 13 | −0.014% |
| Best retrospective mix at exactly 1,760 timely turns | 15 | 1,760 | 16 / 16 | +0.080% |
| Best retrospective mix without a deadline constraint | 15 | 1,751 | 25 / 16 | +0.102% |

**The 0.080% figure is an oracle ceiling for these pairs.** A dynamic program tracks the largest possible time saving for each integer difference in timely counts. Each block either keeps its seed or applies its frozen update. We test the recurrence against exhaustive enumeration on small cases. Actual online decisions cannot see future times. A stronger absolute requirement can be infeasible even if an exact relative match exists.

Mean initial queueing grew from 45.37 to 150.86 s per turn. Later waiting fell from 96.85 to 56.85 s. Restoring only the seed's concurrency limit recovered 1,763 timely turns. Restoring only its ordering yielded 1,698 and restoring only its placement yielded 1,701. This isolates the concurrency decision in this particular replay. Replaying with the earlier length-based clock instead increased the number of timely turns by 142. The result depends on service times.

A descriptive 2,000-resample interval over the 65 blocks is −0.66% to +0.01% for fixed-load throughput, +1.16 to +3.95 percentage points for timely calls, and −5.43 to −0.53 points for timely turns. The blocks are dependent. The 27 disjoint periods also show more timely calls (11,683 → 12,229) but fewer timely turns (701 → 661).

[Implementation](study.py) · [Block transitions](blocks.json) · [Full CSV](results.csv) · [External block transitions](public_load_all.json)

## 3. Identify who repeatedly misses

We removed 11 duplicate turn evaluations for the exposure analysis. Among 2,069 turns from 100 accounts and 480 sessions, 99 formerly timely turns missed 900 seconds and 41 recovered. Of 82 accounts with at least two formerly timely turns, 25 lost twice or more, 13 across multiple blocks. These 25 accounts contributed 86 of the 99 new misses. Among sessions, 25 of 265 lost twice or more.

The longest prompt quarter lost 46/449 previously timely turns (10.24%), compared with 12/414 (2.90%) in the shortest. Repetition alone could reflect usage volume. We observed 149 same-account pairs of new misses, versus an expectation of 141.7 after matching windows and 157.7 after also matching initial length quartile. This sample supplies no clear evidence of additional concentration by account after those controls.

Across all six days, 63,153/139,778 valid streamed calls met both transferred xDeepServe thresholds, including 13,028/24,154 with inputs up to 65,536 tokens. The source gateway did not run our policies. In a separate extra-queue replay on deduplicated turns, jointly timely first calls changed from 448 to 414, while timely later calls rose from 11,012 to 11,712. [Method and limitations](identity.md) · [Counts](identity.json) · [Observed timing control](identity_stress.json)

## Evidence boundaries and replication

FreeInference is the multi-call user trace. BurstGPT and Mooncake provide independent-request service controls. The two Mooncake files overlap. AgentTrace coding and Exgentic are recorded benchmark executions. AppWorld and τ² share benchmark families with the original RSI-Scale paper and are labeled controls here. AgentTrace can contain one-call tasks. We use recorded run durations to set the cutoff for those tasks. Results by dataset, timing and deadline appear in the CSV. Ineligible blocks retain the reference and are included in full workload summaries. FI changes conditions on promotion, FI all includes 132 complete post-cutoff blocks. One original block lacked a full later set. Test periods can overlap. The underlying [data recipe](../README.md) lists revisions and exclusions.

The [earlier one-GPU analysis](gpu_slo.md) uses archived paired forwards on 256 calls, with fixed-length synthetic token IDs from the first GPU run. It can verify completion times only. The separate [new GPU experiment](live.md) records every token. No full production deployment, customer SLA, predictive quality or inference billing is inferred here.

After preparing field/traces.json as described in the [parent study](../README.md), use Python 3.11+ and NumPy. The external loader verifies pinned files. The account study also needs PyArrow, orjson and zstandard. See [the isolated aggregate workflow](../../.github/workflows/slo-accounts.yml) for the temporary join.

```sh
python field/slo/public_load.py --all
python field/slo/study.py --collect
python field/slo/sweep.py --collect
python field/slo/populations.py
python field/slo/capacity.py
python field/slo/explain.py
python field/slo/identity_check.py
python field/slo/gpu_slo.py
python field/slo/verify_slo.py
```

[Clean recomputation](https://github.com/wscrony/selfevolvingserving/actions/runs/52021362386) · [Video validation](https://github.com/wscrony/selfevolvingserving/actions/runs/52021253385)

[Full grid recomputation](https://github.com/wscrony/selfevolvingserving/actions/runs/52027520115) · [GPU and final film validation](https://github.com/wscrony/selfevolvingserving/actions/runs/52028286424)
