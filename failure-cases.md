# Two repairs, one GPU slot

[Watch the comparison](https://selfserving.streamlit.app/?compare=overview) · [Change the inputs](https://selfserving.streamlit.app/?view=compare) · [Download the narrated case](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v4/Four-methods-ko.mp4)

Two coding agents finish testing at the same instant. A must explain a parser repair in 3.20 seconds. B has 1.40 seconds to confirm a release fix. Each final report occupies the only remaining GPU slot until completion. Both answers are assumed correct, so a user succeeds if the last token arrives on time.

The timing model, deadlines, alternative model and numeric counterexamples are ours. The four papers control different parts of the system. We isolate a decision from each paper using the same jobs. This comparison does not measure the actual implementations against one another.

## Run the example

A's protected context takes 0.10 s to process. B has to reread its input for 0.80 s. We generate 100 output tokens per second. B always generates 20 tokens. Let **n** denote A's output tokens and **d** the extra time to restore A if B displaced part of its state. Time starts at the simultaneous tool returns.

| Order | A finishes | B finishes | Conditions for both to finish on time |
| --- | --- | --- | --- |
| A first | 0.10 + n/100 | 1.10 + n/100 | n ≤ 30 |
| B first | 1.10 + n/100 + d | 1.00 | n ≤ 210 − 100d |

These bounds use the original deadlines. The interactive view recalculates the bounds when B's deadline changes.

| A tokens | Reload after B | A first, timely | B first, timely | What changes |
| ---: | ---: | ---: | ---: | --- |
| 20 | 0 | 2/2 | 2/2 | A first has lower mean remaining time |
| 30 | 0 | 2/2 | 2/2 | B finishes exactly on time under A first |
| 31 | 0 | 1/2 | 2/2 | One more token puts B over its deadline |
| 190 | 0 | 1/2 | 2/2 | Both orders yield 70 tokens/s |
| 190 | 0.20 s | 1/2 | 2/2 | A first yields 70 tokens/s, B first 65.625 |
| 190 | 0.21 s | 1/2 | 1/2 | No ordering meets both deadlines |

[Inspect all 16 example runs](cinema/deadline-examples.csv) · [Check every setting](cinema/check_deadlines.py)

## Four different decision points

| Film segment | Decision and information | Failure in the example | Evidence boundary |
| --- | --- | --- | --- |
| [SymbioSys](https://selfserving.streamlit.app/?compare=symbio) | Compose a workflow with recent load and offline experience before the tests. | If both plans select the same pool, later contention makes one assignment stale. | A separate capable model could finish B in 1.20 s. That alternative needs independent capacity and a fresh answer check. [Du et al., §3.5, Apps. F–G, Tables A9–A10](https://arxiv.org/html/2612.32668v2) |
| [AgentServeSim](https://selfserving.streamlit.app/?compare=agent) | The searched priority rule sees prior service and context protection. A scores 600 and B 1,060. The lower score goes first. | The old short trace favors A. A fresh 190-token trace reverses the mean-time ranking. Both scheduling decisions see the same inputs. | The simulator can evaluate the longer trace once supplied. Future outputs stay hidden from the policy. [Rajib et al., §§3.1–3.2, Eq. 8, Listing 4](https://arxiv.org/pdf/2606.09613v3) |
| [ShadowSched](https://selfserving.streamlit.app/?compare=shadow) | Choose a replica after A has started. R2 is busy for 4 s. | The earliest final report for B is now 3 s on R1. Both routes miss. A small mean first-token prediction error can conceal B's miss. | One five-minute bin does not establish a six-hour pass. The paper's 48% burst error is a separate workload. [Wang et al., §4, Fig. 8, §6.3, Fig. 21](https://arxiv.org/pdf/2612.14428v1) |
| [RSI-Scale](https://selfserving.streamlit.app/?compare=rsi) | Evolve admission, routing and prefill/decode roles for output throughput in offline data synthesis. | With A served first, throughput can match or exceed B first while B misses. | A per-tenant deadline is an external service requirement. This case does not predict which code the real system promotes. [Lan et al., §§4–5, 7.2](https://arxiv.org/pdf/2612.40527v1) |

## What a safe rollout cannot establish

**The deployment mechanism.** RSI-Scale reconstructs policy state from actual placements, switches versions between decisions and can roll back faults. The paper describes anti-starvation checks too. A finite wait can still exceed a deadline. Even a perfect rollback cannot give back time already spent.

**Scope of control.** Section 4.1 defines how many waiting agents may enter the active pool, where each ready call goes and when a replica changes role. Here A-first and B-first are possible execution orders at the remaining slot. The example does not assume that RSI-Scale can directly sort two in-flight agents inside the GPU scheduler.

[Try the 0.20 s tradeoff](https://selfserving.streamlit.app/?view=compare&compare=rsi&preset=reload) · [Raise reload to 0.21 s](https://selfserving.streamlit.app/?view=compare&compare=limit&preset=infeasible)

**The objective.** In our 190-token case, A first generates 210 tokens in 3.00 seconds. B first with a 0.20 s reload generates exactly the same tokens in 3.20 seconds. The former has 6.67% higher throughput and delivers one fewer timely answer. With zero reload the rates tie. A tie alone is insufficient for promotion.

**Why checking more orders may leave this gap.** The paper's actual gate also requires valid code, sustained demand, no slowdown versus a reference on any unseen ordering and a higher aggregate score than the best seed. A single pair does not qualify. Consider instead a constructed backlogged sequence of independent pairs with the same start state restored at each pair boundary, zero common reset overhead and local report budgets beginning when the pair reaches the head. Reversing the input order inside every pair leaves a fixed A-priority policy's long-run gain over B priority unchanged. In either input order the throughput ratio is 1.0667, while B is late in every pair. This calculation isolates the throughput score and assumes other checks pass. Nothing in the calculation establishes starvation or an actual promotion.

**Measured results and limitations.** Table 5 for the Cluster-Max experiment with tight cache and 24 attempts reports 12,437 versus 18,170 output tokens per second. Median commit time was 3.48 ms. Median telemetry-to-deployment time was 38.9 s, with the current policy continuing to serve. These intervals describe different operations. Separately, Table 2 reports a reversal in simulation. When changing prefill/decode roles cost 2 s, Evolving Infra reached 862.0 tokens/s and RSI-Scale 854.4. At 6.2 s the rates were 852.3 and 852.8. The authors identify bounds on decision time, worst-case fairness, starvation freedom, online calibration, heterogeneous hardware and sudden load changes as open directions in §7.2.

**Proposed test.** Hold hardware and demand fixed, then reserve new bursts, output lengths and cache losses for evaluation. Rerun model-dependent tool actions and check answers. Count correct, timely reports per tenant among all arrivals, including rejections. Compare throughput among policies that pass the declared per-tenant targets. If no order can meet the targets, report infeasibility before proposing a new scheduler.

## Reproduction

Run `python3 cinema/check_deadlines.py` to enumerate 300 output lengths, 201 deadlines and 81 reload costs, or 4,884,300 combinations. Each uses both execution orders and exact hundredths of a second. In 1,303,040 grid positions, the order with strictly higher throughput delivers fewer timely reports. In 25,275 positions the rates tie and timely counts differ. Counts depend on the chosen grid and carry no estimate of production prevalence.

[Watch the open challenges](https://selfserving.streamlit.app/?compare=limit) · [Read the four policy workflows](policy-guide.md)

