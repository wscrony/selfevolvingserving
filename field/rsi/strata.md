# Which jobs waited longer in the burst replay?

Of the jobs with the longest initial prompts, **131 out of 520 (25.2%)** took more than twice their time under the seed policy. Among those with the shortest prompts, **12 out of 520 (2.3%)** did. The overall gap was 22.9 percentage points. The pattern appeared in both July (54 versus 7 of 224 per quarter) and August (77 versus 5 of 296). These are results from [our restricted CPU implementation](README.md).

We used the 65 FreeInference groups that changed policy. All 32 test jobs in each group arrived together. We sorted each group by the input length of its first call and split it into four sets of eight. We break ties by job index. No tie crossed a boundary. Each row covers 520 jobs across all groups. A long initial prompt need not imply many future calls.

| Within-group prompt rank | Over 2× seed time | Under half seed time | Over 2× with FIFO restored | Misses, seed → selected | Newly late / rescued |
|---|---:|---:|---:|---:|---:|
| 1–8, shortest | 12 | 383 | 23 | 105 → 50 | 11 / 66 |
| 9–16 | 58 | 231 | 15 | 91 → 40 | 4 / 55 |
| 17–24 | 114 | 73 | 16 | 86 → 93 | 34 / 27 |
| 25–32, longest | 131 | 12 | 13 | 131 → 190 | 73 / 14 |
| **All 2,080** | **315** | **699** | **67** | **413 → 373** | **122 / 162** |

The first model call started later in all 315 cases that more than doubled. Restoring first-in, first-out (FIFO) admission while retaining the selected placement and concurrency rules removed 282 of those cases and created 34 others. For the longest prompts, 119 of 131 fell back below or at the 2× threshold and one newly crossed it. The same change gave up many speedups for the shortest prompts. The [validation audit](audit.md) found that 60 of the 65 selected rules preferred shorter prompts.

The missed-budget counts use the reference policy's calibration 90th percentile in each group. These experimental budgets and modeled completion times describe this simultaneous-arrival stress test. The analysis does not measure customer service violations. Prompt length also correlates with other job properties, so the FIFO intervention tests the ordering decision as a whole.

In 48 of 65 groups the longest quarter had more severe slowdowns than the shortest. Thirteen tied and four showed the reverse. Resampling 65 whole groups with replacement 10,000 times gives a descriptive central 95% interval of 16.7 to 29.0 percentage points for the gap. With FIFO restored, the gap is −1.9 points and the interval spans −4.4 to +0.4. No test position repeats between groups, though the same user or session may contribute multiple turns. Groups close in time may also be correlated. This is an exploratory breakdown after policy selection.

Run `python field/rsi/strata.py` from the project root. It reads [the paired jobs](tasks.csv) and regenerates [strata.json](strata.json) with per-month outcomes and matching checks.
