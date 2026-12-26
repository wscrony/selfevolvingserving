# Can a better router still miss an individual first-token target?

**Independent CPU implementation on recorded public requests.** The experiment reconstructs the search, shadow comparison, fidelity threshold and recommendation logic of [Wang et al., ShadowSched, §§4–6 and Apps. A–D](https://arxiv.org/html/2612.14428v1). We found no official release of the production router, simulator, kernel profiles or Bailian logs in the article or a GitHub repository search on December 26, 2026. All time-to-first-token (TTFT) values below come from executing the routing policies in a simplified queue simulator. They are not provider latency measurements. The study tests a limit of using mean TTFT to select a router. It does not estimate a ShadowSched deployment failure rate.

## What changed for the same requests?

The final segment of Mooncake ToolAgent contains 8,032 prompt arrivals. A policy using outstanding prefill work moved mean TTFT from 1.578 to 1.055 s relative to the default request-count policy. Its P99 moved from 7.775 to 4.845 s. Both are favorable aggregate results. We also matched every request between the two runs by arrival index.

| Status under default Chat-C1 | On time under Agent-C3 | Late under Agent-C3 |
|---|---:|---:|
| On time | 7,106 | 49 |
| Late | 690 | 187 |

We use the paper's Appendix A prefill-only MoE target of 0.8 + input tokens / 2,040 seconds. Overall misses fell from 877 to 236. Of the 49 new misses, **48 would have missed on every replica at dispatch**, holding the candidate's earlier routing and all queued work fixed. For 234 of 236 total misses, even the fastest immediate route was too late. This is a conditional bound for nonpreemptive local queues. Rescheduling earlier work, adding capacity or changing batching could change it. It gives no lower bound on all possible policies.

### One request, four routes

At 3,452.999 s the next 5,026-token prompt has a 3.264 s TTFT target. The same 512 tokens hit on all four replicas. Its modeled service time is 0.302 s. Here is how long the user would wait for the first token on each possible route, including service.

| Earlier routing policy | R1 | R2 | R3 | R4 |
|---|---:|---:|---:|---:|
| Chat-C1 | 10.104 | **3.021** | 6.223 | 5.553 |
| Agent-C3 | 6.090 | 6.882 | 5.972 | **5.708** |

The bold entries are the chosen routes. The new policy selected the best local option. Earlier decisions had already left at least 5.406 s of work on every replica. The two runs started from the same queues and caches at minute 40. This is the largest new miss in this condition, selected after replay for illustration. See [the exact states](witness.json).

### Sensitivity and counterevidence

| Mooncake workload | Requests in final segment | Default misses | Candidate misses | New misses | New misses with no timely immediate route |
|---|---:|---:|---:|---:|---:|
| Conversation | 4,180 | 502 | 251 | 53 | 53 |
| ToolAgent | 8,032 | 877 | 236 | 49 | 48 |
| ToolAgent after removing shared signatures | 4,215 | 0 | 0 | 0 | 0 |

At 12,000 rather than 16,000 tokens/s per server, ToolAgent's new misses rise to 280, of which 277 have no timely immediate route. At 20,000 they fall to 38. On the main run, 5% and 17% simulated save loss put the count at 50 and 46. These are controlled sensitivity scenarios, not observed save failures.

The strong Dynamo-style control already achieves 1.061 s on the main ToolAgent window under the same initial state. With that policy installed as the incumbent before warm-up, validation keeps it on both original Mooncake traces. On the lower-demand signature-filtered subset, a predicted 0.120% improvement becomes a 0.400% slowdown with no deadline cost. This small ranking reversal has uncertain practical importance. The main finding concerns individual requests despite aggregate gains.

## Data and evaluation boundary

* The paper reports internal Alibaba Bailian workloads and replay of internal chatbot and agent traces. We found no reported use of these specific external files in its evaluation. We excluded Mooncake Synthetic and the historical single-file variant.
* [Qin et al., Mooncake, FAST 2025, released traces](https://github.com/kvcache-ai/Mooncake/blob/05c91adc0674d3b622154fc78076257279730dc5/FAST25-release/README.md) provide 12,031 Conversation and 23,608 ToolAgent observations, with recorded millisecond arrivals, input lengths and 512-token prefix block identities. They have **10,938 overlapping event signatures** by multiset intersection on timestamp, input and output lengths. Because signatures alone do not prove identical requests, we report the original traces separately and repeat with shared signatures removed from ToolAgent. This changes load and composition. The resulting 12,670 observations are a sensitivity check, not an independent third trace.
* In Mooncake's one-hour extracts the first 10 minutes warm the cache and queues. Minutes 10–20 select three candidates. Minutes 20–40 evaluate them using four five-minute bins. The remaining arrivals from minute 40 through 3,536.999 s are held out. **This shortened check cannot satisfy the paper's six-hour criterion.** We did not stretch or loop the data to fill that time.
* [Wang et al., BurstGPT, KDD 2025](https://doi.org/10.1145/3711896.3737413) supplies a separate [Azure-powered request trace](https://github.com/HPMLL/BurstGPT/tree/d895a53bb7b8ec137d0d2fe203b335835a78c10a). We read the first 50,000 records of data/BurstGPT_1.csv, keep the first nine complete calendar days, and select ChatGPT requests with positive input and output counts. Reported arrival times are integer seconds. The order within each tie is the original file order. We have no prefix hashes in this file, so we disable reuse. The early hours warm the system, 11:00–12:00 selects candidates, noon–18:00 validates, and 18:00–24:00 tests.
* Only four of the nine BurstGPT days have all 72 five-minute bins populated. On those four days, holdout TTFTs under the selected policy and the default are identical in the matched condition. The traffic is light. An imposed 5% prefill slowdown remains under the 8% threshold on all four days. A 10% slowdown fails all four checks (8.52–8.85% mean absolute percentage error). These are six-hour **simulation controls**. A second model of a cluster cannot substitute for a live deployment.

## What runs

The CPU simulator models a prefill-only cluster with independent FCFS queues. A request occupies a slot for 20 ms plus its uncached prompt length divided by the prefill rate. Four slots each run at 16,000 tokens/s by default, swept to 12,000 and 20,000. BurstGPT uses two at 4,000. At dispatch a request reserves its longest contiguous cached prefix of whole blocks. At completion the prompt's full blocks refresh the local 131,072-token LRU cache if saving succeeds. We use no global cache, dynamic batching, hardware profiles or decode server. These are explicit service-model choices. They omit important parts of §5.

The search space comprises ten weight configurations from the paper's Tables 1 and 5 plus the Appendix D Qwen-Plus short scoring adjustment, labeled Astra. We map the four indicators to prefix fraction, current request count, remaining service work in 8,192-token units and a busy flag. This normalization and deterministic tie-breaking are ours. The Astra adjustment uses the documented waiting-time, prefill, queue and dispatch penalties with virtual finish times, a lazily sampled 50 ms snapshot, Chat-C1 base weights and top-two sampling proportional to two raised to the score. It instantiates a published policy directly. We did not run an LLM coding agent. Dynamo and LMetric use the Appendix A pending-work criteria with queued time converted to token equivalents. Round robin is an additional control.

The three best challengers by search mean compete with the incumbent on paired arrivals. Each branch starts from a copy of the incumbent state. The incumbent wins exact ties. For each validation bin we compute the absolute relative difference in incumbent mean TTFT between the shadow and reference runs. A missing bin or an average above 8% vetoes the switch. A veto retains the incumbent. The reference run is a second simulation with either matching parameters, probabilistic cache-save omissions (seed 2612, one uniform draw per request shared across policies) or a lower prefill rate. The matched error is zero by construction. The alternatives are controlled perturbations motivated by §6.3. No output length, cache-save outcome or future arrival is passed to the score. Test requests never determine which candidate to recommend.

[routing.csv](routing.csv) contains all 63 scenarios including rejected recommendations. Durations are seconds. Changes are relative percentages with positive values indicating higher latency. The candidate columns include diagnostic counterfactuals even if the guard rejects the switch. The selected and accepted columns apply that guard. In short Mooncake windows, check means the shortened diagnostic only. The full_duration field records whether 72 populated bins exist. The case columns describe the largest new miss. The score columns retain all training means and shortlisted validation means.

## What causes the residual misses?

[One-indicator changes](ablation.csv) keep the minute-40 state and requests fixed. Restoring the old queue-count penalty to Agent-C3 raises ToolAgent mean TTFT from 1.055 to 1.188 s and misses from 236 to 416. Dropping prefix preference alone raises misses from 236 to 246. Retaining prefix preference and a busy flag while dropping both work and queue-length signals creates many ties and pathological concentration on the first eligible replica. That extreme stress control is sensitive to our deterministic tie-break and is not evidence about the production router.

The useful distinction is *when* a miss becomes unavoidable. Of 877 default misses, only 121 had no immediate route meeting the target. Of 236 candidate misses, 234 had no such route. A better final routing decision could therefore recover at most two of the candidate's late requests individually from the realized states. Counterfactual decisions can affect subsequent requests, so two is not a bound on gains from changing an entire run.

[Tie-breaking sensitivity](ties.csv) fixes Chat-C1 and Agent-C3 and repeats the paired test after warm-up under each of 20 seeds. Every dispatch has a shared random draw for uniform selection among exactly tied replicas. On ToolAgent, the improvement in mean TTFT ranges from 31.87% to 34.25%, with 43–66 new misses, of which 42–65 have no timely immediate route. On Conversation the improvement is 22.72–24.91%, with 39–74 new misses, all without a timely route. These ranges reflect alternative tie-breaks on the same requests. They are not confidence intervals across workloads.

## Additional agent cohorts

[cohorts.csv](cohorts.csv) uses the shared trace projection described in [the input preparation](../prepare.py). Each group is split in chronological session-start order at 20% and 40%. Training, validation and test replay separately from empty queues. We retain the first-stage top-three search and the validation comparison. These records do not provide a paired deployed cluster for an independent six-hour fidelity check, so the selected router here is an offline recommendation only.

We map every group to four prefill slots at 4,000 tokens/s each. Sessions launch at a fixed interval equal to mean training-session uncached prefill demand divided by four times a nominal load of 0.65 or 1.20. This is an imposed arrival model, not measured utilization. Within each session, requests follow recorded call durations and gaps. We omit the MBPP and NL2Bash cohorts because their records give no per-call timings. Arrival clocks are independent of simulated execution, as in a gateway replay. The adjacent-prefix arm preserves full 512-token blocks of estimated preceding prompt overlap only within a session. The no-sharing control gives each prompt unique blocks. The router score never sees future output lengths. Prompts longer than the 131,072-token retention limit can be served in our abstract timing model. The limit applies to saved prefixes after prefill, not to active memory. Such a prompt can evict its own beginning and prevent subsequent reuse. These results measure first-token delay at a modeled gateway, not end-to-end task completion or answer quality.

### Why the later cohorts differ

[Demand by cohort](demand.csv) shows why the nominal loads need care. In FreeInference August, mean uncached prefill work per session rises by 83.2% between the first and last partitions. A nominal 0.65 offered load therefore becomes 1.19 in the test partition before any cache savings. Also, 54,677 of 87,485 prompts exceed the assumed per-slot retention limit. Both routers accumulate extreme backlogs in this stress model. **The very large simulated delays are an overload artifact, not measured provider delays.** At a nominal 0.65, switching from Chat-C1 to Chat-C4 improves mean TTFT by only 0.005% in August. In July it improves by 0.709% on 34,085 held-out arrivals, with 310 new misses and 775 rescues.

In the airline cohort, later sessions demand only 2.71% as much uncached prefill work as the training sessions. At nominal 1.20, the apparent validation gain of 85.42% shrinks to 4.16% on 690 held-out requests. Both policies meet all default targets in the final partition. The split changes the distribution of jobs, not only the arrival count. These six groups come from two sources and share the same model rather than providing six independent production populations.

## Reproduce

Run these commands at the repository root with Python 3.11 or later. The routing experiment uses only the standard library. It downloads the pinned Mooncake and BurstGPT sources to a local cache. It checks SHA-256 digests before loading. BurstGPT uses exactly the header and first 50,000 rows in LF-delimited form without a final newline. The separate cohort script requires field/traces.json from field/prepare.py.

```bash
python3 field/shadow/test_shadow.py
python3 field/shadow/run.py
python3 field/shadow/inspect_case.py
python3 field/shadow/ablation.py
python3 field/shadow/ties.py
python3 field/shadow/cohorts.py
python3 field/shadow/demand.py
```

Seven tests cover oversized prompts, session clocks, completion-before-reuse, failed saves, LRU, local enumeration, the 8% threshold and time-bin coverage, and selection without future observations. The additional cohort sweep took about 38 seconds. The core replay took about 12 seconds on one Apple silicon CPU process with cached inputs. No model calls, training, GPU hours or live policy deployments were used. A repeat run gave identical routing, summary and witness files. The 63 scenario rows reuse the same input windows and should not be treated as independent trials.
