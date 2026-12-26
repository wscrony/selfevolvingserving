# Do the same accounts lose service repeatedly?

Our paired tests distinguish a **new miss** from any late completion. A new miss is a turn that the seed finishes within the chosen deadline and the promoted policy finishes after it. A rescue reverses that transition. Even a repeated miss by the same account can coincide with more rescues for that account. An account may represent multiple people.

## What the measurements cover

The [FreeInference gateway release](https://huggingface.co/datasets/harvardMadsys/freeinference_agentic_trace) distinguishes accounts, sessions, human turns and calls. We rebuilt this linkage for the six pinned files in [cohorts.json](../cohorts.json) and verified that every time, length, prefix and gap matched the earlier numerical projection in order. Each eligible turn has at least two non-overlapping top-level calls with usable token counts. The files are large-file selections from July and August. They are not a random sample.

For the policy comparison, we froze each of the [65 previously promoted pairs](../rsi/decisions.json). We used the first 32 turns starting after each calibration finished, preserving recorded arrival gaps. These 2,080 evaluations include eleven repeated positions, so we retained each turn's earliest evaluation for the account analysis. This leaves 2,069 distinct turns and 33,895 calls. A session may contain many turns. One account can contribute to many sessions. Distinct evaluation windows do not establish independence. See the [timing audit](../rsi/audit.md). No account or session labels enter the scheduler.

The [two-worker model](../rsi/engine.py) assumes one active call per worker. We use two service-time assumptions with the same frozen policies.

- The original clock bills 20 ms per call plus 4,000 uncached input tokens per second and 80 output tokens per second. It models cache reuse. Turn latency includes waiting, every call and every recorded gap. For the first call we time the first token after one decode interval and the last token at decode completion.
- The observed-duration control holds each call's elapsed time at its recorded value and adds simulated waiting. These service times can already include network and upstream queueing delays. The control cannot capture changes in prefill cost, cache savings or service-time interference caused by routing. It tests the extra queue in front of a fixed gateway.

## What counts as a deadline?

| Unit | Source and threshold | How to read it |
|---|---|---|
| Full turn | [AgentCore synchronous request](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html), 900 s | A runtime cap applied as a sensitivity test, assuming one invocation per turn. |
| Full turn | [AgentCore harness timeout](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/harness-operations.html), 3,600 s | A configurable default. We keep unfinished work in the replay to measure eventual completion. |
| Full turn | Reference P90 from each calibration window | Our earlier relative budget. A separate 2× test compares each task with its own seed completion time. |
| First call | [QoServe, Table 3](https://www.microsoft.com/en-us/research/wp-content/uploads/2025/10/QoServe_CC_final_v2.pdf#page=8), 6 s to first token or 600 s to last token | Separate research sensitivity tests. We isolate the first-token component of Q1 and test Q2 separately. |
| Streamed call | [Huawei Cloud xDeepServe, §7.2](https://arxiv.org/pdf/2508.02520#page=28), first token under 2 s and at most 35 ms per subsequent token on average | A production target transferred to unrelated traffic. The paper describes these targets for most cases and separates very long requests. |

FreeInference has no disclosed customer deadlines in these records. A threshold crossing here does not identify an incident on the source service. Neither the 900 s nor the 3,600 s limit is a promised success rate.

## Who loses while the aggregate improves?

For the 3,600 s test on our original service model, the new policy finished **84 more turns on time overall**. Yet it finished **69 fewer on time among the longest quarter**. Of 257 timely long turns, 87 newly missed (33.9%). Among 319 timely short turns, 10 newly missed (3.1%). Here length refers to the first prompt, which the scheduler can see when a turn arrives.

| Service assumption and screen | Timely before → after, out of 2,069 | Newly late | Rescued | Shortest quarter, new misses / timely before | Longest quarter, new misses / timely before |
|---|---:|---:|---:|---:|---:|
| Original model, 900 s | 480 → 618 | 68 | 206 | 10 / 159 | 15 / 63 |
| Original model, 3,600 s | 1,221 → 1,305 | 162 | 246 | 10 / 319 | 87 / 257 |
| Fixed gateway durations, 900 s | 1,751 → 1,693 | 99 | 41 | 12 / 414 | 46 / 449 |
| Fixed gateway durations, 3,600 s | 2,026 → 2,019 | 8 | 1 | 0 / 503 | 6 / 504 |
| Original model, prior calibration P90 | 1,847 → 1,845 | 77 | 75 | 9 / 465 | 52 / 453 |
| Original model, first token in 6 s | 20 → 21 | 2 | 3 | 2 / 20 | No timely seed turn |
| Original model, last token of first call in 600 s | 1,149 → 1,069 | 270 | 190 | 40 / 323 | 72 / 221 |

**The overall direction reverses when service durations change.** In the 900 s test, the original model gains 138 timely completions and the fixed-duration control loses 58. The latter has a 10.2% new miss rate among previously timely long prompts and 2.9% among short prompts. Service times and queueing assumptions matter for both the baseline and the effect size. Neither simulation establishes how often production jobs are lost. In the separate relative-slowdown screen, 201 turns took over twice as long, including 99 of 517 in the longest quarter and 14 of 517 in the shortest.

## Why count pairs?

One account may supply many more turns than another. To check how much recurrence its activity alone could explain, count the unordered pairs of **different** newly late turns with the same account. An account with three such turns contributes three pairs. Repeat the calculation for sessions.

The reference keeps exactly the observed number of new misses in each evaluation window and draws their labels uniformly among turns that met the seed budget. A stricter reference also preserves the number within each initial prompt quartile of the window. With `n` eligible turns and `m` new misses in a stratum, a particular pair within it is drawn with probability `m(m−1) / [n(n−1)]`. Across strata we multiply their respective `m/n` probabilities. Summing over same-account pairs gives the exact expected count. The benchmark represents random assignment conditional on exposures. It supplies a descriptive comparison, without a causal or significance claim.

Length quartiles in the paired tests are the four equal ranks within each original 32-turn window before deduplication. Ties follow arrival order. In the separate gateway summaries, we rank all turns in the relevant population by first prompt length and assign every call to that turn's quartile. This preserves the difference between a first and a later call in the same turn.

## Timing checks and reproducibility

The source-only gateway check uses streamed calls with valid first-token timing in the closed interval from zero to total call time and at least two generated tokens. TPOT is the elapsed time after the first token divided by the number of remaining tokens. Gateway timing can include buffering. We cannot identify every inter-token stall.

First regenerate the numerical projection using [the original recipe](../README.md). Then run these commands from the repository root. The temporary account/session equality join stays on the runner. Share only aggregate outputs.

```sh
set -e
join_path="$(mktemp)"
trap 'rm -f "$join_path"' EXIT
python field/slo/identity_fetch.py "$join_path"
python field/slo/identity.py "$join_path"
python field/slo/identity_stress.py "$join_path"
python field/slo/identity_check.py
```

The [aggregate](identity.json) separates source timings from modeled outcomes. The [incremental queue check](identity_stress.py) keeps actual per-call time to first token and observed decode speed, then adds simulated waiting before each call. For the first call the clock starts at turn arrival. Later calls are released after the preceding simulated completion and the recorded gap. The input-length check restricts scoring to requests of at most 65,536 input tokens, matching the approximate upper length in the representative deployment. Longer calls remain in the workload. Only first-call counts give one observation per eligible turn. Counts over all calls can repeat an affected turn and overrepresent long conversations.
