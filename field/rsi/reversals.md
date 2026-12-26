# Why did five policies fail the same scoring test?

The [timing audit](audit.md) uses later jobs, all starting after the calibration calls finish. We release each group of 32 in four waves and evaluate four shuffled orders. Of the 65 frozen changes, 31 had no valid comparison window. Another 29 passed both checks and five failed. The table lists **all five**, including one where performance still exceeded the seed. Each rate is measured during the 5–50% window relative to the fixed reference on the same order. A score uses the lowest ratio if any is below one, and otherwise the geometric mean. We require no loss to the reference and a higher score than the starting policy.

| FreeInference group | Validation score vs. seed | Later score vs. seed | Worst order vs. reference | What changed under controls |
|---|---:|---:|---:|---|
| July 0 | +10.26% | +5.08% | −7.17% | Keeping the four-job limit but restoring previous-server preference passes. |
| July 2 | +11.72% | −6.61% | −18.96% | The six-job limit with short prompts first and shortest-queue routing lifts the score above the seed but still misses the reference. |
| August 5 | +18.63% | −2.82% | −2.82% | Selecting the shortest queue instead of the hybrid rule passes with four active jobs. |
| August 34 | +30.61% | −14.85% | −14.85% | Restoring 12 active jobs cuts the score loss to 7.67%. A different order now gives the minimum. |
| August 73 | +43.78% | −8.85% | −8.85% | Restoring 12 active jobs cuts the score loss to 3.97%. Changing routing alone leaves an even larger loss of 9.11%. |

**August 34, fourth order.** The seed and fixed reference both take jobs in arrival order, allow 12 active jobs and choose the shortest queue. The selected rule allows only four active jobs, takes short prompts first and prefers the previous server. In the scoring window, input processing rises from 82.87% to 85.19% of worker time. Idle time is only 0.22% under the new rule. The remaining 14.59% goes to decoding, down from 17.13%. At 80 tokens per second per worker in this model, output falls from 27.41 to 23.34 tokens/s. Restoring only the active-job limit to 12 gives 29.81 tokens/s on order four. On order three this same change still loses 7.67%. A single order would give a misleading impression of the repair.

The prompt mix and the timing of calls in the measurement window can change even when worker utilization stays high. These controlled changes diagnose the recorded failures after the fact. They were never used for selecting the original policy. We do not infer a universally better concurrency limit. Only 12 of 27 fully disjoint intervals retain a valid window in the stricter check. Of those, ten pass and two fail.

Run `python field/rsi/reversals.py` after the audit. [Saved arrays](reversals.json) cover every distinct combination of the seed and candidate order, placement and concurrency. The diagnostic asserts that the original worst ratio and score match the saved audit. It also verifies that measured decode share times modeled decode capacity equals the observed window rate. Controls without a valid window receive no score.
