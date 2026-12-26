# Where can a serving decision go wrong?

An **Observed** entry reports a result under the conditions described. **Scope** identifies what the comparison can establish. A **Hypothesis** is a possible failure that needs a test. The last column proposes a way to check each claim. The same issue may affect several systems.

**Observed** 28 · **Scope** 37 · **Hypothesis** 32

[Watch the lecture](https://selfserving.streamlit.app/) · [Evidence and sources](evidence.md) · [Transcript](transcript.md)

## Find a method

[CARTA](#method-1) · [Murakkab](#method-2) · [SymbioSys](#method-3) · [AgentServeSim](#method-4) · [ShadowSched](#method-5) · [RSI-Scale](#method-6) · [SKILL-DISCO](#method-7) · [Agent workloads](#method-8) · [Mosaic](#method-9) · [OasisKV](#method-10) · [EvoRoute](#method-11) · [SHADOWPREFILL](#method-12) · [Tandem](#method-13) · [Unified AI Gateway](#method-14) · [Open questions](#method-15) · [Relay](#method-16) · [NetGenie](#method-17) · [LUMINA](#method-18) · [OptiFlow](#method-19) · [Tutel](#method-20) · [SuperBench](#method-21) · [ClickNP](#method-22) · [KV-Direct](#method-23) · [NetKernel](#method-24) · [SmartSwitch](#method-25) · [Forerunner](#method-26) · [EpiCoder](#method-27) · [Relay R14](#method-28)

<a id="method-1"></a>

## CARTA

Slides [09](evidence.md#slide-9), [10](evidence.md#slide-10), [11](evidence.md#slide-11), [12](evidence.md#slide-12), [13](evidence.md#slide-13)

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Observed | Quality loss remains plausible | In §5.5, 68.6% of 70 held-out branches were solved with compaction versus 72.9% without. The 95% interval for the difference spans −13.0 to +3.6 percentage points. | Set the acceptable loss in advance and run a paired noninferiority test by task. |
| Observed | Cache capacity changes the gain | In §5.2 the 9B model gained 24% throughput over Concur on the same engine with a 10.9 GiB cache, but only 3% with 23.6 GiB. | Replay identical arrivals and problems at each capacity. Count solved tasks and GPU hours. |
| Observed | Recomputation on return | Across two seeds in Table 2, throughput rose from 4.51 to 5.78 requests/s. Returns with less than 5% of the prompt cached also rose from 0% to 5.7%. | Report the 99th percentile of latency after tool return and deadline misses by cache status. |
| Observed | Isolating eviction order | In the timing model of Appendix E.3, changing only the eviction order gained 1.6% over least recently used (LRU) eviction under default conditions. Ranking by savings alone sometimes won with long tool waits. | Compare all three orders on GPUs with a common engine, compaction rule and admission policy. |
| Observed | Extra tool calls | The 27B experiment in Table 12 reported 4.7 more repeat calls per 100 tool calls than without compaction. The 95% interval was +2.9 to +6.6. | Include repeat lookup time and fees alongside context savings. Compare cost per successful task. |
| Scope | Separate speed and quality tests | Sections 5.2–5.5 fixed subsequent requests during throughput replay. The quality test masked results at sampled points rather than at the actual loss of cached keys and values (KV). | Regenerate tool calls from the masked context and measure timely success in the same run. |
| Scope | Shared blocks can prevent edits | Sections 3.3 and 7 describe how another branch that shares a result can delay masking. The predicted saving may never become free space. | Vary the number of branches sharing a prefix. Compare reserved and available memory just before admission. |
| Scope | Coarse tool timestamps | Appendix A records 53% of tool durations as zero seconds. This obscures the order of eviction and reuse during short waits. | Capture a millisecond trace, round a copy to seconds and compare both replays. |
| Hypothesis | Rarely requested evidence | One old tool result might hold the only line needed to answer correctly. Masking it can change the answer even if the agent rarely looks it up again. | Label outputs that contain unique evidence. Track repeat lookups and final errors together. |

<a id="method-2"></a>

## Murakkab

Slides [14](evidence.md#slide-14), [15](evidence.md#slide-15), [16](evidence.md#slide-16)

[Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Observed | Different tools create different bottlenecks | Moving OmDet and Whisper to the CPU reduces demand to four GPUs but misses 30 s. Moving only Whisper meets the target with five GPUs (§4.6, Figure 12). | Vary CPU load and trace each tool’s wait and the workflow’s longest dependent path. |
| Observed | Which baseline isolates sharing? | Separate optimization needs 1,164 GPUs and joint optimization 912 (§4.3, Table 2). Using LangGraph at 2,568 GPUs as the baseline also credits gains from separate optimization. | Toggle resource sharing alone while matching latency, quality and autoscaling. |
| Scope | Mapping arrival traces | Section 4.3 maps Azure chat arrival times to video queries and coding arrivals to code generation. | Compare real video durations and arrival times with a shuffled version of the same trace. |
| Scope | Slow instance startup | Section 4.7 assumes 20 minutes to start an instance. Autoscaling and early replanning can occur between the default hourly planning runs. | Vary startup time and burst duration independently. Include standby GPU costs. |
| Scope | Transfer within one domain | Math-500 and MathEval in §4.8 both cover mathematics. A performance profile may change when tools run differently. | Apply the math profile to retrieval and coding workflows. Compare errors before and after profiling again. |
| Scope | Session-specific cache value | Section 3.3 plans workflows against service targets. It does not directly choose which idle session keeps its KV at an arrival. | Hold the plan and autoscaling fixed. Add only retention decisions based on expected return time. |
| Hypothesis | Average quality masks hard tasks | With 95 easy tasks out of 100, a system can achieve 95% accuracy while missing all five difficult tasks. | Compare GPU requirements under an average target and separate minimum targets by difficulty. |
| Hypothesis | Coincident peaks | If several workflows receive long prompts together, queues may grow simultaneously on GPUs that usually share spare capacity. | Keep request counts constant. Align or stagger peaks and compare deadline attainment. |

<a id="method-3"></a>

## SymbioSys

Slides [17](evidence.md#slide-17), [18](evidence.md#slide-18), [19](evidence.md#slide-19), [20](evidence.md#slide-20)

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Observed | Benefit of changing the workflow | Under medium load in Table 4, adjusting models and reasoning effort yielded 63% quality in 33 s on average. Allowing all changes yielded 66% in 34 s. | Compare time at equal quality and quality at equal time. |
| Observed | Planning delay | Under medium load in Table A6, plan generation itself took 2.3 s on average and 5.8 s at the 95th percentile. These times are already included in completion time. | For short queries, compare retrieving a stored plan with generating one each time. |
| Observed | Recovering the cost of learning | Table 2 reports 14,262 local calls and 164 teacher calls for six applications. The $42.30 figure excludes local execution. | Add local GPU time and retraining expenses. Divide by savings per task to find the break-even workload. |
| Scope | Mixed quality metrics | The 66.1% score in Table A9 averages different metrics, including success rate and F1, across six benchmarks. | Report each benchmark score and the number of verified successes before the deadline. |
| Scope | Timeout accounting | Table A9 assigns zero quality and 900 s completion time to tasks unfinished after 900 s. | Separate timeout rates from quality on finished tasks. Check rankings at several time limits. |
| Scope | Average quality constraint | Sections 3.3–3.5 limit losses relative to the mean over 20 training tasks per application. This provides no guarantee for each new request. | Measure how often losses exceed the margin by difficulty and held-out task type. |
| Hypothesis | Delayed load observations | Two servers can share a 60-second average while one becomes overloaded and the other recovers. | With identical models and learning budgets, add recent load trends and mid-run replanning one at a time. |
| Hypothesis | Losses for other sessions | Two servers with equal input lengths and load may differ because one retains a long prefix for an agent about to return. | Add only the cost of evicting returning sessions. Report timely successes for new and existing work separately. |

<a id="method-4"></a>

## AgentServeSim

Slides [21](evidence.md#slide-21), [22](evidence.md#slide-22), [23](evidence.md#slide-23), [24](evidence.md#slide-24), [25](evidence.md#slide-25)

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Fixed work after a call | Section 3 recomputes the next arrival from the completion time plus the tool gap. It reads that gap and input and output lengths from the trace. | Execute tools after switching models. Check whether next-call length and step count stay the same. |
| Scope | Server selection remains untested | All 20 comparisons with live hardware in §5.1 and Figure 2 used one instance. They did not test cache losses when moving between replicas. | Swap cached prefixes between two servers. Compare routing outcomes on identical inputs. |
| Observed | Narrow gaps between policies | In §5.3, Table 2, the search for a retention rule cut simulated mean job time 0.5%. In Appendix F, 40 of 48 candidates fell within a 0.5% band. | Alternate leading candidates and the baseline on the same GPU. Estimate paired confidence intervals and rank reversal rates. |
| Observed | Ordering interacts with retention | Pressure-aware protection with first-come, first-served scheduling took 0.4% longer than LRU. Paired with least attained service first (PLAS), it took 5.0% less time than LRU with arrival order (Table 1). | Give each of the four combinations of scheduling and retention an equal search budget. |
| Observed | Errors on individual jobs | On RTX, error in mean completion time reached 5.2%, while mean absolute percentage error across individual programs reached 11.2% (§5.1 and Appendix B). | For near-deadline jobs, cross-tabulate simulated and actual deadline outcomes. |
| Observed | Policy search time | One evaluation took a median 19 minutes on one CPU core (§5.3). Each of two policy dimensions received 50 iterations. | Match total CPU time and parallelism. Compare the best solution found so far with simple parameter search. |
| Scope | Protection and residence | Listing 4 in Appendix F reads a protection flag. KV may remain in memory after expiry when no other request needs space. | Distinguish expired entries from evicted ones. Log queue priority and recomputation for each group. |
| Hypothesis | Contention between tools | A new policy can start many CPU-intensive tools together, invalidating the short tool gaps in the old trace. | Compare fixed-gap replay with actual tool execution at the same CPU core count. |

<a id="method-5"></a>

## ShadowSched

Slides [26](evidence.md#slide-26), [27](evidence.md#slide-27), [28](evidence.md#slide-28)

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Observed | Errors during bursts | In §6.3, Figure 21, error during a demand spike reached 48% even after accounting for 5–17% failed cache writes. | Check queue length and time to first token separately during normal traffic, saturation and recovery. |
| Observed | Generated code tested in simulation | Figure 20 in §6.2 reports another 8% drop in simulated mean delay and 13% at the 95th percentile against the tuned policy. The deployed policy was different. | Run a small live comparison of the tuned policy and generated code with matched traffic. Report mean and 95th percentile. |
| Scope | Live evidence for one candidate | The 13% mean and 27% 90th-percentile improvements in Figure 17 came from one candidate chosen from 212 settings on Qwen-Plus short. | Test multiple close candidates on other models and periods to estimate how often selection fails. |
| Scope | An average error threshold | Section 4 checks percentage errors in five-minute mean time to first token over six hours. It places no direct bound on short spikes in tail latency. | Test additional thresholds for one-minute p99 latency and deadline misses on long inputs. |
| Scope | Human deployment decisions | Section 4 and Figure 8 describe recommendations to engineers. Fully automated deployment and recovery remain unverified. | Log time from recommendation to rollout, reasons for deferral and recovery time. |
| Scope | Model changes | Section 2 focuses on server selection within a cluster. Observing another model’s answers and tool path needs a separate design. | Distinguish replica moves from model switches. Measure tool calls and final correctness. |
| Hypothesis | Current fit and candidate ranking | A perfect 100 ms prediction for the current policy can still give the wrong ordering if the candidate is predicted at 95 ms and takes 105 ms. | Report errors in the baseline and in each candidate difference separately. Measure close calls on hardware. |
| Hypothesis | Fixed arrivals | Users may retry or cancel when an answer is late. Duplicating the same request stream removes this change in subsequent arrivals. | Compare fixed-arrival replay with a workload where reply times affect future requests. |

<a id="method-6"></a>

## RSI-Scale

Slides [29](evidence.md#slide-29), [30](evidence.md#slide-30), [31](evidence.md#slide-31), [32](evidence.md#slide-32)

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Observed | Early baseline termination | ThunderAgent stopped at 674 s (§6.6, Table 4). Against llm-d, which completed the same 15-minute interval, the throughput gain was 31.5%. | Compare throughput over the shared interval and report availability and failure rates over the full period. |
| Observed | Role-switch costs can reverse rankings | At a simulated switch cost of 2 s, throughput was 854.4 tokens/s versus 862.0 for Evolving Infra (§6.3, Table 2). | Measure role-switch duration and KV migration costs on hardware. Find the break-even switch frequency. |
| Observed | Time to find a policy | Initial search took 18–25 minutes and incremental updates took a median 12–40 s (§6.5). The millisecond code switch accounts for only part of that work. | Track cumulative costs from a workload change until gains recover search expenses. |
| Scope | Throughput and correct answers | Section 6.6 counts output tokens from calls that finish without truncation. Longer replies can also raise this metric. | For identical inputs, count tasks passing final verification and report deadline attainment per user. |
| Scope | Changes to the call path | Section 4.1 preserves call dependencies and token lengths. It cannot capture extra searches or retries caused by a model change. | Execute the first changed model call and use its actual output to rerun later branches. |
| Scope | Contribution of code changes | The 11% gain over parameter tuning in Appendix A, Figure 19, used eight nodes with ample cache. Table 4 used 64 nodes. | Compare parameter tuning and code changes on the same 64 nodes with equal search budgets. |
| Scope | Cluster and control boundaries | Section 7.2 covers fixed-size homogeneous clusters. Policies do not directly change engine-level KV replacement or kernels. | Isolate engine policies on mixed GPUs and while adding or removing replicas. |
| Hypothesis | Starvation of long tasks | Under cache pressure, admitting only short inputs may increase throughput while long requests wait indefinitely. | Keep a fixed share of long requests. Measure maximum waits and rejection rates with and without an age-based priority term. |

<a id="method-7"></a>

## SKILL-DISCO

Slides [33](evidence.md#slide-33), [34](evidence.md#slide-34)

[Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Reuse on the same sites | The first 406 WebArena tasks supplied skills and the remaining 406 served for evaluation. This split cannot establish whether the same procedure works after a site redesign. | Repeat the same tasks before and after a redesign. Measure success before creating any new skills. |
| Hypothesis | A familiar button with a new effect | A button can keep its Submit label while a new review step prevents the click from saving the result. | Compare screens with changed IDs against screens with an extra review step. Record final saves and recovery calls. |

<a id="method-8"></a>

## Agent workloads

Slide [35](evidence.md#slide-35)

[Choi et al., Not All AI Agents Are Equal, arXiv 2609.19947](https://arxiv.org/abs/2609.19947)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Fixed traffic mixture | Figure 6 evaluates core reassignment with three workloads each arriving at 0.5 requests/s. The best allocation may differ under changing traffic. | Hold total arrivals and CPU cores constant. Periodically change the mix and compare fixed and adaptive allocation. |
| Hypothesis | Idle cores during external waits | Limiting active tools to the core count can leave cores idle and queues growing when tools wait for external replies. | Add external waits to fixed amounts of CPU work. Measure idle time and the 99th percentile of tool waits at each concurrency limit. |

<a id="method-9"></a>

## Mosaic

Slide [36](evidence.md#slide-36)

[Yao et al., Mosaic, arXiv 2605.07719v3](https://arxiv.org/abs/2605.07719v3)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Dedicated CPU cores for attention | The single-A100 case in Figures 7–8 assigns 20 CPU cores to sparse attention. Its timing excludes agent tools competing on those cores. | Hold total cores fixed. Compare per-token latency and tool completion time with shared and dedicated cores. |
| Hypothesis | Memory bandwidth contention | If a tool reads a large dataset while attention reads a long context, memory bandwidth contention could slow decoding even on separate cores. | Keep the same core allocation. Alternate compute-heavy tools with memory-heavy ones and measure bandwidth and p99 inter-token gaps. |

<a id="method-10"></a>

## OasisKV

Slides [37](evidence.md#slide-37), [38](evidence.md#slide-38)

[Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Retention and replacement differ | K counts blocks held on the GPU. After the initial load, the default cap replaces at most 5% of the budget in a step. Some predicted blocks can remain absent. | Keep K fixed and vary the replacement cap. Count admitted blocks, transfer stalls and correct answers. |
| Hypothesis | Evidence moves abruptly | When two successive answers need distant parts of a document, blocks for the second answer may arrive too late. | Place evidence for successive questions in the same or different sections of equal-length documents. Compare second-answer accuracy with dense attention. |

<a id="method-11"></a>

## EvoRoute

Slide [39](evidence.md#slide-39)

[Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Starting history matters | Table 3 on GAIA Level 1 includes runs that remove initial history and runs that change the selection rule. A difference between those two rows mixes the effects. | Match initial records and task order. Change only Thompson sampling versus greedy choice and repeat with multiple random seeds. |
| Hypothesis | Past strengths can disappear | If a formerly reliable model degrades on familiar tasks, accumulated history may delay a switch to another model. | Change one model version midway. Compare requests to accuracy recovery under full and recent history. |

<a id="method-12"></a>

## SHADOWPREFILL

Slide [40](evidence.md#slide-40)

[Qiu et al., SHADOWPREFILL, arXiv 2611.13176](https://arxiv.org/abs/2611.13176)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Switch delay and total time differ | In Table 5 for S7/Q72, only 13% of calls switched models. Time to first token fell 65.9% on switches, but total model time per task barely changed. | Replay the same path. Sum queue, prompt-processing and generation times separately for switches and other calls. |
| Hypothesis | Eviction before reuse | Long tool waits and competing requests may evict precomputed keys and values before use, consuming extra GPU work. | Fix the switch sequence. Vary tool duration and load. Compare unused evicted tokens, GPU time and completion time with precomputation off and on. |

<a id="method-13"></a>

## Tandem

Slides [41](evidence.md#slide-41), [42](evidence.md#slide-42)

[Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Work still waiting at the end | Figure 9 calculates maximum completion time over programs that finished during the run. It tracks the age of unfinished programs separately. | Stop new arrivals at the same time, let the queue drain, then recompute maximum completion time and deadline misses by service class. |
| Hypothesis | Router and worker rankings disagree | With premium weight 2 and 300 uncached standard tokens, the premium threshold is 600 tokens. Estimates on opposite sides imply different queue orders. | Increase only cache-report delay. Record disagreement rates and completion times by class. Include estimates on the same side of the threshold. |

<a id="method-14"></a>

## Unified AI Gateway

Slide [43](evidence.md#slide-43)

[Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Connectivity assumptions | Time to first token across eight settings comes from analytical simulation. It does not reveal how often bandwidth between a moving device and an edge server varies. | Replay real bandwidth and round-trip traces for each setting. Compare predicted and observed delays. |
| Hypothesis | Bandwidth falls mid-transfer | Fetching remote KV may initially look faster than local recomputation. Falling bandwidth during transfer can reverse the choice. | Hold the model and prefix fixed. Vary when bandwidth drops and find where fetching and recomputing exchange ranks for first-token delay. |

<a id="method-15"></a>

## Open questions

Slides [47](evidence.md#slide-47), [48](evidence.md#slide-48)

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1) · [Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695) · [Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Hypothesis | Outcomes for unchosen models | If every hard task went to the large model, the log contains no small-model answers for that group. | Randomize candidate runs on a suitable sample. Flag parts of the workload with no observations. |
| Hypothesis | Information from the future | Using an invalid tool argument discovered after model assignment to make that same assignment can inflate replay scores. | Timestamp observations. Replay each decision using only signals available immediately beforehand. |
| Hypothesis | Late or missing labels | If only fast tasks have grades when the policy updates, failures on slow and difficult tasks may never influence its next version. | Track each arrival cohort through completion. Separate missed deadlines, pending grades and cancellations. |
| Hypothesis | Interference on shared GPUs | Switching one request can change batches and cache eviction, affecting neighbors that remain on the old policy. | Compare independent GPU pools or use intervals with no state carryover. Estimate errors at the group level. |
| Hypothesis | Selection bias in replay | Testing only high-ranked candidates on GPUs hides good candidates that the simulator rejected. | Randomly audit some rejected policies. Report missed winners and the added cost. |
| Hypothesis | Reusing evaluation data | When the same trace guides edits and final scoring, a larger search can select a policy that performed well by chance. | Split search, calibration and final testing chronologically. Freeze the rule before final testing. |
| Hypothesis | Regression after a workload change | A policy calibrated on coding tasks may expect long tool waits after traffic shifts to retrieval, causing unnecessary eviction. | Measure immediate losses and recovery time after a shift. Define rollback conditions in advance. |
| Hypothesis | Losses concentrated on a few users | More timely correct answers overall can coexist with more errors or timeouts for newcomers or users with long contexts. | Set acceptable group losses in advance. Test the overall gain and the change in the worst affected group together. |
| Hypothesis | Value of generating code | Retuning a fixed equation or estimating the next eviction cost may produce the same decisions as new code. | Match signals and evaluation budgets across weight tuning, short-term prediction and code generation. Deduct search costs. |

<a id="method-16"></a>

## Relay

Slides [49](evidence.md#slide-49), [50](evidence.md#slide-50), [51](evidence.md#slide-51), [52](evidence.md#slide-52)

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Observed | Comparison with a strong baseline | In 180 fresh tasks in R6 Table 2, Relay delivered 97 timely correct answers versus 100 for Route first. It gained two existing jobs and lost five new ones. | Keep the estimator and KV allocator fixed. Isolate the effect of choosing a model and retention set together. |
| Observed | Incremental value of learning | On a separate 240 tasks in R6 Table 3, joint decisions scored 126 and sequential decisions 122. Disabling return-order learning left both totals unchanged. | Identify decisions that learning actually changed. Verify their net gain on fresh inputs. |
| Observed | Capacity changes the conclusion | In the 60-task comparison in R6 §3.1, both default routes scored 32 at 240 blocks. At 512 blocks, the large model scored 39 and the small model 33. The larger pool ran later. | Randomize capacity order in paired runs. Measure the share of production arrivals near the critical capacity. |
| Observed | Hits and deadlines diverge | For 96 existing large-model jobs in R6 §3, protecting the later return reduced full hits from 48 to 29 and raised timely correct answers from 32 to 50. | Separate an oracle that knows return order from a policy using only signals available at assignment. |
| Observed | Rankings depend on the unit | Over four consecutive turns in R6 Table 4, Relay answered 65 correctly and Route first 67. Their timely correct answers per second were 2.32 and 2.29 respectively. | Compare fixed request sets and fixed time budgets separately. Count successful full conversations too. |
| Scope | Limits of the feedback bound | R6 §7, Table 5 asks whether existing users gain overall across 48 groups. For five exact comparisons, the worst arrangement requires 41.94–48.00 expected paired queries. | On the same log, compare exact decisions with a statistical test at a fixed error probability. Convert each cost to GPU time. |
| Scope | No replica choice | In R6 §§2 and 9 each of two models runs on its own GPU. Routing among replicas of one model cannot avoid eviction in this setup. | Use at least two replicas per model and compare a router that considers both queues and prefix reuse. |
| Scope | Constructed workload and deadlines | R6 §§2 and 9 use four existing jobs plus one arrival, artificial return times and deadlines starting at assignment. Users cannot share prefixes. | Start the clock at first arrival under continuous traffic with real tool delays, cancellations and sharing. |

<a id="method-17"></a>

## NetGenie

Slide [53](evidence.md#slide-53)

[Xiao et al., arXiv 2612.15033 (2026), Fig. 9a](https://arxiv.org/abs/2612.15033)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Hypothesis | Changing network correlations | A signal that tracked bandwidth during training may lose predictive value on a different network and lead to poor bitrate choices. | Freeze the rule learned on the original network. Measure rebuffering and perceived quality on a different one. |

<a id="method-18"></a>

## LUMINA

Slide [54](evidence.md#slide-54)

[Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4](https://arxiv.org/html/2603.05904v1)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Different input lengths | A hardware design that leads with FP16 and eight-way tensor parallelism may rank differently on longer inputs or larger batches. | Hold candidates fixed. Change length and batch size and check rankings with an independent cost model. |

<a id="method-19"></a>

## OptiFlow

Slide [55](evidence.md#slide-55)

[Long et al., APNet 2026, abstract](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Hypothesis | Topology changes before payback | Frequent topology changes can make repeated scheduling searches cost more than the communication time saved. | Fix message size. Add search time to the cost of repeated executions and find the break-even repetition count. |

<a id="method-20"></a>

## Tutel

Slide [56](evidence.md#slide-56)

[Hwang et al., MLSys 2023, Fig. 1 and Table 7](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Layer speed and full inference | The 5.75× gain on 2,048 A100 GPUs refers to one mixture-of-experts layer. It cannot establish the gain for the full model, including other layers and communication. | Keep kernels fixed and vary only scheduling. Measure both layer time and end-to-end time. |

<a id="method-21"></a>

## SuperBench

Slide [57](evidence.md#slide-57)

[Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8](https://www.usenix.org/system/files/atc24-xiong.pdf)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Hypothesis | Rare new faults | Selecting fewer tests might delay detection when new fault types appear on devices historically considered low risk. | Hold out one fault type from training. Compare detection delay and testing time under selective and full testing. |

<a id="method-22"></a>

## ClickNP

Slide [58](evidence.md#slide-58)

[Li et al., SIGCOMM 2016, abstract](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Hypothesis | Frequent rule changes | A fixed path may process packets at line rate while frequent reconfiguration increases packet latency. | Fix packet size and arrival rate. Vary update frequency and measure packet loss and p99 latency. |

<a id="method-23"></a>

## KV-Direct

Slide [59](evidence.md#slide-59)

[Li et al., SOSP 2017, abstract](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Larger cache blocks | General key-value operation rates do not directly predict language model cache recovery. Host memory accesses and PCIe transfer costs differ. | Control PCIe bandwidth. Compare throughput and p99 return latency by block size. |

<a id="method-24"></a>

## NetKernel

Slide [60](evidence.md#slide-60)

[Niu et al., USENIX ATC 2020, §6.1, Fig. 8](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Hypothesis | Traffic peaks coincide | When all three gateways peak together, sharing cores might leave peak demand unchanged while reducing isolation. | Shift traffic streams in time. Compare p99 latency with shared and isolated cores at the same core count. |

<a id="method-25"></a>

## SmartSwitch

Slide [61](evidence.md#slide-61)

[Wu et al., NSDI 2026, abstract](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Hypothesis | Requests outside the pipeline | If many requests need handling outside the fixed pipeline, gains on the fast path may shrink. | Keep total load constant. Vary the exception rate and measure exception latency and aggregate throughput. |

<a id="method-26"></a>

## Forerunner

Slide [62](evidence.md#slide-62)

[Chen et al., SOSP 2021, abstract](https://www.microsoft.com/en-us/research/publication/forerunner-constraint-based-speculative-transaction-execution-for-ethereum/)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Conditions for reusing early work | An earlier execution cannot be reused if the final state violates its path conditions. Speedups differ for transactions seen early and for the entire set. | Vary the rate of state changes. Include early execution and validation costs in total execution time. |

<a id="method-27"></a>

## EpiCoder

Slide [63](evidence.md#slide-63)

[Wang et al., ICML 2025, Table 1](https://arxiv.org/html/2501.04694v3)

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Scope | Unseen constraints on generated code | General coding success says little about satisfying a new memory limit or recovering from a failed policy. | Match the generation token budget. Count violations on hidden memory and recovery tests. |

<a id="method-28"></a>

## Relay R14

*Verifiable KV Capacity Planning and Admission for Agent Workflows*, Relay R14, unpublished experimental summary dated December 26, 2026. The first three entries cover GPU measurements. The final entry uses discrete-event simulation. R6 and R14 have different workloads and success criteria.

| Evidence | Issue | Finding or possible failure | Proposed test |
| --- | --- | --- | --- |
| Observed | Reads competing with writes | In §8.1, Figure 4, one A40 ran Qwen2.5-7B-Instruct with vLLM and synthetic tokens. A 336 MiB read for 6,144 tokens took 17.845 ms alone and 31.927 ms with competing writes by CUDA event timing. Including compute took 68.786 ms serially and 39.777 ms with overlap. | Vary the read/write ratio and block size. Compare times predicted from isolated bandwidth with actual completion. |
| Observed | Transfer reservations and actual completion | In §8.2, rescheduling the same reads reduced total time across 75 paired trials from 53.210 to 44.101 s, down 17.1%. Nine trials needed more than two copy reservations per call. With the cap lifted, only two showed incomplete copies immediately after the step. | Timestamp copies that finish during host work. Separate insufficient reservations from actual deadline misses. |
| Observed | Two-turn GPU trials | In §8.4, Figure 5, 36 groups of six requests ran twice. Both turns had to meet readiness deadlines and match output tokens. Rejections counted as failures. The second exploratory comparison gave Open 198/432, OLS 300/432 and Fit 312/432. For groups based on public lengths, Fit scored 258/324 and OLS 252/324, a gap of 1.85 percentage points. | Pair by request group rather than treating repeats as independent. Grade real tool calls and final answers separately. |
| Observed | Tail waits and timely completions | The TraceBench discrete-event simulation in §9, Table 3 used one eighth of the recorded gaps and deadlines of 1.1 times isolated runtime. Tokens 2K admitted 3,949 and finished 3,844 of 5,000 on time. Pair admitted 3,230 and finished 3,219 on time. The 99th percentile of return waits after admission fell from 0.613 to 0.259 s, but 625 fewer jobs met deadlines. At original gaps, all 5,000 finished on time with full admission. | Vary arrival gaps. Report admitted and all arriving jobs separately. Plot rejections, p99 return waits and timely completions together. |
