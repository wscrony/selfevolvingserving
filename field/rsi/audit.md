# What survives a change in timing or evaluation metric?

This is an **offline replay of frozen policy pairs on FreeInference**. It audits the independent, restricted admission and routing implementation in this repository. It cannot estimate the failure rate of the authors' live system. The gate follows the scoring principle in [Lan et al., RSI-Scale, §§4.1 and 5.2, Eq. 1](https://arxiv.org/pdf/2612.40527v1). The job splits, scheduling rules, timing model, windows, deadlines and additional controls are ours.

Of 133 complete 64-program blocks, 79 had eligible calibration results and 65 promoted a candidate over a seed. The remaining 54 had no eligible validation results and 14 retained the seed. Unless specified otherwise, each check below conditions on the original 65 promotions, holding the candidate, baseline seed, fixed reference and budget constant for that comparison. No test program is used to select a new policy.

## Were the calibration results actually available?

Sorting by recorded start time separates jobs by identity but does not ensure every calibration record was complete before testing began. In **54 of 65 blocks**, at least one next-block program started before the last calibration completion. This affected **896 of 2,080** original test starts. The original comparison is useful for offline transfer. It is not a prospective deployment timeline.

For each original group of 32 calibration jobs we reconstructed the last completion from observed start time, recorded API durations and between-call gaps, using millisecond arithmetic. The delayed test takes the first 32 programs starting strictly after that cutoff. All 65 blocks had sufficient later data. The cutoff assumes zero time for search, validation and installation, which is optimistic. Delayed test blocks can overlap, giving 2,080 evaluations of 2,069 distinct jobs. A second check greedily retains only blocks whose entire calibration and test interval starts after the last retained test completion in that month.

| Held-out start rule | Blocks | Lower T90 rate | Mean T90 rate change | Mean full-drain rate change | Mean JCT change | >2× time | <½ time | Newly late | Rescued |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original next 32, simultaneous | 65 | 18 | +12.91% | +1.21% | −13.23% | 315 | 699 | 122 | 162 |
| After cutoff, simultaneous | 65 | 17 | +12.86% | +3.16% | −10.85% | 335 | 665 | 167 | 179 |
| Original next 32, recorded gaps | 65 | 14 | +5.96% | +0.70% | −8.51% | 211 | 438 | 52 | 60 |
| After cutoff, recorded gaps | 65 | 17 | +8.37% | +3.21% | −8.73% | 202 | 423 | 77 | 76 |
| Disjoint intervals after cutoff, simultaneous | 27 | 7 | +9.79% | +4.25% | −7.67% | 162 | 249 | 73 | 74 |

Each row uses 32 jobs per block. The changes are unweighted means of paired block percentages. T90 rate divides 90% of the output tokens by the time it takes to emit them. Full-drain rate includes the last token. Job completion time (JCT) includes admission wait, execution and between-call delays. A job becomes newly late when its JCT rises above the calibration reference's 90th-percentile JCT after meeting that budget under the seed. A rescued job crosses in the opposite direction. The threshold is an external test budget. No user deadline is recorded in the source data.

Under the delayed test with recorded start gaps, **202 of 2,080** evaluations take more than twice as long, while **423** take less than half the time. The missed-budget totals move from 224 to 225 because 77 jobs become newly late while 76 are rescued. The small net change hides which jobs are affected. These are modeled durations and paired cases, not independent observations of a production incident.

## Did the four validation shuffles exercise four schedules?

We recorded the admission order returned by each policy on each shuffle. The reference and seed each produced four distinct sequences in all 65 blocks. Of the winners, 60 favored short prompts, three favored long prompts, and two used arrival order. With all jobs waiting at time zero, sorting by length can undo the shuffle. In **62 blocks** all four permutations gave the winner a single admission sequence. One block gave two, and two blocks gave four. The counts for distinct candidate throughput values were identical. Reference throughputs still varied, so the four candidate-to-reference ratios need not be equal.

We then released the same four permutations in **four waves of eight**, at 0%, 1%, 2% and 3% of the unshuffled reference duration. All waves start before the 5% warm-up cutoff. This is an artificial arrival sensitivity test. The winner now saw four distinct admission sequences in every block. One block failed eligibility. Of the remaining 64, 59 passed both score conditions and five did not. An independent check reindexed all 780 original policy/order cases at simultaneous starts and confirmed that relabeling alone left the rates and eligibility unchanged.

## What if the held-out metric matches validation?

The training criterion measures tokens emitted inside a common window. T90 and full-drain results answer different questions. To preserve the original criterion, this check computes a common 5–50% window from the unshuffled reference's drain duration on each evaluated group. The evaluation harness sets the window offline and never sends future lengths or timestamps to a scheduling policy. For four-order tests, use shuffle seeds 3–6 on calibration and 7–10 on held-out groups. The single-order check uses the unshuffled job list.

Every policy must have positive throughput, span the window, and maintain at least two waiting calls throughout it. This model counts a waiting agent's first call and calls queued at either replica. A block is eligible only if reference, seed and candidate all meet those criteria on every requested order. Rates are normalized against the fixed reference. A policy's score is its minimum ratio if any ratio is below one, otherwise the geometric mean. A frozen candidate passes if every ratio is at least one and its score strictly exceeds the frozen seed's score.

| Jobs and arrival schedule | Blocks | Eligible | Below reference on any order | Lower score than seed | Pass both |
|---|---:|---:|---:|---:|---:|
| Calibration, original four shuffles | 65 | 65 | 0 | 0 | 65 |
| Calibration, four shuffled waves | 65 | 64 | 4 | 5 | 59 |
| Original test, one order | 65 | 33 | 9 | 10 | 23 |
| Original test, four shuffles | 65 | 32 | 13 | 12 | 19 |
| Original test, four shuffled waves | 65 | 30 | 4 | 4 | 25 |
| After cutoff, one order | 65 | 36 | 7 | 9 | 27 |
| After cutoff, four shuffles | 65 | 37 | 10 | 10 | 26 |
| After cutoff, four shuffled waves | 65 | 34 | 5 | 4 | 29 |
| Disjoint intervals after cutoff, four shuffled waves | 27 | 12 | 2 | 1 | 10 |

The final three columns count eligible blocks only. The two regression columns can overlap and ties do not strictly improve the seed. Groups passing eligibility change with the schedule. A failed eligibility check supplies no evidence about which policy is faster. In particular, in the combined delayed four-wave test **31 blocks are unscored, five fail one or both score conditions and 29 pass**. The 18 original test blocks with lower T90 rate cannot be read as 18 violations of the validation criterion.

## Reproduction

After preparing the traces and running `python field/rsi/rolling.py`, run `python -B field/rsi/audit.py`. The audit checks original scores against the saved validation ratios and verifies the original paired outcome counts. [audit.json](audit.json) contains aggregate and per-block results and SHA-256 digests for the three input files. In each gate record, arrays list reference, seed and candidate in that order. Ineligible rows omit outcome fields. All windows use the scheduling model in [engine.py](engine.py). These post-selection checks neither retrain the winner nor reproduce the full RSI-Scale stack.
