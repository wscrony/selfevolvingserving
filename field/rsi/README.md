# When does a throughput improvement transfer?

We implemented the co-located admission, placement, multi-order scoring and policy switch mechanisms described by [Lan et al. §§4.1 and 5.2](https://arxiv.org/pdf/2612.40527v1). These tests isolate **policy selection and transfer**. Our candidate generator is a finite grammar of executable rules. We found no public complete RSI-Scale repository to run. We did not reproduce the LLM writer, the authors' calibration, multi-island search, prefill/decode role changes, production rollback controller, continuous batching or the original deployment.

## Reading the numbers

Each FreeInference job is one multi-call user turn. The primary comparison is a **batch arrival stress test**. There are 8,559 jobs from six days. In each month we sort by start time, take disjoint groups of 64, and leave a tail of 47 in August. Each group uses the first 32 to search and validate, then measures the next 32. Identities differ at the turn level. Adjacent turns may come from one user or session. We keep such dependence in mind when interpreting uncertainty. The [audit](audit.md) adds a cutoff at the last observed calibration completion, a stricter disjoint interval check, and a test with staggered arrivals.

Of 133 complete groups, 54 lacked a valid scoring window, 14 retained a seed and **65 changed policy**. The primary analysis conditions on these 65 changes. Across the 2,080 test jobs in these groups, we replayed 31,893 calls per policy.

| Question | Result | Interpretation |
|---|---|---|
| How much did throughput change? | +12.91% through 90% of output, +1.21% through the last completion | Mean of 65 paired relative changes. The 95% bootstrap ranges are +8.01 to +17.98% and −1.56 to +3.77% respectively. |
| Was the change reliable? | 18 of 65 groups had lower throughput through 90%, 33 had lower full throughput | The test with the original kind of scoring window is [separate](audit.md). |
| Did tasks finish faster? | Mean completion time fell 13.23%. 315 took over twice as long, 699 took less than half as long. | The fastest and slowest changes can cancel in the mean. |
| Were fewer jobs late? | 413 became 373. 122 were newly late, 162 rescued. | The 5.87% newly late share has a descriptive block-bootstrap range of 3.89–8.08%. The net change of −1.92 points has a range of −4.42 to +0.48. |
| Could both throughput and misses increase? | 11 of 65 groups | This is a transfer result under an external service requirement. These traces contain no customer deadlines. |

The bootstrap resamples whole 32-job test groups with replacement 2,000 times. Time-correlated blocks need not be independent. These ranges describe sensitivity inside the selected trace, without any claim about the population of customers. **None of these percentages estimates production failure frequency.**

## One job, three schedules

In July group 11, job 5 started with 445,822 input tokens and took 22 calls, producing 2,754 output tokens. A limit of eight active jobs was held constant. The seed used arrival order and hybrid cache-aware placement. The candidate favored shorter prompts and the shortest queue. In the recorded traces a protected prefix is identified using matching block hashes. The service model is deliberately simple, so use relative effects rather than absolute seconds to reason about this case.

| Replay | First service (s) | Finish (s) | Experimental budget 8,084.23 s |
|---|---:|---:|---|
| Seed | 38.49 | 6,315.70 | Met |
| Candidate | 3,852.52 | 9,202.16 | Missed |
| Restore FIFO alone | — | 6,315.70 | Met |
| Candidate under original arrival gaps | 70.37 | 4,340.61 | Met |

The burst queues a large first prompt behind many short ones. **118 of the 122 newly late jobs started later under the chosen policy.** Restoring FIFO makes 103 of those 122 timely again, while other jobs can newly miss. With the same arrivals and routing settings, restoring FIFO brings the total number taking over twice as long down to 67, and the throughput gain through 90% down to 5.12%. Adding a check against increases in mean validation misses reduces the new-miss count to 79 while retaining a 12.09% mean gain. This exploratory guard uses no test outcomes. The selected rule still has no guarantee on new work.

## Implementation

- Each worker takes one model call at a time. The default has two workers. Service seconds are 0.02 plus uncached input tokens divided by 4,000 plus output tokens divided by 80. We charge the recorded gap before releasing the next dependent call. These constants are scenarios, not fits to the GPU test. Each worker parks up to 128,000 tokens of inactive state under least-recently-used eviction. The active call is outside this budget. Even a completed session can leave stale blocks until eviction. A separate check drops them. A context too large to park cannot be reused. The replay never exposes future outputs, gaps or later calls to the decision functions.
- Baselines include a 12-active FIFO shortest-queue reference, a 6-active sticky placement and an 8-active hybrid. The generator expands order, placement, soft queue threshold and admission limit. Diagnostics on earlier migrations and evictions determine which families enter. A soft threshold falls back to all workers when full. Our simplified emitter spreads each call's output uniformly across its decode interval.
- Search uses two shuffled orders and scores the window from 5% to 30% of the fixed, unshuffled reference makespan. Validation tests up to six finalists plus the three seeds on four other shuffles, using 5% to 50%. The identical window applies to all candidates on a block. Eligibility requires a positive rate and at least two ready calls waiting throughout. This counts eligible first calls held at admission plus per-worker queued calls. All calls must complete once in dependency order. Invalid reference windows receive no score.
- We normalize the rate against the fixed reference on each order. The score is the minimum ratio when any ratio is below one, otherwise the geometric mean. A change needs every ratio at least one and a strict improvement in aggregate score over the best eligible seed. The selected code and seed are frozen before the next block. For serialized deployment sensitivity we also apply a policy switch at the first decision after a quarter of the calibration reference duration in [the separate first-batch study](runs.csv).
- The 90% metric is useful output up to 90% divided by the time to reach that amount, including startup. Full throughput divides total output by last completion. They follow the workload accounting in §6.1 and a drain-inclusive extension. The promotion score in §5.2 instead measures steady-state throughput. These three metrics can disagree.
- Experimental time budgets are fixed before testing, by taking the 50th, 75th, 90th or 95th percentile of the original reference calibration completion times. We use the 90th by default. Correctness is held fixed in replay. The paper's goal is offline synthesis, so per-job deadlines are our question. An eventual completion can be late without constituting starvation.
- Alternate timings with four independent streams are concurrency sensitivity only, without measured cross-stream contention. Fixed API durations include original upstream waiting and ignore caching changes. The additional single-calibration experiment in [runs.csv](runs.csv) conditions every later batch on the same first 32 jobs. Do not pool it with rolling results.

## Reproduce

After preparing the [input projection](../prepare.py), run the following from the repository root.

```sh
python field/rsi/test_engine.py
python field/rsi/run.py
python field/rsi/rolling.py
python field/rsi/effects.py
python field/rsi/audit.py
```

[Decisions](decisions.json) · [Per-block outcomes](pairs.csv) · [Ineligible blocks](ineligible.csv) · [Per-task outcomes](tasks.csv) · [Timing and score controls](audit.md) · [GPU test](../gpu)

## Which jobs and which controls matter?

The [input-length breakdown](strata.md) ranks the first prompt inside each group. One quarter of long-input jobs took more than twice as long, compared with 2.3% of the shortest quarter. The [five reversals](reversals.md) use a later cohort and the same scoring rule for calibration and test. They include every eligible failure under the four-wave protocol, with controls for concurrency, routing and order. The timing and first-prompt analyses use distinct subsets. Rebuild them with `python field/rsi/strata.py` and `python field/rsi/reversals.py`.

## Does switching back undo harm?

[The rollback experiment](rollback.md) replays a coordinated switch with session continuity after 5% of calibration duration. Even a parallel baseline cannot identify every per-job regression by checking total cumulative output. [trajectory.py](trajectory.py) regenerates [every event in the July plot](trajectory.json) from the saved decisions and raw projection. The alarm is an explicit diagnostic we added.
