# Agent serving · Evidence by slide

The lecture follows decisions in the order an agent encounters them. This guide follows the reference slides. Each entry identifies the origin of the example or result, then gives the reasoning and a source location.

A teaching example uses stated assumptions to illustrate a rule. A study may use simulation, trace replay, hardware measurements or an analytical estimate. Compare results only within the stated setting.

[Watch the lecture](https://selfserving.streamlit.app/) · [Transcript](transcript.md) · [Reference PDF](MSRA26.pdf) · [Limitations and tests](limitations.md)

## Reading guide

| Slides | Topic |
| --- | --- |
| [01](#slide-1)–[05](#slide-5) | A request from start to finish |
| [06](#slide-6)–[08](#slide-8) | Layer maps |
| [09](#slide-9)–[32](#slide-32) | Six core systems |
| [33](#slide-33)–[43](#slide-43) | Eight related approaches |
| [44](#slide-44)–[48](#slide-48) | What the evidence can establish |
| [49](#slide-49)–[52](#slide-52) | Appendix A · Unpublished Relay R6 experiments |
| [53](#slide-53)–[63](#slide-63) | Appendix B · Eleven background papers |

Use the layer maps to find a decision. Slide [06](#slide-6) covers the main systems, [07](#slide-7) covers the supporting techniques and [08](#slide-8) links ideas from earlier research to serving.

[Relay R14 follow-up experiments](limitations.md#method-28) use a different success criterion from the R6 appendix.

## Source index

| Study or research call | Public source | Slides |
| --- | --- | --- |
| Topic 26 | [Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) | [01](#slide-1), [02](#slide-2), [03](#slide-3), [04](#slide-4), [47](#slide-47), [48](#slide-48) |
| Murakkab | [Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) | [05](#slide-5), [06](#slide-6), [14](#slide-14), [15](#slide-15), [16](#slide-16), [46](#slide-46) |
| SKILL-DISCO | [Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf) | [07](#slide-7), [33](#slide-33), [34](#slide-34) |
| CARTA | [Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) | [03](#slide-3), [05](#slide-5), [06](#slide-6), [09](#slide-9), [10](#slide-10), [11](#slide-11), [12](#slide-12), [13](#slide-13), [44](#slide-44), [46](#slide-46) |
| SymbioSys | [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2) | [03](#slide-3), [05](#slide-5), [06](#slide-6), [17](#slide-17), [18](#slide-18), [19](#slide-19), [20](#slide-20), [44](#slide-44), [46](#slide-46) |
| ShadowSched | [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) | [05](#slide-5), [06](#slide-6), [26](#slide-26), [27](#slide-27), [28](#slide-28), [45](#slide-45), [46](#slide-46), [47](#slide-47), [48](#slide-48) |
| AgentServeSim | [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) | [02](#slide-2), [05](#slide-5), [06](#slide-6), [21](#slide-21), [22](#slide-22), [23](#slide-23), [24](#slide-24), [25](#slide-25), [44](#slide-44), [45](#slide-45), [46](#slide-46), [47](#slide-47) |
| RSI-Scale | [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1) | [05](#slide-5), [06](#slide-6), [29](#slide-29), [30](#slide-30), [31](#slide-31), [32](#slide-32), [46](#slide-46), [47](#slide-47) |
| Gateway | [Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940) | [07](#slide-7), [43](#slide-43), [48](#slide-48) |
| EvoRoute | [Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695) | [07](#slide-7), [39](#slide-39), [48](#slide-48) |
| Tandem | [Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344) | [07](#slide-7), [41](#slide-41), [42](#slide-42) |
| SHADOWPREFILL | [Qiu et al., SHADOWPREFILL, arXiv 2611.13176](https://arxiv.org/abs/2611.13176) | [07](#slide-7), [40](#slide-40) |
| Agent workloads | [Choi et al., Not All AI Agents Are Equal, arXiv 2609.19947](https://arxiv.org/abs/2609.19947) | [07](#slide-7), [35](#slide-35) |
| Mosaic | [Yao et al., Mosaic, arXiv 2605.07719v3](https://arxiv.org/abs/2605.07719v3) | [07](#slide-7), [36](#slide-36) |
| OasisKV | [Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2) | [07](#slide-7), [37](#slide-37), [38](#slide-38), [44](#slide-44) |
| NetGenie | [Xiao et al., arXiv 2612.15033 (2026), Fig. 9a](https://arxiv.org/abs/2612.15033) | [08](#slide-8), [53](#slide-53) |
| LUMINA | [Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4](https://arxiv.org/html/2603.05904v1) | [08](#slide-8), [54](#slide-54) |
| OptiFlow | [Long et al., APNet 2026, abstract](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/) | [08](#slide-8), [55](#slide-55) |
| Tutel | [Hwang et al., MLSys 2023, Fig. 1 and Table 7](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf) | [08](#slide-8), [56](#slide-56) |
| SuperBench | [Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8](https://www.usenix.org/system/files/atc24-xiong.pdf) | [08](#slide-8), [57](#slide-57) |
| ClickNP | [Li et al., SIGCOMM 2016, abstract](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/) | [08](#slide-8), [58](#slide-58) |
| KV-Direct | [Li et al., SOSP 2017, abstract](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/) | [08](#slide-8), [59](#slide-59) |
| NetKernel | [Niu et al., USENIX ATC 2020, §6.1, Fig. 8](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11) | [08](#slide-8), [60](#slide-60) |
| SmartSwitch | [Wu et al., NSDI 2026, abstract](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng) | [08](#slide-8), [61](#slide-61) |
| Forerunner | [Chen et al., SOSP 2021, abstract](https://www.microsoft.com/en-us/research/publication/forerunner-constraint-based-speculative-transaction-execution-for-ethereum/) | [08](#slide-8), [62](#slide-62) |
| EpiCoder | [Wang et al., ICML 2025, Table 1](https://arxiv.org/html/2501.04694v3) | [08](#slide-8), [63](#slide-63) |

<a id="slide-1"></a>

## 01 · Topic 26 · Self-Evolving Scheduling for Agentic AI

**SURVEY**

How agents share models, memory and time

**What can a scheduler learn from a trace when the next answer changes?**

This survey examines Microsoft Research Asia’s Topic 26, self-evolving scheduling for AI agents. We follow one agent through a tool call to see exactly what its execution log records. As we compare systems, distinguish hardware measurements, simulations and worked examples. The appendix summarizes unpublished experiments and related work.

Original survey, slides 1–12. Cover illustration created for this talk.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · MSRA Topic 26 seminar outline, December 2026. Background and survey scope.

<a id="slide-2"></a>

## 02 · Topic 26 · What happens while an agent waits for a tool?

**OUR TEACHING EXAMPLE**

Alice asks whether a $120 invoice matches order 42. Her agent asks the database for the order.

| Event | State or calculation | What happens |
| --- | --- | --- |
| First call | Request order 42 at 4 s | The GPU retains the invoice context. |
| Lookup | Database runs from 4 to 6 s | Bob may need that memory at 5.5 s. |
| Return | Order 42 was for $100 | Report the $20 gap after any rebuild. |

**The same $20 discrepancy reaches Alice at 7.0 s with reuse or 7.3 s after eviction.**

An agent is a program that calls a model and external tools. Alice is an accounts clerk. The model sees the invoice but needs the original order amount. While a database retrieves it, the server can run a different user’s request. The stored keys and values (KV) let the model resume without recomputing earlier tokens. We assume a two-second lookup and one second to write the final reply. This fictional example illustrates a timing dependency. Bob is a second user. If the GPU gives him the space at 5.5 seconds, we assume that rebuilding Alice’s state costs 0.3 seconds. This misses her 7.1-second deadline.

Our invoice example uses the timing rule from AgentServeSim, Eq. 2. All times are assumed.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

<a id="slide-3"></a>

## 03 · Topic 26 · Can the old trace answer a new question?

**OUR TEACHING EXAMPLE**

Now suppose the first model misreads order 42. Its log records two lookups. Would another model retry?

| Path | Event | Consequence |
| --- | --- | --- |
| Logged model | Wrong order ID, then retry | Two lookups are recorded. |
| New model | May read the ID correctly | One lookup could be enough. |
| Missing evidence | No output for the untried model | We cannot infer its retries from this log. |

**Replaying the old retry count assumes the very behavior we need to measure.**

Keep the task fixed and change the model. If the output changes, the next tool call may also change. Replaying the old action sequence is informative about timing only under a fixed path. This is a constructed counterexample.

Illustrative counterexample. See also CARTA, Table 12, and SymbioSys, Fig. 8.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

<a id="slide-4"></a>

## 04 · Topic 26 · Which choices belong in the same decision?

**OUR ANALYSIS**

Microsoft Research Asia (MSRA) Topic 26 asks how a scheduler can improve as the workload changes.

| Decision | What the scheduler knows | What can change |
| --- | --- | --- |
| Model and memory | Model input, free memory, queue | Whose context survives |
| Service targets | First token and final deadline | Which answers count |
| Workload | Tool use and recent queue times | When agents return |
| Policy update | Past actions and verified outcomes | What to try on the next job |

**A faster first token can still leave Alice waiting for the correct amount.**

We apply the four questions in Microsoft Research Asia Topic 26 to Alice’s invoice. A service-level objective (SLO) is a measurable target such as replying within 7.1 seconds. One fast model call does not necessarily produce an accurate end-to-end answer on time.

Microsoft Research Asia, 2027 research call, Topic 26.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko)

<a id="slide-5"></a>

## 05 · Survey · What changes after a policy goes live?

**OUR ANALYSIS**

The same system can learn offline and still change its decisions on each arrival.

| System | Runtime decision | What changes |
| --- | --- | --- |
| CARTA | Mask, admit, evict | Inputs to a fixed rule |
| Murakkab | Place a workflow | Plan and replica counts |
| SymbioSys | Compose a task | Plan from prior experience |
| AgentServeSim | Simulate order and KV | Policy code offline |
| ShadowSched | Route to a replica | Weights after shadow tests |
| RSI-Scale | Admit and route | Policy code during service |

**A new decision, a new estimate and a new rule are different kinds of adaptation.**

A fixed formula can respond to current conditions. An offline search may choose it. A controller can update estimates without changing the formula. An online search can replace the code itself. We separate those cases in the next three maps.

Comparison based on the six studies that follow.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

<a id="slide-6"></a>

## 06 · Layer map · Which layers do the main systems control?

**OUR ANALYSIS · LAYER MAP**

Read down a column to follow one system. A dash marks no direct decision in this comparison.

| Serving layer | CARTA | Murakkab | SymbioSys | AgentServeSim | ShadowSched | Relay R6 | RSI-Scale |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1  Workflow | Mask text | Plan steps | Plan steps | — | — | — | — |
| 2  Control | Admit | Pick model | Pick model | Queue order | Pick server | Pick model | Route, admit |
| 3  Runtime | Check prefix | — | — | — | — | — | — |
| 4  KV state | Evict | — | — | Retain | — | Retain | — |
| 5  Hardware | — | Size pool | — | — | — | — | GPU roles |
| What changes | Predicted risk | Plan and pool | Task plan | Rule offline | Live weights | Estimates | Live code |

**Changing a decision, updating an estimate and rewriting the rule are different operations.**

This is our reading of the papers. The five layers are agent workflow and context, routing and control, the model serving engine, stateful memory and the key–value (KV) cache, and cluster hardware. “Control” means deciding which request, model or server runs. “Runtime” means changing what the engine actually executes. CARTA uses a learned re-fetch predictor inside a fixed decision formula. Its engine checks the cached prefix before applying an edit. Murakkab can re-plan and resize its pool. SymbioSys learns offline and composes each new plan using current signals. AgentServeSim searches for rules offline. ShadowSched tested weights live and studied code changes separately. Relay R6 updates estimates in our experiment. RSI-Scale searches and switches scheduling code during service. We mark decisions, not every resource that a method reads or simulates.

Our classification, adapted from the seminar survey, pp. 3 and 5–9. See Sources for the papers.

MSRA Topic 26 seminar outline, December 2026. Background and survey scope. · [Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

<a id="slide-7"></a>

## 07 · Layer map · Which layer does each supporting technique change?

**OUR ANALYSIS · LAYER MAP**

Skills change the work. Memory techniques change its cost. Routing changes where that work runs.

| Layer | SKILL-DISCO | CPU study | Mosaic | OasisKV | EvoRoute | ShadowPrefill | Tandem | Gateway |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1  Workflow | Skills | — | — | — | — | — | — | — |
| 2  Control | — | Tool slots | — | — | Model | — | Queue | Model, site |
| 3  Runtime | — | — | Attention | Selection | — | Prefill | Reorder | — |
| 4  KV state | — | — | Split KV | Fetch KV | — | Warm KV | Reuse | Transfer |
| 5  Hardware | — | Cores | CPU, GPU | — | — | — | — | — |
| Key signal | History | Load | Heads | Query | Reward | Slack | Misses | Link speed |

**A method can act on one layer and rely on measurements from another.**

The CPU study is the agent workloads paper. Gateway denotes Unified AI Gateway. A skill is a reusable sequence of actions. The runtime processes tokens, whereas the cache stores earlier attention states. Mosaic divides attention between processors. OasisKV selects and moves blocks. ShadowPrefill uses spare compute to prepare a possible next model. Tandem orders eligible work again at the worker using current GPU state. EvoRoute learns from task outcomes. This mapping records what the studied policy directly changes. A dash does not imply that a dependency is absent.

Our classification, adapted from the seminar survey, pp. 3 and 5–9. See Sources for the papers.

[Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf) · [Choi et al., Not All AI Agents Are Equal, arXiv 2609.19947](https://arxiv.org/abs/2609.19947) · [Yao et al., Mosaic, arXiv 2605.07719v3](https://arxiv.org/abs/2605.07719v3) · [Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2) · [Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695) · [Qiu et al., SHADOWPREFILL, arXiv 2611.13176](https://arxiv.org/abs/2611.13176) · [Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344) · [Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940)

<a id="slide-8"></a>

## 08 · Layer map · Which background ideas transfer to agent serving?

**OUR ANALYSIS · LAYER MAP**

These are analogies to earlier systems. Transfer to an agent service would require a separate test.

| Closest layer | Earlier work | What to test in agent serving |
| --- | --- | --- |
| 1  Workflow | EpiCoder | Generate a candidate rule and test constraints |
| 2  Control | NetGenie, SmartSwitch | Separate rule search from allowed actions |
| 3  Runtime | Tutel, Forerunner | Adapt parallel work or reuse a valid path |
| 4  State | KV-Direct | Measure host access for larger state blocks |
| 5  Cluster | LUMINA, OptiFlow, SuperBench | Check device, communication and failure costs |
| 5  Infrastructure | ClickNP, NetKernel | Measure offload and resource pooling |

**An analogy suggests an experiment. It does not establish a serving result.**

These eleven papers provide ideas for comparison. NetGenie studies network rate control, and SmartSwitch studies network functions. Neither establishes an agent router. KV-Direct handles generic key–value operations, not transformer attention state. Forerunner checks reuse in blockchain executions. These labels describe the nearest transfer point in our teaching framework, not a claim that each paper implements an agent serving stack.

Our classification, adapted from the seminar survey, pp. 3 and 5–9. See Sources for the papers.

[Wang et al., ICML 2025, Table 1](https://arxiv.org/html/2501.04694v3) · [Xiao et al., arXiv 2612.15033 (2026), Fig. 9a](https://arxiv.org/abs/2612.15033) · [Wu et al., NSDI 2026, abstract](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng) · [Hwang et al., MLSys 2023, Fig. 1 and Table 7](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf) · [Chen et al., SOSP 2021, abstract](https://www.microsoft.com/en-us/research/publication/forerunner-constraint-based-speculative-transaction-execution-for-ethereum/) · [Li et al., SOSP 2017, abstract](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/) · [Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4](https://arxiv.org/html/2603.05904v1) · [Long et al., APNet 2026, abstract](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/) · [Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8](https://www.usenix.org/system/files/atc24-xiong.pdf) · [Li et al., SIGCOMM 2016, abstract](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/) · [Niu et al., USENIX ATC 2020, §6.1, Fig. 8](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11)

<a id="slide-9"></a>

## 09 · CARTA · When is a tool result worth masking?

**OUR TEACHING EXAMPLE**

A 212-token result becomes a 12-token marker for four calls. A re-fetch costs 3,424 units.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Potential saving | (212 − 12) × 4 = 800 | Count tokens across all four requests. |
| 10% re-fetch risk | 0.10 × 3,424 = 342.4 | Plan to mask the result. The saving wins. |
| 30% re-fetch risk | 0.30 × 3,424 = 1,027.2 | Keep the result. Recovery costs more. |

**A useful result can still be lost if the agent never asks for it again.**

This example supplies assumed inputs to CARTA’s Equation 1. Fetching the tool result again costs another pass over 3,000 context tokens. If the result returns after two requests, each of the two remaining requests carries 212 restored tokens. That gives 3,424 token equivalents per recovery. CARTA learns the probability of another fetch from prior runs of each model. A fixed formula compares expected cost with savings. Here, saving 800 tokens breaks even at 800 divided by 3,424, or 23.36%. If the agent loses its only evidence and never realizes it should fetch the evidence again, the calculation misses that quality loss.

Shi et al., CARTA, §3.3, Eq. 1. Worked example with assumed inputs.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[Limitations and proposed tests](limitations.md#method-1)

<a id="slide-10"></a>

## 10 · CARTA · When can the engine apply the mask?

**OUR TEACHING EXAMPLE**

The first edit falls in unit 3. Compare two possible cache states at allocation.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Plan | Edit unit 3 | Keep the original prompt while waiting. |
| 3 units cached | 3 × 528 = 1,584 tokens | Run unchanged if all three survive. |
| 2 units cached | 2 × 528 = 1,056 tokens | Apply the edit and prefill the suffix. |

**The cache check protects reusable tokens. The model still sees different evidence.**

The first proposed edit falls inside cache unit three. The engine rechecks how much of the original prefix remains cached until its first memory allocation. If the third unit disappears while the request is waiting, the engine keeps the first two and computes the edited suffix. It never stalls the request to force a cache miss. The executor updates the history only after the engine reports the edit and the length and hash match. Another branch might keep the third unit alive and prevent any savings. Even after local eviction, a different session may still hold a matching copy of the first two units.

Shi et al., CARTA, Fig. 7 and §4. Example using the reported 528-token unit.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[Limitations and proposed tests](limitations.md#method-1)

<a id="slide-11"></a>

## 11 · CARTA · Can the engine admit a fifth session?

**OUR TEACHING EXAMPLE**

A 100-unit pool holds two idle sessions of 30 units each and two active sessions of 20.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Current use | 2 × 30 + 2 × 20 = 100 | All four sessions fill the pool. |
| Planned use | 2 × 20 + 2 × 20 = 80 | Each idle session could shed 10 units. |
| Admission limit | 2 + (100 − 40) / 20 = 5 | Admit one more. Reclaim space as needed. |

**Admission counts planned savings before the engine actually frees the memory.**

In this separate example, count idle sessions at their predicted compressed size and active ones at their full size. CARTA revises its admission limit once per second and raises it by at most one session per update. Under pressure, Equation 4 favors idle sessions with more expected savings per token rebuilt. Shared blocks do not count as space that can be freed immediately. Accepted sessions keep their places, so synchronized returns can exceed planned capacity. Replay used separate synthetic tokens for each session and left sharing of tool results between branches untested.

Shi et al., CARTA, §§3.4–3.5, Eqs. 3–4. Worked example with assumed sizes.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[Limitations and proposed tests](limitations.md#method-1)

<a id="slide-12"></a>

## 12 · CARTA · Which idle cache should the engine evict?

**OUR TEACHING EXAMPLE**

Both contexts hold 100 units. The engine ranks time saved per unit it must rebuild.

| Idle session | Freed × wait | Saving × horizon | Score |
| --- | --- | --- | --- |
| A, no edits | 100 × 2 s | 0 × 4 s | 200 / 100 = 2.00 s |
| B, edit 20 | 100 × 1 s | 20 × 4 s | 180 / 80 = 2.25 s |
| B, 60 shared | 40 × 1 s | 20 × 4 s | 120 / 80 = 1.50 s |

**B goes first with private blocks. Sharing 60 units makes A the better victim.**

Equation 4 combines two savings. Multiply immediately freed space by the remaining tool time, then add the space saved by editing times the horizon over which that saving lasts. Divide by the original length minus the edit savings. The third row assumes B shares its first 60 units and edits a later unit. The benefit depends on actually applying the edit. In a separate timing model with a 9B model, 10.9 GiB and six seeds, changing only eviction order increased throughput 1.6% over least recently used eviction. The estimate of remaining time used the full replay trace. Test the ranking again using only past observations.

CARTA, §3.5, Eq. 4. Worked example. Eviction-only evaluation in Appendix E.3.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[Limitations and proposed tests](limitations.md#method-1)

<a id="slide-13"></a>

## 13 · CARTA · Does faster serving preserve task quality?

**PAPER + OUR ANALYSIS**

9B replay at 0.40 sessions/s and 10.9 GiB. A separate 27B test runs real continuations.

| Experiment | Metric | Baseline | CARTA |
| --- | --- | --- | --- |
| 9B vs. Concur | Requests/s | 4.51 | 5.78 |
| 9B vs. Concur | Cold returns | 0.0% | 5.7% |
| 27B vs. unmasked, all 106 | Resolved | 72.6% | 71.7% |
| 27B vs. unmasked, 70 held out | Resolved | 72.9% | 68.6% |

**The held-out change was −4.3 percentage points. Its 95% interval spans −13.0 to +3.6.**

The first two rows compare CARTA with Concur on the same engine using two seeds. A cold return finds less than 5% of the prompt cached. The two-seed throughput gain was 28.2%, compared with 24% over five seeds. The quality rows compare against uncompressed prompts. Of 106 branches from 49 SWE-bench Verified problems, 36 also trained the estimator. The quality experiment masked results at sampled times, which could differ from actual eviction times. The confidence interval on the 70 held-out branches cannot establish equivalent quality. Table 12 reports 4.7 extra repeat calls per 100 tool calls for the 27B model, with a 95% interval from 2.9 to 6.6.

Shi et al., CARTA, Table 2 and §5.5, App. H. Replay vs. Concur, quality vs. no compaction.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[Limitations and proposed tests](limitations.md#method-1)

<a id="slide-14"></a>

## 14 · Murakkab · Which tool can move to the CPU?

**PAPER · MEASUREMENTS**

Verify a student’s video solution against generated code in 30 s. Gemma uses four A100s.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Both on GPU | 4 + 2 = 6 A100s | Both branches finish within 30 s. |
| Both on CPU | 4 + 0 = 4 A100s | OmDet saturates the CPU. The job is late. |
| Whisper on CPU | 4 + 1 = 5 A100s | OmDet stays on GPU. Both finish on time. |

**Only Whisper moves to the CPU. Code generation overlaps the extra speech processing time.**

One branch reads a student’s solution from video while another generates reference code. Gemma-3-27B keeps four A100 GPUs throughout. Giving the object detector OmDet and speech recognizer Whisper one GPU each meets the deadline but leaves their dedicated GPUs underused. Moving only Whisper to the CPU lets the extra speech processing overlap with code generation. Changing the hardware or the time each tool needs could change which placement wins.

Chaudhry et al., OSDI 2026, §4.6, Fig. 12. Three measured placements.

[Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

[Limitations and proposed tests](limitations.md#method-2)

<a id="slide-15"></a>

## 15 · Murakkab · How does a workflow become a deployment plan?

**PAPER · SYSTEM DESIGN**

One mixed-integer program chooses the workflow, models, replica counts and traffic split.

| Decision | Input | Output |
| --- | --- | --- |
| Filter plans | Quality and latency targets | Feasible workflows |
| Size the pool | Peak load and GPU budget | Replica counts |
| Share replicas | Mean load and cost | Routing fractions |
| Handle bursts | Live load per replica | Extra capacity |

**The planner normally runs every hour. Autoscaling responds within seconds to minutes.**

A workflow profile records accuracy and token counts. A model profile records throughput, latency and cost by device and load. A single mixed-integer linear program makes the first three decisions together. It chooses a feasible workflow, sizes the model pool and allocates traffic. The planner normally runs every 60 minutes. Autoscaling reacts in seconds to minutes and large changes can trigger earlier replanning. More frequent moves may add setup time and lose cached work. The optimization does not explicitly estimate every waiting session’s next return or the harm caused by evicting its cache.

Chaudhry et al., OSDI 2026, §§3.3–3.4, Fig. 6 and §4.7. System design.

[Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

[Limitations and proposed tests](limitations.md#method-2)

<a id="slide-16"></a>

## 16 · Murakkab · How many GPUs does joint planning save?

**PAPER · TRACE ESTIMATE**

A 24-hour trace drives video QA and coding. Joint planning allows shared model instances.

| Policy | A100s | Energy (MWh) | Cost ($k) |
| --- | --- | --- | --- |
| LangGraph | 2,568 | 82.1 | 211.7 |
| LangGraph + autoscaling | 2,472 | 80.6 | 112.3 |
| Separate optimization | 1,164 | 27.7 | 57.2 |
| Joint optimization | 912 | 22.1 | 47.2 |

**Joint planning with sharing uses 252 fewer GPUs than separate plans, a 21.6% reduction.**

A 24-hour experiment mapped Azure chat and coding arrival times to video questions and code generation respectively. Accuracy came first for 70% of requests and latency for 30%. Both groups used the same “good” service tier. The first LangGraph configuration missed some latency targets. The second used the same autoscaling policy as Murakkab. Comparing the last two rows, joint placement reduced the GPU count by 21.6% and estimated cost from $57,224 to $47,238. These figures do not isolate the effect of evicting any one session’s KV.

Chaudhry et al., OSDI 2026, §§4.1 and 4.3, Table 2. Trace-based resource estimates.

[Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

[Limitations and proposed tests](limitations.md#method-2)

<a id="slide-17"></a>

## 17 · SymbioSys · Which step can use a smaller model?

**PAPER · OFFLINE SEARCH**

Three offline candidates for BrowseComp-Plus under congestion on the large model.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| All large | Quality 0.39, 109.0 s | Search, read, answer and review. |
| Medium for answer | Quality 0.40, 22.8 s | Use less reasoning to write the answer. |
| Stop rule | Quality 0.42, 16.0 s | Stop early if evidence is weak. |

**This search kept the large model for gathering evidence and cut work on the final answer.**

Figure 8 compares offline candidates when the large model is congested. First, the system learns the workflow structure from 20 tasks per application. It then introduces competing requests and tunes both the model and the amount of reasoning. In this example, the plan retains three searches and document reading to preserve evidence for the answer. The quality scores are training-task averages for different candidates. They cannot tell us the probability that a particular response is correct.

Du et al., SymbioSys v2, §3.4, Fig. 8. Reported offline search example.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[Limitations and proposed tests](limitations.md#method-3)

<a id="slide-18"></a>

## 18 · SymbioSys · How does an offline lesson affect a live task?

**PAPER + OUR ANALYSIS**

A composer builds a plan once, before the task starts.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Offline search | 20 tasks per app | Test operators with a large model. |
| Stress test | 1×, 2×, 4× latency | Learn which steps tolerate a smaller model. |
| New task | Input and preferences | Read the last 60 s of server statistics. |
| Execution | One JSON plan | A runtime executes the selected steps. |

**The composer can react to recent load. A burst after planning can make its choice stale.**

The offline search permits a drop of up to 0.05 in mean quality. One resulting guideline might preserve search quality and use a smaller model to write the answer. At runtime the system selects a plan for the current request. The three candidates shown were compared offline. Across six applications, training made 14,262 local calls and 164 calls to a teacher model. The reported $42.30 teacher bill excludes local inference costs.

SymbioSys v2, §§3.3–3.5, Figs. 7–8, Table 2.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[Limitations and proposed tests](limitations.md#method-3)

<a id="slide-19"></a>

## 19 · SymbioSys · How fast is the full workflow under load?

**PAPER · MEASUREMENTS**

Eight B200 GPUs serve 600 tasks in six benchmarks. Requests arrive over 300 s.

| System | Mean score | Mean time | p95 time |
| --- | --- | --- | --- |
| AFlow + large model | 62.8% | 205 s | 404 s |
| AFlow + HW-Router | 59.6% | 85 s | 270 s |
| Murakkab, capped search | 51.4% | 92 s | 310 s |
| SymbioSys | 66.1% | 34 s | 128 s |

**The score averages six metrics, including success rates and F1. It cannot count timely answers.**

Under one autoscaling policy, the authors evaluated 100 tasks on each of six benchmarks and averaged three runs. They weighted official metrics such as success rate and F1 equally. A task unfinished at 900 seconds received a score of zero and a time of 900 seconds. Completion time includes planning, queuing, model calls and tools. Murakkab had a profiling limit of 600 runs over 20 training tasks per benchmark. Mean quality cannot tell us how many individual tasks reached a correct answer before their deadline.

Du et al., SymbioSys v2, §4.1 and Table A9. Medium load, three GPU runs.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[Limitations and proposed tests](limitations.md#method-3)

<a id="slide-20"></a>

## 20 · SymbioSys · What does changing the workflow add?

**PAPER + OUR ANALYSIS**

At medium load, a composer uses the last 60 s of model statistics to plan each new task.

| Allowed changes | Quality | Mean time |
| --- | --- | --- |
| Stage I, large model only | 64% | 48 s |
| Model only | 61% | 35 s |
| Model + effort/prompt | 63% | 33 s |
| Without serving state | 64% | 43 s |
| Full workflow adaptation | 66% | 34 s |

**Full adaptation gained 3 quality points over the 33 s variant and took 1 s longer on average.**

For each live task, a medium-sized model reads the learned guidelines and recent load statistics once, then produces a structured plan in JSON. Under heavy load this step averaged 2.3 seconds, included in the reported time. Offline selection allows a mean quality drop of 0.05 over 20 tasks. Individual sessions can still fare worse when they return or when load changes abruptly. A one-second gap between rounded means does not establish a statistically reliable difference.

Du et al., SymbioSys v2, Tables 3–4 and Appendix F. Rounded medium-load means.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[Limitations and proposed tests](limitations.md#method-3)

<a id="slide-21"></a>

## 21 · AgentServeSim · How long does the evolved rule protect A’s KV?

**OUR TEACHING EXAMPLE**

A finishes at 4 s with 40,000 tokens. The tool usually takes 2 s. KV memory is 80% full.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| At 4 s | 2 s × 2 × 0.3 = 1.2 s | The rule protects A until 5.2 s. |
| At 5.5 s | A expired, B protected | A new request needs space and evicts A. |
| At 6 s | 4 s + 2 s = 6 s | A returns and must rebuild its prefix. |

**A could keep its cache past 5.2 s if no other request needed the space.**

This example applies the rule found by AgentServeSim’s policy search. Multiply the historical tool delay by a context-length factor and a free-space factor. Here, 40,000 divided by 20,000 gives two. The free fraction of 0.2 rises to the rule’s minimum of 0.3. A two-second tool delay therefore buys 1.2 seconds of priority protection. Expiration alone leaves the cache in place. If every entry is protected, even a protected entry can be evicted. If the first call ends at seven seconds, the same tool returns at nine.

Rajib et al., arXiv 2606.09613v3, §§3, 5.3, Eqs. 2, 5, 7. Worked example

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[Limitations and proposed tests](limitations.md#method-4)

<a id="slide-22"></a>

## 22 · AgentServeSim · Can protection change the order at queue entry?

**OUR TEACHING EXAMPLE**

Compare two arrivals. A has used 4 s for 20,000 tokens. B has used 1 s for 2,000.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| A protected | 2,000 + 600 − 2,000 = 600 | A gets a bonus for its protected prefix. |
| B uncached | 1,000 + 60 = 1,060 | The lower score wins, so A runs first. |
| A unprotected | 2,000 + 600 = 2,600 | B now runs first with the same score. |

**PLAS would run B first in both cases because B has received less service.**

This separate example compares queue priorities. PLAS, the baseline, favors programs that have received less cumulative service. The evolved rule takes 1,000 times the square root of service time, adds 0.03 per context token and subtracts 0.10 per token if the KV is protected. Equation 8 says the KV is resident, but the implementation in Appendix F checks its protection status. A still-resident cache can therefore lose priority. The two examples describe different states at queue entry. Neither requires changing a score while the request waits.

Rajib et al., arXiv 2606.09613v3, Eq. 8 and App. F, Listings 3–4. Worked example

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[Limitations and proposed tests](limitations.md#method-4)

<a id="slide-23"></a>

## 23 · AgentServeSim · Does cache protection help under both queue orders?

**PAPER · SIMULATION**

Handwritten rules in a 70B simulation. Two RTX PRO 6000s, 50 SWE-bench jobs at 0.02 jobs/s.

| KV policy | Scheduling | Mean job time vs. baseline |
| --- | --- | --- |
| LRU | First come, first served | 3,726 s baseline |
| Pressure-aware TTL | First come, first served | +0.4% |
| LRU | Least service first (PLAS) | −3.9% |
| Fixed TTL | Least service first (PLAS) | −3.0% |
| Pressure-aware TTL | Least service first (PLAS) | −5.0% |

**The same cache rule raises mean job time under FCFS and lowers it under PLAS.**

The simulator models Llama-3.1-70B split across two GPUs. The baseline serves requests in arrival order and evicts the least recently used cache entries first. Shortening the protection period as memory fills increased mean completion time by 0.4% under arrival order. With PLAS, the reduction against that same baseline grew from 3.9% to 5.0%. The additional cache benefit was 1.1% of baseline time. This hand-designed pressure rule is Equation 9 in Appendix E. Equation 7 is the learned rule that also depends on the tool.

Rajib et al., arXiv 2606.09613v3, §5.2, Table 1 and App. E. Simulation

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[Limitations and proposed tests](limitations.md#method-4)

<a id="slide-24"></a>

## 24 · AgentServeSim · How much did offline policy search save?

**PAPER · SIMULATION**

OpenEvolve ran 50 iterations per rule on 30 SWE-bench programs at 0.1 jobs/s, RTX 70B.

| Rule under test | Policy | Mean job time | Change vs. seed |
| --- | --- | --- | --- |
| Retention | Fixed TTL of 2 s | 2,534.3 s | Seed |
| Retention | Learned tool gaps | 2,522.7 s | −0.5% |
| Scheduling | PLAS | 2,619.4 s | Seed |
| Scheduling | Combined priority rule | 2,545.8 s | −2.8% |

**The two searches used different seeds. A joint policy still needs a paired GPU test.**

The median candidate took 19 minutes to evaluate on one CPU core. Among 48 cache-retention candidates, 40 differed in performance by at most 0.5%. A separate comparison with the vLLM inference engine used 20 single-instance settings with two seconds of protection and PLAS. On RTX hardware the relative error in mean job time reached 5.2%. Absolute timing error alone cannot show that a ranking reversed. Alternate the two policies on the same GPU and inputs to check the difference. The evolved priority also uses context size and the square root of service time.

Rajib et al., arXiv 2606.09613v3, §5.3, Table 2 and App. F. Separate simulations

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[Limitations and proposed tests](limitations.md#method-4)

<a id="slide-25"></a>

## 25 · AgentServeSim · What does the simulator recompute?

**PAPER + OUR ANALYSIS**

A program alternates model calls with tool waits. Its log fixes the amount of work per call.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Trace input | Prompt and output sizes | Keep the recorded tool gap. |
| At dispatch | Queue and KV state | Recompute waiting time and prefix hits. |
| Next call | Finish time + tool gap | Release a dependent call at its new time. |
| Search | Compare mean job time | Evaluate each code change on a CPU. |

**The simulator can move a recorded retry in time. It cannot tell if a new model would retry.**

The simulator tracks where each program runs, how much service it has received, its cached attention state and whether a tool is running. The policy cannot see future output lengths or tool delays. After a model call finishes, the simulator recomputes when its successor becomes ready. One CPU core took a median of 19 minutes per candidate. Across 20 single-instance comparisons with vLLM, maximum errors in mean job time reached 5.5% on B200 and 5.2% on RTX hardware.

AgentServeSim v3, Fig. 1, Eqs. 1–5, §§5.1 and 5.3. Trace-based simulation.

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[Limitations and proposed tests](limitations.md#method-4)

<a id="slide-26"></a>

## 26 · ShadowSched · How did 212 routing choices become one live test?

**PAPER · MEASUREMENTS**

On Qwen-Plus short, the team compared time to first token (TTFT) with the deployed router.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Offline search | 212 configurations | Replay past traffic and select one router. |
| 12 h shadow test | Mean −11%, p90 −25% | Simulate both on the same live requests. |
| 24 h live test | Mean −13%, p90 −27% | Two clusters per policy serve real traffic. |

**The simulator missed mean TTFT by less than 3% for both the incumbent and the tested candidate.**

The gateway copies arriving requests to virtual clusters running the current and candidate policies. First, compare simulated and measured time to first token for the current router. The default check uses five-minute means over six consecutive hours and requires mean absolute percentage error of at most 8%. In this case, the error stayed below 3% in a 12-hour validation. The two simulated policies then supply a predicted ranking. Engineers tested the selected candidate on live traffic by dividing four comparable clusters equally between policies. This live comparison verifies one candidate.

Wang et al., arXiv 2612.14428v1, §4, Fig. 8 and §6.2, Fig. 17. Shadow and live tests

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[Limitations and proposed tests](limitations.md#method-5)

<a id="slide-27"></a>

## 27 · ShadowSched · What did the coding agent change in the router?

**PAPER · SIMULATION**

A separate Qwen-Plus short experiment tested new router code against the tuned weights.

| Step | State | Consequence |
| --- | --- | --- |
| Queue estimate | Snapshot + recent arrivals | Count requests sent since the last update. |
| Prefill estimate | 16 points per 50 ms | Penalize a later predicted finish time. |
| One-day replay | Mean −8%, p95 −13% | Compare simulated TTFT with tuned weights. |

**The generated router code was tested only in simulation. The live trial used tuned weights.**

The baseline is the router with the tuned weights from the previous example. A coding agent estimated when each replica would finish processing the prompt from its waiting work and the number of uncached input tokens. It also counted requests sent since the last load report so stale queue data would matter less. The additional changes in mean and 95th-percentile latency came from a one-day simulation. At publication, this generated code had yet to run in production.

Wang et al., arXiv 2612.14428v1, §6.2, Fig. 20 and App. D, Alg. 1. Simulation

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[Limitations and proposed tests](limitations.md#method-5)

<a id="slide-28"></a>

## 28 · ShadowSched · Why can a burst defeat a calibrated simulator?

**PAPER + OUR ANALYSIS**

On Qwen3.8-Max, an engine bug forced requests to recompute prefixes as the queue grew.

| Observation | Reported value | What happened |
| --- | --- | --- |
| KV writes | 5–17% failed | Some prefixes disappeared. |
| Original simulator | 33% below actual | It missed the queue buildup. |
| After calibration | 48% error | It predicted the spike but missed its size. |

**A 1% service-rate error over 120 s of overload can shift estimated wait time by 1.2 s.**

This burst involved a different model. Engine checks for numerical problems skipped some KV writes, causing a backlog. Modeling those omissions reproduced the spike but left a 48% error in time to first token during the burst. When arrivals outpace service, even a small relative error in the service rate can create a growing error in predicted waiting time. Examine short overload periods separately from the full six-hour average.

Wang et al., arXiv 2612.14428v1, §6.3, Fig. 21. Production comparison and estimate

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[Limitations and proposed tests](limitations.md#method-5)

<a id="slide-29"></a>

## 29 · RSI-Scale · How does the search penalize a bad arrival order?

**OUR TEACHING EXAMPLE**

Each ratio compares output tokens per second with a fixed reference under the same order.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Candidate A | min(1.32, 0.98) = 0.98 | One slowdown sets the score for A. |
| Candidate B | √(1.04 × 1.09) ≈ 1.065 | Both improve. Use the geometric mean. |
| Held-out orders | Every ratio ≥ 1 | The total score must also beat the seed. |

**B wins this example. The score measures throughput for a fixed set of model calls.**

This worked example scores two arrival orders. A candidate must keep at least as many runnable calls waiting as there are replicas during the steady-state window. If any throughput ratio falls below one, use the lowest ratio. Otherwise use the geometric mean. After search, test on held-out orders. The overall score must beat the best initial policy, with no loss on any order. Replay preserves dependencies and input and output lengths. It cannot measure correctness if a different model chooses the wrong tool and retries.

Lan et al., arXiv 2612.40527v1, §§4.1, 5.2, Eq. 1 and Fig. 10. Worked example

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[Limitations and proposed tests](limitations.md#method-6)

<a id="slide-30"></a>

## 30 · RSI-Scale · How can a live session survive a policy change?

**PAPER · SYSTEM DESIGN**

With free KV space a rule can admit long prompts first, then favor short ones under pressure.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Replay | Past placements | Feed the new code the actual assignments. |
| Shadow | Live observations | Discard new decisions and check for faults. |
| Switch | Keep R2 for one more turn | Let the current call finish on R2. |

**The runtime keeps the previous policy ready to restore if the new code fails.**

A fast controller adjusts concurrency every four to five seconds. A separate language model reads diagnostics and rewrites policy code. To prepare a replacement, the system replays past placements to reconstruct state, then supplies live observations to check its behavior. Both checks discard the new policy’s decisions. Once all workers are ready, the system switches code between calls and leaves the first follow-up call on the previous replica. The first 12 search rounds took 18–25 minutes. Median incremental updates took 12–40 seconds. The switch itself took about 1.4–3.5 milliseconds. Figure 11 shows the reversed input-length order.

Lan et al., arXiv 2612.40527v1, §§4.3, 6.5, Fig. 7. Runtime and measured timings

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[Limitations and proposed tests](limitations.md#method-6)

<a id="slide-31"></a>

## 31 · RSI-Scale · Which planner wins when GPU roles change?

**PAPER · SIMULATION**

The simulator starts with 8 prefill and 8 decode replicas. Values are output tokens/s.

| Switch cost | Dynamo | Evolving Infra | RSI-Scale |
| --- | --- | --- | --- |
| 2 s | 765.8 | 862.0 | 854.4 |
| 6.2 s | 763.4 | 852.3 | 852.8 |
| 700 s | 713.0 | 824.2 | 830.4 |

**Evolving Infra leads at 2 s. At 6.2 s the two best planners differ by just 0.5 tokens/s.**

The table reports geometric mean output tokens per second across five workloads. A replica must finish outstanding requests before changing its role. Only a limited number of replicas can switch together. At a two-second switch cost, Evolving Infra leads. At 6.2 seconds, the two leading policies differ by just 0.5 tokens per second. This Sim-Scale experiment isolated role assignment. Real hardware tests would also have to account for restart time and the cost of moving KV.

Lan et al., arXiv 2612.40527v1, §6.3, Table 2. Simulated geometric mean in tokens/s

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[Limitations and proposed tests](limitations.md#method-6)

<a id="slide-32"></a>

## 32 · RSI-Scale · How much throughput did live updates add?

**PAPER · MEASUREMENTS**

Each SWE or Lean task branches into 24 rollouts on 64 nodes with limited KV memory.

| Policy | Output tokens/s | Comparison | Run status |
| --- | --- | --- | --- |
| Frozen policy | 12,437 | Same gateway | 15 min |
| Live updates | 18,170 | Same gateway | 15 min |
| llm-d | 13,816 | Other system | 15 min |
| ThunderAgent | 9,537 | Other system | Stopped at 674 s |

**With the same gateway, live updates lift throughput by 46.1%. Correctness remains unmeasured.**

Throughput counts output tokens from untruncated calls completed in the 15-minute window across both software-engineering tasks and Lean proofs. Live updates beat the initial policy held fixed in the same gateway by 46.1% and llm-d by 31.5%. The systems completed 2,938 and 608 software-engineering agents respectively. Several agents can tackle one problem, and completion alone says nothing about correctness. Median update time was 38.9 seconds. The 11% difference between code changes and parameter tuning came from a separate eight-node test with ample KV space and eight branches per task.

Lan et al., arXiv 2612.40527v1, §6.6, Table 4 and App. A, Table 5. Live cluster

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[Limitations and proposed tests](limitations.md#method-6)

<a id="slide-33"></a>

## 33 · SKILL-DISCO · What happens inside a single skill call?

**OUR EXAMPLE · PAPER METHOD**

An agent learns how to submit a new post from several successful WebArena sessions.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Find a pattern | Open, fill, submit | Extract common steps and branches. |
| Compile | A function with arguments | Look up the current field IDs. |
| Execute | One call, several actions | Inspect the page again after each action. |

**The number of model turns can fall even when the browser still does the same work.**

SKILL-DISCO extracts actions and conditions from successful runs. It turns them into a function that moves between defined states and takes parameters such as a title. At each step it looks up the current identifiers for controls such as Title and Submit. An unhandled exception or success below 30% after at least three calls triggers up to three rounds of revision. A page redesign can still change the meaning of a successful click.

Guo et al., Findings of EMNLP 2026, Fig. 2 and Listing 8. Simplified WebArena example.

[Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf)

[Limitations and proposed tests](limitations.md#method-7)

<a id="slide-34"></a>

## 34 · SKILL-DISCO · Do fewer model turns cost less?

**PAPER DATA + OUR CALCULATION**

GPT-4o with CodeAct on the held-out 406 WebArena episodes.

| Per episode | CodeAct | With skills | Change |
| --- | --- | --- | --- |
| Mean turns | 10.9 | 8.5 | −2.4 |
| Input tokens | 75,962 | 85,649 | +9,687 |
| Inference cost | $0.1435 | $0.1606 | +11.9% |
| Success rate | 20.0% | 22.9% | +2.9 points |

**The cost per episode rises. Dividing by the success rate gives about $0.72 vs. $0.70.**

The authors used the first 406 WebArena tasks to build skills and the remaining 406 to test them. Dividing mean cost by success rate approximates total inference cost divided by the number of successes, subject to rounding. It does not give the actual bill for any particular successful task. Under CodeAct, costs rose. Under ReAct in the same study, cost fell 1.1%. Separate the tokens spent describing skills from the rest of the prompt to explain the difference.

SKILL-DISCO, Tables 1, 3 and 5. Cost per success calculated from rounded means.

[Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf)

[Limitations and proposed tests](limitations.md#method-7)

<a id="slide-35"></a>

## 35 · Agent workloads · Should two CPU cores run only two tools?

**OUR EXAMPLE + PAPER DATA**

The experiment caps the number of concurrent tool calls at the CPU core count.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Two cores | A and B running | A third call waits for a slot. |
| CPU-heavy work | Less contention | HotpotQA finishes 3.23× faster. |
| Mixed work | Less overlap | SWE-bench takes 2.76× as long. |

**The same limit helps one workload and hurts another at 0.5 requests per second.**

The two-core machine illustrates the concurrency rule. The paper’s mean latency ratios use 0.5 requests per second and compare against ReAct with no cap on concurrent tools. A tool waiting for an external response can occupy a slot while its CPU is free. Limiting slots may therefore prevent useful overlap. Hold the CPU budget fixed and measure execution caps, core reassignment and time spent waiting for input or output separately.

Choi et al., Not All AI Agents Are Equal, §V-A, Fig. 5. Two-core sketch.

[Choi et al., Not All AI Agents Are Equal, arXiv 2609.19947](https://arxiv.org/abs/2609.19947)

[Limitations and proposed tests](limitations.md#method-8)

<a id="slide-36"></a>

## 36 · Mosaic · Which head groups need older KV?

**PAPER · METHOD AND RESULTS**

Mosaic keeps the first 64 tokens and the latest 256 on the GPU.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Classify | Streaming or retrieval | Some heads need older tokens. |
| Queue | Largest access first | An idle CPU or GPU takes the next group. |
| Combine | Merge attention results | Include the always-resident tokens. |

**At 128K, Mosaic decoded 3.4× as fast as Quest (16, 0.05). RULER scores were 24.94 vs. 24.63.**

Mosaic keeps attention keys and values for the first 64 and latest 256 tokens on the GPU. The rest reside in CPU memory. Predicted error and memory access determine each head’s block size and budget. Only groups sharing KV that include a retrieval head enter the shared queue. The study used Qwen2.5-7B-Instruct, batches of four, one A100 and 20 CPU cores for sparse attention. Speed is the reciprocal of latency per token. Quest used a fixed high-quality configuration. Across five lengths, Mosaic averaged 72.53 on RULER, 1.54 points below dense attention. Test contention with tools separately.

Yao et al., Mosaic, ATC 2026, §§4–6, Figs. 7–8 and Table 5.

[Yao et al., Mosaic, arXiv 2605.07719v3](https://arxiv.org/abs/2605.07719v3)

[Limitations and proposed tests](limitations.md#method-9)

<a id="slide-37"></a>

## 37 · OasisKV · Which blocks move before the next token?

**OUR EXAMPLE · PAPER METHOD**

With prefill and decode on different nodes, each head selects blocks for the next query.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Select | H0 picks AB, H1 picks GH | Rank blocks with compressed keys. |
| Remote to host | Fetch AB and GH | Fetch only blocks missing on the host. |
| Host to GPU | One packed page | Move only each head’s selected slice. |

**The host holds the union of selected blocks. The GPU receives a different slice per head.**

The host caches whole blocks while the remote store keeps the original prompt. The GPU selects the slices each attention head will use. At step t, a draft token approximates the next query so transfers for step t + 1 can start early. With K = 128 and 16 tokens per block, the GPU holds 2,048 selected tokens per head plus the current block of up to 16 tokens. Separate the quality cost of a prediction miss from transfer delay. A single-node setup skips remote transfers. After the initial load, each step can replace at most 5% of the budget by default, so some predicted blocks may stay out.

Xiao et al., OasisKV v2, §§3.2–3.3, Figs. 7–8.

[Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2)

[Limitations and proposed tests](limitations.md#method-10)

<a id="slide-38"></a>

## 38 · OasisKV · What changes when fewer blocks reach the GPU?

**PAPER DATA + OUR CALCULATION**

K is the number of retained blocks per head. Dense vLLM is the throughput baseline.

| Qwen3-8B | Dense | K = 192 | K = 128 | K = 64 |
| --- | --- | --- | --- | --- |
| Throughput ratio | 1.00× | 1.51× | 1.86× | 2.26× |
| AIME24 avg@32 | 76.04 | 76.67 | 75.52 | 71.67 |

**Reducing K from 192 to 64 raises throughput by about 50% and lowers the score by five points.**

Figure 11 varies the block budget K. The 2.26-fold throughput uses dense vLLM as the baseline. Comparing the two sparse settings directly, 2.26 divided by 1.51 gives about 1.50 times the throughput. The separate LongBench v2 comparison moves from 33.60 to 33.20 overall, but from 32.41 to 29.63 on long inputs. Check the long-input group before drawing conclusions from the overall mean.

OasisKV v2, Fig. 11 and Table 2. No additional speculative decoding.

[Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2)

[Limitations and proposed tests](limitations.md#method-10)

<a id="slide-39"></a>

## 39 · EvoRoute · Can the router learn from answer quality?

**PAPER + OUR ANALYSIS**

On GAIA Level 1, EvoRoute retrieves prior outcomes and samples a model for each step.

| Experience available | Score | Cost | Delay |
| --- | --- | --- | --- |
| No initial history | 69.81% | $29.50 | 6.30 h |
| Greedy selection | 76.50% | $29.80 | 6.40 h |
| Full EvoRoute | 83.02% | $26.50 | 6.10 h |

**The initial history matters. The full method scores 13.21 points above a cold start.**

EvoRoute records which model handled a step, whether it succeeded, the final answer’s correctness, cost and elapsed time. It retrieves relevant cases and uses Thompson sampling to draw plausible model outcomes from the evidence. The first row starts with no initial history, then updates as it runs. The second uses a greedy choice instead of sampling. The rows therefore differ in starting information as well as the selection rule. Measure the effects on other sessions sharing the same GPU separately.

Zhang et al., EvoRoute, Eqs. 5–6 and Table 3. GAIA Level 1 ablation.

[Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695)

[Limitations and proposed tests](limitations.md#method-11)

<a id="slide-40"></a>

## 40 · SHADOWPREFILL · Can the next model start with a warm cache?

**OUR EXAMPLE + PAPER DATA**

A router picks model A. Model B has spare time before the next turn.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Route | A serves this call | The router may choose B next. |
| Idle capacity | B prefills the context | Protect active calls and spill to host. |
| Next call | Switch to B | Reuse the cached prefix. Prefill the rest. |

**For S7/Q72, switch TTFT fell 65.9%. Total LLM time per task barely changed.**

When a switch finds a partially prepared prefix, the new model reuses that prefix and processes the rest. S7/Q72 pairs SWE-agent-LM-7B with Qwen2.5-72B. Comparing Harvest and No Shadow, 13% of calls switched models, and generating output dominated runtime. Section 5 simulates 22 model pairs. Section 6 replays recorded decisions on 16 H100 GPUs. Preparing another model’s KV depends on the spare time left by current requests. A policy that changes the routing path needs a separate test.

SHADOWPREFILL, §3.4 and §§5–6, Figs. 10–11, Table 5. Recorded routes on 16 H100s.

[Qiu et al., SHADOWPREFILL, arXiv 2611.13176](https://arxiv.org/abs/2611.13176)

[Limitations and proposed tests](limitations.md#method-12)

<a id="slide-41"></a>

## 41 · Tandem · Which program should the router favor?

**OUR TEACHING EXAMPLE**

The router and the worker both divide the uncached prompt length by the service weight.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Premium A | 800 / 2 = 400 | A has twice the weight. |
| Standard B | 300 / 1 = 300 | The lower score puts B first. |
| Warm A | 400 / 2 = 200 | A now goes first on this worker. |

**B wins above 600 uncached tokens for A. Below 600 A wins. Ties use arrival order.**

Tandem divides the prompt tokens missing on a GPU by the program’s service weight. Earlier arrivals break ties. These token counts illustrate two service classes. The router estimates work ahead, up to one batch behind and the incoming work itself. Different cache estimates can still give the same order. Tandem also limits admissions and uses program state to manage a shared CPU cache that receives evicted KV. At high load across two coding traces and two models, maximum completion time improved 1.8–4.9 times over the strongest baseline for that metric. This leaves correctness and stale cache information open. With Llama-3.1-8B, SWE-bench Pro and 80 concurrent programs over 180 minutes, shifting weights from equal to four to one cut the premium maximum by 13% and raised the standard maximum by 21% among completed programs.

Tandem, §§3–4 and §6.3, Figs. 8–9. Illustrative token counts and weights.

[Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344)

[Limitations and proposed tests](limitations.md#method-13)

<a id="slide-42"></a>

## 42 · Tandem · Which service class pays for higher priority?

**PAPER · MEASUREMENTS**

SWE-bench Pro with Llama-3.1-8B. The system runs 80 concurrent programs for 180 minutes.

| Longest completed program | Equal weights | Premium 4 to 1 | Change |
| --- | --- | --- | --- |
| Premium | 77.6 min | 67.2 min | −13% |
| Standard | 76.3 min | 92.3 min | +21% |
| Either class | 77.6 min | 92.3 min | +19% |

**The slowest completed program takes longer overall. Unfinished programs need a separate measure.**

The maximum completion time includes only programs that finished. A separate metric measures how long unfinished programs have already been in the system. At the end of the run, the oldest unfinished premium program had been present for 93.5 minutes with equal weights and 34.1 minutes with four-to-one weights. Check the mean and the worst wait in each class together.

Tandem, §6.3, Fig. 9. Weight sensitivity on the same workload.

[Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344)

[Limitations and proposed tests](limitations.md#method-13)

<a id="slide-43"></a>

## 43 · Unified AI Gateway · What does joint routing already cover?

**PAPER + OUR ANALYSIS**

Unified AI Gateway considers a model, an execution site and a cache action together.

| Stage | Action or value | What changes |
| --- | --- | --- |
| At arrival | Model and site | Check quality, cost and latency constraints. |
| KV action | Reuse or rebuild | Account for compatibility and transfer. |
| Background | Place or replicate | Prepare for subsequent requests. |
| Evaluation | Eight workload profiles | Analytical estimates of first-token time. |

**Can joint model and cache choices improve timely answers for other users on a shared GPU?**

Unified AI Gateway considers device, edge and cloud execution. It already combines model choice and KV management, so a novelty claim based on that combination alone would overlap with this framework. The authors estimated time to first token under eight analytical scenarios. These profiles need validation against actual traffic, and the calculated speedups still need deployment measurements.

Lu et al., Unified AI Gateway, arXiv 2609.06940, abstract. Analytical simulation.

[Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940)

[Limitations and proposed tests](limitations.md#method-14)

<a id="slide-44"></a>

## 44 · Evidence · When does an old execution trace still apply?

**OUR ANALYSIS**

A trace records one sequence of actions. Its reuse depends on what the new policy changes.

| Policy change | Can often reuse | Must recompute or observe |
| --- | --- | --- |
| Queue order | Fixed call lengths | Finish times and tool returns |
| Exact KV eviction | Same prompt and model | Rebuild work and timeouts |
| Masking or sparse KV | Input before the change | Evidence, answer and retries |
| Different model | Task and starting state | Tool arguments and next turns |

**Even exact KV recovery can change the tool path if the delay triggers a timeout.**

This classification is a guide to what a trace can tell us. The first two rows assume identical generated tokens and tools whose behavior does not change with time. In CARTA Table 12, the 27B model made 4.7 more repeat calls per 100 tool invocations than the uncompressed baseline, with a 95% interval of 2.9–6.6. OasisKV also changed measured scores. Restoring a missing cache, selecting sparse blocks and editing the input change different parts of the computation.

AgentServeSim, Eq. 2. CARTA, Table 12. OasisKV, Fig. 11. SymbioSys, Fig. 8.

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

<a id="slide-45"></a>

## 45 · Evidence · Can a perfect fit pick the wrong policy?

**OUR TEACHING EXAMPLE**

A numerical counterexample. Lower time to first token is better.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Current policy | 100 ms in both cases | The simulator fits the current policy. |
| Candidate | 95 ms in replay | The estimated gain is 5 ms. |
| Live candidate | 105 ms on hardware | The measured loss would be 5 ms. |

**Zero error on the current policy places no bound on the error of a new policy.**

Assume that only the candidate causes more simultaneous returns, adding 10 milliseconds. This arithmetic counterexample shows how a perfect fit for the current policy could still reverse a ranking. ShadowSched did not report this specific reversal. Conversely, average simulation error larger than the expected gain does not prove that the ordering is wrong. Use the same requests for each policy, compare the sign of the difference and measure the loss from selecting the wrong policy.

Constructed example for this survey. Compare ShadowSched, Figs. 17 and 21.

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

<a id="slide-46"></a>

## 46 · Evidence · What have the experiments established?

**PAPER + OUR ANALYSIS**

Each row compares alternatives inside one experiment. The metrics have different units.

| Study and evidence | Within-study comparison | Open question |
| --- | --- | --- |
| CARTA, replay | 4.51 vs. 5.78 requests/s | More solutions per hour? |
| Murakkab, estimate | 1,164 vs. 912 GPUs | Synchronized returns? |
| SymbioSys, GPUs | 63% in 33 s vs. 66% in 34 s | Who loses accuracy? |
| AgentServeSim, model | TTL vs. LRU depends on order | Same ranking on GPUs? |
| ShadowSched, live | p90 TTFT down 27% | Fewer late tasks? |
| RSI-Scale, live | 31.5% more tokens/s vs. llm-d | More correct completions? |

**None of these comparisons alone ranks the methods by correct tasks finished on time.**

Each row compares matched settings within one paper. CARTA used a two-seed replay, SymbioSys removed individual components under heavy load, and RSI-Scale ran on 64 nodes under memory pressure. Multiplying request throughput by an accuracy rate from a separate run discards the connection between speed and correctness. Record whether each individual job both finished on time and produced a correct answer.

CARTA T2, Murakkab T2, SymbioSys T4, AgentServeSim T1, ShadowSched F17, RSI-Scale T4.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

<a id="slide-47"></a>

## 47 · Open questions · Which experiments would settle the open questions?

**OUR PROPOSED TESTS**

These comparisons are proposed tests. The published studies use different workloads.

| Question | Matched comparison | What to measure |
| --- | --- | --- |
| Do calls change? | Paired live runs vs. predicted change | Retries and final answers |
| Does reuse help peers? | Vary retention at fixed capacity | Late jobs by user group |
| Can replay rank policies? | Paired runs on unseen loads | Wrong choices and GPU cost |
| Does rewriting help? | Tune weights vs. change code | Net gain after search costs |

**The main metric is the fraction of all arriving tasks answered correctly by their deadline.**

This is a proposed experiment. Split coding, tool-use and search traffic chronologically into search, calibration and final evaluation periods. Preserve groups that arrived together. Match models, memory and search budgets. Start each clock at initial arrival and divide timely correct answers by all arrivals, including cancellations and unfinished jobs. Report successes per hour and search cost separately. Run both policies live and compare their difference with the replay prediction. To isolate effects on peers, change only retention at fixed model and capacity, then vary capacity separately. Compare paired arrival groups on separate pools and compute confidence intervals over groups. These outcomes remain open.

Proposed controls based on the experiments above. No new GPU measurements.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[Limitations and proposed tests](limitations.md#method-15)

<a id="slide-48"></a>

## 48 · Open questions · What remains hard to measure?

**OUR ANALYSIS**

Changing a decision can change both the answer and the work that runs next.

| Missing evidence | Why it is missing | A useful check |
| --- | --- | --- |
| An untried model | Only the chosen reply is logged | Run a sample of alternatives |
| A displaced user | A route affects a shared pool | Compare whole arrival groups |
| A future workload | The policy saw earlier traffic | Hold out a later workload |
| A rejected policy | Replay chose which ones to test | Audit a random rejected sample |

**Which parts of a changed run must we execute again to trust the comparison?**

Start by identifying which changes can alter an answer and which costs can be recalculated from existing logs. When no one observes the results of unchosen models or rejected policies, there is no direct check on selection errors. Evaluating even a sample of these alternatives would help locate the blind spots. The remaining slides are supplementary material.

Synthesis and proposed checks. End of the main talk.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695) · [Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[Limitations and proposed tests](limitations.md#method-15)

<a id="slide-49"></a>

## 49 · Relay · What happens when a fifth user arrives?

**OUR EXPERIMENT · R6 EXAMPLE**

Two Qwen2.5 models run on separate RTX 4090s. Two users on each GPU wait for tools.

| Event | Block count | Memory pressure |
| --- | --- | --- |
| Waiting on 7B | 94 + 94 = 188 blocks | The GPU has 239 usable blocks. |
| New prompt | 2,192 ÷ 16 = 137 | Only 51 blocks are free. |
| Shortfall | 325 − 239 = 86 | At least 86 blocks must go. |

**One possible eviction takes 86 blocks from B. Its eight remaining blocks stay on the GPU.**

This appendix summarizes unpublished Relay R6 experiments. Each of two models, 1.5B and 7B, serves one SVAMP and one WikiSQL task. A new GSM8K job creates pressure only on the chosen device. Each pool offers 239 usable blocks out of 240. The diagram shows a minimum shortfall and one possible eviction pattern. A success requires valid tool arguments or intermediate computation and a correct final answer. Deadlines start when the new job is assigned. Existing users have 933 milliseconds on the small model or 965 milliseconds on the large one. The newcomer has 1,060 milliseconds.

Relay R6, §2.  Calculations use 16 tokens per block.   /   Our unpublished study

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[Limitations and proposed tests](limitations.md#method-16)

<a id="slide-50"></a>

## 50 · Relay · Who gains when the new user gets the 7B model?

**OUR EXPERIMENT · R6 GPU**

48 groups of five. Timely jobs pass both checks by the deadline measured from dispatch.

| Count | 1.5B route | 7B route | Change |
| --- | --- | --- | --- |
| Correct, any time | 128 / 240 | 140 / 240 | +12 |
| New users, timely | 20 / 48 | 31 / 48 | +11 |
| Peers, timely | 100 / 192 | 69 / 192 | −31 |
| All users, timely | 120 / 240 | 100 / 240 | −20 |

**The new users gain 11 timely answers. The other users lose 31.**

In R6 Table 1, existing users account for 36 + 64 timely correct answers on one route and 37 + 32 on the other. Newcomers gain 11, but the whole group loses 20. In another large-model comparison, a policy that knew the return order favored the later returner. Compared with protecting the earlier returner, full cache hits fell from 48 to 29 while timely correct answers rose from 32 to 50 out of 96. A live scheduler cannot assume it already knows which user will return first.

Relay R6, Table 1, arms SN and LN. Native eviction.   /   Our unpublished study

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[Limitations and proposed tests](limitations.md#method-16)

<a id="slide-51"></a>

## 51 · Relay · Does the routing penalty survive a larger cache?

**OUR EXPERIMENT · R6 GPU**

The larger pool ran later. The comparison covers 12 matched groups of five jobs.

| Pool and route | Timely peers | Timely arrivals | Total |
| --- | --- | --- | --- |
| 240 blocks, 1.5B | 30 / 48 | 2 / 12 | 32 / 60 |
| 240 blocks, 7B | 24 / 48 | 8 / 12 | 32 / 60 |
| 512 blocks, 1.5B | 31 / 48 | 2 / 12 | 33 / 60 |
| 512 blocks, 7B | 31 / 48 | 8 / 12 | 39 / 60 |

**At 512 blocks the peers tie. The 7B model wins by six answers.**

This comparison uses 60 matched jobs from the original 240. The larger cache restores the hits for all 48 existing jobs in this subset. The two capacities were tested at different times, so the results could reflect other changes between runs. Randomize the order of capacity settings and policy variants within each seed to separate these effects.

Relay R6, §3.1 and Fig. 2A. New-job counts derived by subtraction.   /   Our unpublished study

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[Limitations and proposed tests](limitations.md#method-16)

<a id="slide-52"></a>

## 52 · Relay · Does learning the return order improve results?

**OUR EXPERIMENT · R6 GPU**

A fresh run uses 36 groups of five. Route first chooses the model before allocating KV.

| Controller | 7B routes / 36 | Timely arrivals | Timely peers | Total / 180 |
| --- | --- | --- | --- | --- |
| Route first | 36 | 24 | 76 | 100 |
| Last order | 8 | 18 | 81 | 99 |
| Neutral | 15 | 19 | 78 | 97 |
| Relay | 13 | 19 | 78 | 97 |

**Relay ties the neutral rule and trails route first by three timely answers.**

In R6 Table 2, Relay updates transition probabilities but ties the equal-probability rule at 97 timely successes. Neutral sends 15 new jobs to the large model and Relay sends 13. Equal totals do not prove equivalent behavior. In a separate 240-job experiment in Table 3, joint decisions score 126 and sequential ones 122. Learning the return order leaves totals unchanged. For five policy-pair comparisons over 48 historical groups, Table 5 gives 41.94–48 expected paired checks in the worst arrangement to determine the exact sign of the net benefit for existing users. These counts apply to that audit and do not bound future GPU time in general.

Relay R6, Table 2. Fresh online deployment. Neutral assigns equal odds to each return order.   /   Our unpublished study

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[Limitations and proposed tests](limitations.md#method-16)

<a id="slide-53"></a>

## 53 · NetGenie · Which congestion signals should a rule use?

**PAPER + OUR ANALYSIS**

A WebRTC bitrate controller gets up to 1,200 LLM conversations per search.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Inner loop | Keep signals fixed | Test new bitrate rules on the same signals. |
| Outer loop | Revise the signals | Check which signals track available capacity. |
| Joint search | 1,200 conversations | Changing both at once gives mean QoE 0.23. |
| Nested search | 513 conversations | The two loops raise mean QoE to 0.50. |

**A simulator knows link capacity. Logs cannot show how an untried model would answer.**

NetGenie’s inner loop fixes congestion signals while changing the bitrate rule. The outer loop combines traces from several rules to see which signals track actual bandwidth. Figure 9a compares average quality of experience under two search methods. Live policy replacement requires separate evidence. For model routing, separate the requests used to generate candidates from the evaluation set and directly grade some responses from models the router passed over.

Xiao et al., arXiv 2612.15033 (2026), Fig. 9a

[Xiao et al., arXiv 2612.15033 (2026), Fig. 9a](https://arxiv.org/abs/2612.15033)

[Limitations and proposed tests](limitations.md#method-17)

<a id="slide-54"></a>

## 54 · LUMINA · Which GPU designs improve on the A100?

**PAPER + OUR ANALYSIS**

LLMCompass simulates one GPT-3 layer with a batch of 8 and 2,048 input tokens.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Reference | A100 | Estimate both latency and chip area. |
| Diagnosis | Vary resource budgets | Use the bottleneck to choose a design change. |
| Simulation | 20 candidates | Revise the rule when predictions miss. |
| Selection | 6 of 20 | Both latency and area beat the reference. |

**The six designs still need testing on other workloads and against real hardware.**

LUMINA used 16-bit floating-point computation and eight-way tensor parallelism. A language model examined simulator code and sensitivity to resource changes to propose designs. LLMCompass took about a week to evaluate 20 candidates. Six beat the A100 on both chip area and latency. The 17.5-fold result comes from a separate roofline model and measures how efficiently search finds good designs. Check whether the rankings hold across input lengths and batch sizes using an independent cost model and real hardware.

Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4

[Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4](https://arxiv.org/html/2603.05904v1)

[Limitations and proposed tests](limitations.md#method-18)

<a id="slide-55"></a>

## 55 · OptiFlow · Who decides when a GPU sends each chunk?

**PAPER + OUR ANALYSIS**

All-Gather on 32 A100 GPUs requires every GPU to receive all input chunks.

| Stage | Action or value | What changes |
| --- | --- | --- |
| LLM | Choose transfers | Specify which chunks each GPU should send. |
| Scheduler | Order the transfers | Compile a schedule that respects dependencies. |
| Hardware | Time the schedule | Use the measurements to revise the proposal. |
| Best case | 3.75× vs. NCCL | The gain depends on the test configuration. |

**A deployment must run the schedule often enough to recover the cost of the search.**

OptiFlow uses a language model to describe data movement in a specialized language. A deterministic scheduler sets execution order. Measurements guide later proposals while the model weights stay fixed. The reported speedups of 3.75 times over NCCL, 5.12 over TACCL and 3.28 over TE-CCL are individual maxima. Fix the message size and network topology, include the search time and calculate how often the chosen schedule must be reused before it pays off.

Long et al., APNet 2026, abstract

[Long et al., APNet 2026, abstract](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/)

[Limitations and proposed tests](limitations.md#method-19)

<a id="slide-56"></a>

## 56 · Tutel · How does a busy expert change the schedule?

**PAPER + OUR ANALYSIS**

In SwinV2-MoE, different batches send different numbers of tokens to each expert.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Routing | Count tokens | Find the busiest expert in this batch. |
| Execution | Adjust parallelism | Keep the tensor layout as the pipeline changes. |
| 64 GPUs | 429 vs. 835 images/s | Fairseq and Tutel on the same inference task. |
| 128 GPUs | 375 vs. 792 images/s | Tutel reaches 2.11× the Fairseq rate. |

**The full system includes faster communication. The table cannot isolate scheduling gains.**

Tutel adapts parallelism and pipelining to the number of tokens each expert must process while keeping its tensor layout. Table 7 reports inference throughput of 1.95 times Fairseq with 64 GPUs and 2.11 times with 128 GPUs. The reported 5.75-fold gain on 2,048 A100s covers a single mixture-of-experts layer. To isolate the scheduling effect, keep the communication kernels fixed and vary only the schedule.

Hwang et al., MLSys 2023, Fig. 1 and Table 7

[Hwang et al., MLSys 2023, Fig. 1 and Table 7](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf)

[Limitations and proposed tests](limitations.md#method-20)

<a id="slide-57"></a>

## 57 · SuperBench · How much testing does a GPU node need?

**PAPER + OUR ANALYSIS**

A 30-day simulation compares test time per node and mean time between incidents.

| Stage | Action or value | What changes |
| --- | --- | --- |
| No tests | 0 h of testing | Incidents occur 11.59 h apart on average. |
| All tests | 100.40 h of testing | Mean time between incidents rises to 236.26 h. |
| Selected tests | 7.96 h of testing | Risk and test cost guide the selection. |
| Outcome | 262.05 h apart | That is 1.11× the interval under full testing. |

**Longer uptime can raise the incident count. The selected tests saw more incidents.**

SuperBench’s selector uses each node’s risk and test cost to choose checks. The validator compares measurements with learned reference values. Table 4 reports a mean time between failures 22.61 times that with no tests and 1.11 times that with full testing. The simulation assumes full testing detects every defect. Selective testing averaged 4.79 failures, 0.16 more than full testing. A live comparison should use equal uptime and report detection of faults absent from training.

Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8

[Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8](https://www.usenix.org/system/files/atc24-xiong.pdf)

[Limitations and proposed tests](limitations.md#method-21)

<a id="slide-58"></a>

## 58 · ClickNP · Can a packet filter keep up with the link?

**PAPER + OUR ANALYSIS**

A programmable FPGA runs a chain of network functions on a 40 Gbps link.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Program | C-like modules | Connect packet processing stages in software. |
| Compilation | FPGA pipeline | Different stages can work on different packets. |
| Prototype | 40 Gbps | The pipeline keeps up across packet sizes. |

**Line rate leaves one question open. How much time does a policy change take?**

ClickNP splits repetitive operations such as packet filtering into modules that run as a pipeline on a programmable FPGA chip. The prototype reached the 40 Gbps line rate across packet sizes. To adapt this idea to an agent scheduler, measure branches and state updates left on the host. Compare the same policy on a CPU and an FPGA while increasing the update frequency and charging each reconfiguration to total time.

Li et al., SIGCOMM 2016, abstract

[Li et al., SIGCOMM 2016, abstract](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/)

[Limitations and proposed tests](limitations.md#method-22)

<a id="slide-59"></a>

## 59 · KV-Direct · How far can the network card take a lookup?

**PAPER + OUR ANALYSIS**

A client reads a key from a general-purpose in-memory key-value store.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Request | Remote lookup | A programmable network card handles the key. |
| Memory access | PCIe transfer | The card reads the value from host memory. |
| One card | Up to 180 million ops/s | The design overlaps memory accesses. |
| Ten cards | 1.22 billion ops/s | Aggregate rate on a single server. |

**Attention caches move different amounts of data. Compare bytes per lookup, too.**

KV-Direct deals with ordinary database keys and values. The network card accesses host memory directly. After CPU work drops, the bandwidth and latency of the PCIe connection matter. Match operation size and load before comparing the peak from one card with aggregate throughput across ten. For language model caches, hold PCIe bandwidth fixed and report transfer volume by block size alongside the 99th percentile of returning requests’ latency.

Li et al., SOSP 2017, abstract

[Li et al., SOSP 2017, abstract](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/)

[Limitations and proposed tests](limitations.md#method-23)

<a id="slide-60"></a>

## 60 · NetKernel · Can three gateways share fewer CPU cores?

**PAPER + OUR ANALYSIS**

The authors replayed traffic from three busy application gateways.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Separate stacks | 3 × 4 = 12 cores | Each VM reserves enough CPU for its own peak. |
| Applications | 3 × 1 = 3 cores | Move TCP work out of the guest VMs. |
| Shared TCP | 5 + 1 = 6 cores | Five run the stack. One runs CoreEngine. |
| Total | 3 + 6 = 9 cores | The same traffic needs 25% fewer cores. |

**Overlapping bursts leave less spare capacity for the gateways to share.**

NetKernel consolidates TCP network processing in a shared module across virtual machines. Each gateway previously reserved four cores for its own peak. A shared pool only has to handle the largest combined load of the three gateways. Figure 8 saved three cores in a replay of real traffic. To see when that advantage disappears, align the three peaks, hold total cores fixed and compare 99th-percentile latency under shared and isolated processing.

Niu et al., USENIX ATC 2020, §6.1, Fig. 8

[Niu et al., USENIX ATC 2020, §6.1, Fig. 8](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11)

[Limitations and proposed tests](limitations.md#method-24)

<a id="slide-61"></a>

## 61 · SmartSwitch · What can a switch safely let a policy change?

**PAPER + OUR ANALYSIS**

Azure uses SONiC DASH to run network services on a single T1 switch.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Specification | P4 behavior | Define the permitted packet operations. |
| Execution | Fixed DASH pipeline | Keep the processing stages in a fixed order. |
| Hardware | One T1 switch | Combine network and data processing units. |
| Deployment | 1.53 Tbps | Power efficiency is 1.8× the previous model’s. |

**A fixed pipeline limits what a new rule can express. Exceptions need a separate test.**

A P4 specification defines permitted behavior and a fixed DASH pipeline carries it out. The T1 switch integrates network and data processing units. The authors report 1.53 terabits per second of network-service throughput and about 1.8 times the previous generation’s energy efficiency. For an agent scheduler, first define which state and operations a generated rule may change. Measure the share of requests outside those limits and the resulting delay from exception handling.

Wu et al., NSDI 2026, abstract

[Wu et al., NSDI 2026, abstract](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng)

[Limitations and proposed tests](limitations.md#method-25)

<a id="slide-62"></a>

## 62 · Forerunner · When can an earlier execution be reused?

**PAPER + OUR ANALYSIS**

Forerunner tracked 13 million live Ethereum transactions before and after consensus.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Before consensus | Speculative execution | Run a transaction under possible states. |
| After consensus | Check constraints | Reuse a path if the actual state permits it. |
| Heard early | 8.39× faster | This subset covers 95.71% of transactions. |
| All transactions | 6.06× faster | The overall speedup includes unseen arrivals. |

**Reusing an agent response also requires checking whether its tool inputs have changed.**

Forerunner receives transactions early, executes them against several possible states and stores intermediate results with conditions for each path. It reuses a path only when the actual state satisfies its conditions. The 8.39-fold mean speedup covers transactions observed during propagation, while 6.06-fold covers all transactions. For agent workloads, change the tool-result version or the context and measure both incorrect reuse and the cost of checking conditions.

Chen et al., SOSP 2021, abstract

[Chen et al., SOSP 2021, abstract](https://www.microsoft.com/en-us/research/publication/forerunner-constraint-based-speculative-transaction-execution-for-ethereum/)

[Limitations and proposed tests](limitations.md#method-26)

<a id="slide-63"></a>

## 63 · EpiCoder · Which model writes better code on one try?

**PAPER + OUR ANALYSIS**

Greedy pass@1 for Qwen2.5-Coder-7B-Instruct and EpiCoder-Qwen-7B, respectively.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Training data | Function hierarchy | Extract a tree of features from source code. |
| New exercises | Vary subtree size | Generate tasks of different depth and breadth. |
| BigCodeBench | 20.3% vs. 27.7% | EpiCoder leads on the Hard Complete subset. |
| HumanEval+ | 84.1% vs. 82.3% | Qwen2.5-Coder now leads by 1.8 points. |

**The ranking changes by benchmark. Scheduler code needs its own tests for policy failures.**

EpiCoder extracts a hierarchy of functions from source code and varies the depth and breadth of subtrees to synthesize training tasks. In Table 1 it leads by 7.4 percentage points on BigCodeBench-Hard Complete but trails by 1.8 points on HumanEval+. Those scores tell us little about scheduling-code safety. Give each model the same generation budget, run the code under unseen memory limits and policy-recovery scenarios, and count the violations.

Wang et al., ICML 2025, Table 1

[Wang et al., ICML 2025, Table 1](https://arxiv.org/html/2501.04694v3)

[Limitations and proposed tests](limitations.md#method-27)
