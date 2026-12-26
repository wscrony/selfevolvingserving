# Can a throughput alarm protect every job?

**One job took 6.86 times as long even though total output never fell behind.** This is a controlled CPU replay using recorded FreeInference requests. It tests a specific cumulative-output alarm that we designed. It cannot estimate how frequently a deployed RSI-Scale cluster violates a customer deadline.

## One run where checking more frequently cannot help

July group 7 uses the first 32 jobs starting strictly after the last calibration job completes. All 32 are released together in replay. At 231.05 modeled seconds the policy changes from six active jobs in arrival order with previous-server preference to four active jobs with short inputs first and cache-tier routing. Job 6 has an initial input of 292,967 tokens and makes three calls. Both job and group IDs start at zero.

| Replay | Job 6 starts (s) | Job 6 finishes (s) | Budget of 3,808.36 s | Full throughput vs. seed |
|---|---:|---:|---|---:|
| Unchanged seed | 336.26 | 697.38 | Met | Baseline |
| Selected policy | 4,391.83 | 4,782.58 | Missed | +2.05% |
| Change only admission back to arrival order | 554.31 | 863.31 | Met | +7.35% |

At 697.38 s the seed has emitted 6,888 tokens and completed job 6. The changed policy has emitted 12,559 tokens without starting job 6. The new policy gives other jobs a head start. Restoring arrival order in a separate control keeps the new four-job limit and cache-tier routing. It substantially reduces the wait. This control uses hindsight and was excluded from policy selection.

Across the group, misses fall from 10 to 9. Five previously timely jobs now miss and six recover. Six jobs take over twice as long while six take less than half the seed time. An aggregate improvement can coexist with both kinds of change.

**Continuous check.** Let the lead at time t be cumulative output under the changed policy minus cumulative output under the seed. In our model each worker emits tokens at constant speed during decode and zero otherwise. The lead is continuous and linear between successive decode boundaries in either run. Its minimum is therefore attained at a boundary or at the switch. We tested the switch and all 1,066 distinct later boundaries, including final completion, with a tolerance of one millionth of a token. The minimum was zero. A monitor that triggers on any cumulative deficit would never trigger here, at any sampling frequency. A short rolling-window rate can still fall behind. This argument does not apply to every possible throughput monitor.

## How often does the alarm help?

[Lan et al., RSI-Scale, Figures 7 and 8](https://arxiv.org/pdf/2612.40527v1#page=9) describe runtime switching, continuity, fault handling and throughput-triggered reversion. We follow the continuity rule in the [two-worker service model](README.md). Already assigned calls keep their placements, in-flight requests finish, and each active session stays on its last server on its first new dispatch after each change. Waiting jobs then follow the active admission rule. A lower concurrency cap does not preempt active jobs.

Our alarm has access to an ideal second execution of the unchanged seed on the same jobs. Let T be the **calibration** reference duration. Switch after 5% of T. Every further 5% of T, compare cumulative output at that instant. Immediately revert on the first deficit, without detection or reconfiguration overhead. Reversion preserves actual queues, caches, in-flight work and service already delivered. It cannot undo elapsed time. The alarm receives only the two running totals, with no future work or final durations. Our checkpoint periods, cutoff and ideal seed comparison are experimental choices. We did not implement the paper’s fast admission controller, physical multi-router commit, fault detector or live guard configuration.

The [cutoff audit](audit.md) provides 65 frozen changes with 2,080 evaluations of 2,069 distinct jobs. These are post-cutoff bursts. The new policy takes over mid-run, so the severity counts differ from experiments applying it at time zero. Each job is compared with its own completion under the unchanged seed.

| Outcome | Seed | Change without alarm | Change with alarm |
|---|---:|---:|---:|
| Mean relative throughput through completion, by group | 0% | +2.45% | +1.48% |
| Mean relative change in mean completion time, by group | 0% | −4.23% | −2.67% |
| Median job time divided by seed time | 1.000 | 0.994 | 1.000 |
| More than twice as long | 0 | 112 | 70 |
| Less than half as long | 0 | 157 | 99 |
| Experimental budget misses | 451 | 440 | 455 |
| Newly late / rescued vs. seed | 0 / 0 | 140 / 151 | 83 / 79 |

Of 65 groups, 54 revert. Reversion prevents 44 of the 112 severe slowdowns, leaves 68 and creates two others. Of the resulting 70 severe cases, 41 occur in groups where full-run throughput equals or exceeds the seed. The 11 groups with no sampled alarm contain 24 severe cases. Checking every decode boundary finds shorter deficits in nine of those groups. **Two groups, July 7 and July 36, never trail in cumulative output.** Together they have ten severe slowdowns, 13 newly late jobs and ten rescues.

## Sensitivity

| Switch time as a fraction of T | Check interval | Reversions | Over twice without alarm | Over twice with alarm | In groups with no sampled alarm |
|---|---:|---:|---:|---:|---:|
| 5% | 1% | 60 | 112 | 42 | 18 |
| 5% | 5% | 54 | 112 | 70 | 24 |
| 5% | 10% | 47 | 112 | 77 | 28 |
| 1% | 5% | 50 | 157 | 105 | 42 |
| 10% | 5% | 55 | 79 | 43 | 17 |
| 25% | 5% | 54 | 29 | 6 | 2 |

The last row includes one group that finishes before switching. A later switch leaves less work exposed. In the 27 disjoint calibration and test intervals, 21 trigger the default alarm. Among 864 evaluations, severe slowdowns change from 53 to 46. We make no independence assumption across adjacent jobs. The budget is the calibration reference's 90th percentile, an added requirement for this study.

## Verification

Run `python -B field/rsi/rollback.py` after the [timing audit](audit.md). The independent event loop reuses policy functions and service times from [engine.py](engine.py). It checks the entire call-by-call trace and completion times against that engine for a seed-only run and a change at time zero. For each later change and each alarm it checks that all earlier call dispatches are identical to the uninterrupted path. It verifies that all jobs finish, no calls are lost, and both paths have identical cumulative output at the instant of reversion. [Results](rollback.json) include all main paired times as seed times with multipliers, the no-alarm groups’ checkpoint totals, continuous minima and detailed witnesses.
