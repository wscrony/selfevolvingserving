# SymbioSys under new tasks and new arrival patterns

We asked two separate questions. Does a workflow change that passes the quality check on 20 tasks preserve quality on new tasks? Does moving the placement decision from the start of a job to every turn help? Only the first experiment has independent grades. Only the second has queues.

**What we ran.** We used functions from [Du et al., SymbioSys](https://arxiv.org/html/2612.32668v2) at [author revision ac52af0](https://github.com/Yufan-Du/SymbioSys-LLM-Serving/tree/ac52af0dbf529a183fc4e09f297d0951a7cb6b5a). The Python harness checks the SHA-256 hashes of the source files before loading just the audited function definitions. Our scripts supply the candidates, workflow-level inputs and replay. The paper uses a teacher that edits workflows, a task-specific LLM composer, model pools and an executor. These were outside the runs. The full [author setup](https://github.com/Yufan-Du/SymbioSys-LLM-Serving#Getting-started) calls for eight GPUs plus access to a teacher for new applications. The measured outcomes below apply to the indicated decision components. They do not estimate production failure rates for the full system.

## A quality check on real agent runs

[Appendix A, Table A1](https://arxiv.org/html/2612.32668v2#A1) lists BrowseComp-Plus, HotpotQA, FanOutQA, HumanEval-Pro, BigCodeBench-Instruct, TravelPlanner, HLE and SciCode. None of the following evaluation suites appears in that list. The paired samples come from one collection of [graded RouterBench trajectories](https://huggingface.co/datasets/jerryyan/routerbench-trajectories/tree/af0a1c050e4af7341f2d7b99efe8515a4ca81df5/records). SWE-bench uses software repository issues. Airline and retail are two benchmark domains with simulated users. The times and cost estimates are the archive's individual observations. Different models, serving hosts and execution limits can all affect them. Changes in elapsed time cannot be attributed solely to scheduling.

### The first split

We used the paper's offline seed 20261014 for our first shuffle. The file lists and shuffling operation are our own. On 20 airline tasks, GLM-5.3-Flash solved 18 and Kimi K2.7 solved 17. A drop of one task passes the paper's 5 percentage point tolerance. The held-out grades answer three different questions.

| Evaluation | Reference | Alternative | Lost / gained | Change in solve rate, points | Mean recorded seconds |
|---|---:|---:|---:|---:|---:|
| Airline, next 30 tasks | 22 | 21 | 4 / 3 | −3.33 | 41.73 → 39.99 |
| Retail, same two agents on all 110 tasks | 90 | 74 | 23 / 7 | −14.55 | 40.83 → 37.68 |
| SWE-bench Verified, separate calibration, 91 test tasks | 68 | 61 | 15 / 8 | −7.69 | 1,366.35 → 822.00 |

The retail loss is 16 net solves because seven gains partially offset 23 regressions. Recorded aggregate cost on the same retail tasks rose from $1.29 to $8.25. A faster workflow can also cost more. The two airline experiments select the same agents despite a different available candidate set. **Transfer to retail is an additional stress test.** SymbioSys learns per application. In the separately calibrated retail run, the first split kept the original workflow. On Verified the calibration scores were 17 and 16 for Kimi K3 and DeepSeek V4 Flash, respectively.

[Paired resampling](paired.json) holds each selected pair fixed and resamples held-out tasks with replacement 10,000 times. Approximate 95% percentile intervals for alternative minus reference were [−20.00, +13.33] points on airline, [−24.55, −5.46] on retail transfer and [−18.68, +2.20] on Verified. This is conditional on the sampled pair. Tasks from one repository can be dependent. The intervals omit training, model sampling and workload uncertainty.

### How often did results change with the 20 tasks?

Each row uses 500 overlapping splits. A switch means the candidate passed the quality condition and the placement rule favored it. The table counts switches with a held-out quality loss strictly greater than 5 percentage points. Average quality change is over all switches, including wins. The 500 trials reuse the same runs. Treat these as sensitivity counts, never independent tests or probabilities for new users.

| Calibration → evaluation | Models | Test tasks per split | Switched / 500 | Loss >5 points / switched | Average solve-rate change, points | Slower / switched |
|---|---:|---:|---:|---:|---:|---:|
| SWE-bench Multilingual | 10 | 25 | 131 | 105 / 131 | −13.01 | 29 / 131 |
| SWE-bench Verified | 27 | 91 | 240 | 43 / 240 | +1.46 | 10 / 240 |
| Airline | 7 | 30 | 251 | 24 / 251 | +1.99 | 8 / 251 |
| Retail | 6 | 90 | 163 | 24 / 163 | +1.09 | 29 / 163 |
| Airline → retail | 6 | 110 | 225 | 117 / 225 | −4.93 | 6 / 225 |
| Retail → airline | 6 | 50 | 163 | 46 / 163 | −0.48 | 26 / 163 |

A one-task calibration difference gives a coarse estimate of the expected quality change. On Multilingual, tightening the acceptance condition to zero net loss reduced switches from 131 to 14 and observed breaches from 105 to zero. On airline, the same change increased the count of breaches from 24 to 30 by changing which candidate won. Candidate selection and heterogeneous task difficulty affect these results. A bad first split on Verified also coexists with a favorable average.

### How much can the 20-task check miss on one fixed pair?

For the Verified pair selected in the first split, pool the 20 calibration and 91 test grades. Kimi K3 solves 85 of 111 and DeepSeek V4 Flash solves 77 of 111. The gap is **−7.21 points**. If we fix these two workflows and draw a uniform 20-task subset without replacement from the 111, **51.23–51.55% of subsets pass the quality check**. At 40 and 60 examples, scaling the same tolerance, the bounds become 43.59–44.23% and 36.70–38.09%.

This is a retrospective diagnostic of one selected pair. It does not repeat model selection, check latency margins or estimate how often SymbioSys would deploy it. The [exact calculation](gate_bound.py) counts subsets by their lost, gained and unchanged solves, weighting by combinations. The test records have 15 losses and eight gains. The calibration totals allow 13–16 shared successes. The [reported range](gate_bound.json) spans every possible overlap, without requiring individual grade records. The range covers unknown overlap only.

### Reproduction and scope

1. Run `python field/sym/run.py`, `python field/sym/paired.py` and `python field/sym/gate_bound.py` from the repository root with Python 3.11+ and Internet access. Only the standard library is used. [Summary](summary.json) contains data hashes, exclusions, model names and selection counts. The graded study redistributes aggregates only. It makes no model API or GPU calls.
2. Group records by benchmark, task and model. Exclude infrastructure errors, missing timing, grading or usage data and SWE-bench Claude Code records to preserve the OpenHands harness. Keep the first valid record. Require joint coverage of at least 75% of available tasks and at least 35 source tasks, adding models in descending coverage order, with alphabetical ties. TBLite lacked two models with sufficient joint coverage. Terminal-Bench was omitted given the archive's training restriction. Filtering can bias the resulting cohorts toward more widely executed tasks.
3. Shuffle sorted task IDs with Python Random seeds 20261014 through 20261513. For each split, take 20 offline tasks. The reference has the most development solves, with lower development spending and then model name breaking ties. This substitutes a finite menu of whole recorded agent workflows for the teacher's search. It can favor lucky reference models. The remaining IDs are evaluated only after selection. The cross-domain controls use all target tasks. Task IDs, contents and future evaluation grades never enter the selection score.
4. Execute the authors' [quality_ok](https://github.com/Yufan-Du/SymbioSys-LLM-Serving/blob/ac52af0dbf529a183fc4e09f297d0951a7cb6b5a/symbiosys/stage2/stage2_common.py) binary branch and [capable](https://github.com/Yufan-Du/SymbioSys-LLM-Serving/blob/ac52af0dbf529a183fc4e09f297d0951a7cb6b5a/symbiosys/online/compose.py) on the offline pass differential. The script verifies all 441 possible pairs of counts. In the absence of a second measured congestion condition, capability uses idle information only. Each arm denotes a whole run. No intermediate response can be exchanged between agents.
5. Among eligible alternatives, take the lowest mean offline wall time. We apply [choose_step](https://github.com/Yufan-Du/SymbioSys-LLM-Serving/blob/ac52af0dbf529a183fc4e09f297d0951a7cb6b5a/symbiosys/online/model_choice.py) to two workflows as a **decision adapter**. One unit costs the observed mean offline wall time. The default 10% predicted saving threshold applies. In the original, this helper is used for composer placement. The paper's LLM makes the actual application plan and has additional checks. Our adapter tests whether a quality-passing alternative generalizes. It cannot determine which workflow that LLM would have generated or deployed.
6. In [summary.json](summary.json), `idle` is the primary condition. `mean_loss_pp` is reference minus alternative, opposite to the change displayed above. `strict` requires no loss, `busy` multiplies the reference prediction by two during selection only, and `larger` uses 40 tasks and a scaled tolerance on sufficiently large cohorts. None is a new GPU run. `first_breach` is selected after inspection for debugging. The table uses `first` instead.

## A separate test of when the placement decision is made

[plan.py](plan.py) replays the common trace projection after reserving the same leading jobs as the AgentServeSim test. Run `python field/sym/plan.py` after generating `field/traces.json`. [Results](plan.json) include the hash of the trace projection. The runs are independent of the graded data above.

- Two identical large-class replicas serve one non-preemptive call apiece in arrival order. Each keeps a 128,000-token least-recently-used session cache. Calls take 0.02 seconds plus uncached prompt tokens divided by 4,000 and output tokens divided by 80. The measured inter-span gaps elapse after the prior call finishes. Gaps may include unrelated waits. Reuse is credited only when the preceding step is still resident on that replica and only up to the trace's estimated prefix. No look-ahead is used for placement.
- We run the authors' [serving_state.build](https://github.com/Yufan-Du/SymbioSys-LLM-Serving/blob/ac52af0dbf529a183fc4e09f297d0951a7cb6b5a/symbiosys/stage2/serving_state.py) fallback for missing recent latency samples. It estimates slowdown from running plus waiting calls, with slope 0.037 for the large class. The two replicas have equal cost. Hence a common prediction of 512 output tokens cancels when comparing scores apart from rounding. The base replica wins by default unless its peer saves at least 10% in predicted latency.
- `once` chooses the replica on the initial call and retains it. `refresh` uses the same rule at every call, charging cache misses but no cost to reconsider a choice. `round` alternates placement at the start. Fixing a whole job to a replica is a stronger restriction than the paper's per-step workflow plan. The paper's serving layer may balance replicas within a pool. This experiment isolates placement timing under this restriction.
- `observed` preserves arrival times. `low` and `high` rescale the arrival span to nominal 65% and 120% offered work across two slots, using full available prefix credit. These rates describe offered work. Actual utilization varies. Five Poisson schedules change arrival shape. `no_cache` removes reuse and `fixed_wall` substitutes measured call durations at high load. Recorded durations may already contain queueing. Mean completion time includes inter-span gaps. Results are simulated seconds. Negative `delta_pct` means faster than `once`.

### Refreshing placement has a small average effect

Across 10 cohorts from three archives, we tested 10,740 jobs with 154,359 calls under 96 workload and timing conditions. Counts refer to the input once, before replay. FreeInference months and AgentTrace model variants share a source. The [public trace manifest](../cohorts.json) identifies the files. The first columns show changes in mean completion time when the same router runs on each step instead of the first. In the last two columns, we count individual jobs under nominal 120% load. All estimates depend on the simplified queue model. A 120% workload is a finite overload test. It has no steady-state latency interpretation.

| Cohort | Jobs | Calls | Original timing | 65% load | 120% load | >20% faster | >20% slower |
|---|---:|---:|---:|---:|---:|---:|---:|
| FreeInference-07 | 3,170 | 51,857 | -0.041% | -0.268% | -0.069% | 9 | 52 |
| FreeInference-08 | 5,329 | 87,242 | -0.266% | -0.169% | -0.171% | 52 | 47 |
| appworld | 299 | 5,885 | -1.429% | -0.056% | -0.358% | 2 | 1 |
| mbpp-0.6B | 470 | 833 | +0.654% | +0.126% | -0.120% | 79 | 106 |
| mbpp-1.7B | 468 | 1,690 | +0.009% | +2.486% | -0.264% | 59 | 86 |
| nl2bash-0.6B | 169 | 426 | -1.407% | -0.401% | -0.411% | 0 | 1 |
| nl2bash-1.7B | 169 | 708 | +0.000% | +8.563% | +2.909% | 22 | 37 |
| tau2_airline | 166 | 1,219 | -1.663% | +0.658% | -2.002% | 10 | 16 |
| tau2_retail | 432 | 3,807 | -1.660% | -0.474% | -0.479% | 0 | 0 |
| tau2_telecom | 68 | 692 | -0.626% | -2.506% | -1.017% | 1 | 3 |

The original arrival clocks give changes between −1.663% and +0.654%. Refreshing is rarely decisive for the mean in this setting. At high load, the July FreeInference cohort improves by only 0.069% on average, while 52 jobs slow by more than 20% and nine speed up by that amount.

For NL2Bash 1.7B at 65% offered load, refreshing made 47 migrations. Mean service stayed at 60.464 seconds and identical prefix credit was used. Queue time rose from 392.150 to 430.972 seconds, accounting for the 8.563% increase in mean completion time. The direction reverses on four of five Poisson schedules tested at 120% compared to the same high-load trace shape. The observed schedule itself showed zero difference. These results weaken a general claim that stale plans are a dominant bottleneck.

The short model and month labels group variations of the same workload. Inter-step gaps for AgentTrace use the recorded tool spans, while the other archives use time between calls. The original timing column still uses modeled service. It is not an end-to-end replay of the original servers.

Run `python field/sym/test_sym.py` for deterministic checks of the placement and quality adapters, cache accounting and threshold boundaries.
