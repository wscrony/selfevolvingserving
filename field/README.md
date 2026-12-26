# Who waits when a serving policy gets faster?

[Experiment video](https://selfserving.streamlit.app/?compare=field) · [Explore the results](https://selfserving.streamlit.app/?view=study&tab=overview) · [Five failed throughput checks](https://selfserving.streamlit.app/?view=study&tab=transfer) · [Switch and rollback](https://selfserving.streamlit.app/?view=study&tab=rollback) · [GPU results](https://selfserving.streamlit.app/?view=study&tab=gpu)

These are **our experiments**. We used external public records to test the decisions that each paper makes. Each comparison pairs the same work with a specific alternative. The objectives and baselines differ, so the rows do not establish a ranking of the systems. Only the first study has archived task grades. The GPU measurements isolate scheduling effects on model execution.

## What did we implement?

| Paper and decision | Outside the paper’s reported suite | What we ran | A failure and a counterexample to overgeneralization |
|---|---|---|---|
| [Du et al., SymbioSys, §3.4 and Table A1](https://arxiv.org/html/2612.32668v2) · workflow and model selection | SWE-bench Verified and Multilingual, airline and retail trajectories | [Pinned author functions, paired archived grades, and our whole-workflow adapter](sym/) | On 91 new Verified repairs the selected alternative lost 15 solves and gained 8. Across 240 switches on overlapping splits its mean change was **+1.46 points**. A single small calibration set can mislead in either direction. |
| [Rajib et al., AgentServeSim, Eq. 8 and Appendix A](https://arxiv.org/pdf/2606.09613v3) · next request | FreeInference, AgentTrace, Exgentic | [Our priority implementation, 50 candidates and pressure controls](agent/) | The July mean fell 11.20% against PLAS, yet 526 of 3,170 jobs took over 20% longer. Large retail losses disappear when we halve the assumed reusable prefix. |
| [Wang et al., ShadowSched, §§4–6](https://arxiv.org/html/2612.14428v1) · route the next prompt | Mooncake Conversation and ToolAgent, BurstGPT and independent agent records | [Router search, shadow scoring and a shortened validation check](shadow/) | Of 49 newly late ToolAgent prompts, 48 had no timely immediate route after earlier decisions. Meanwhile 690 recovered. A stronger incumbent was retained in both main Mooncake runs. |
| [Lan et al., RSI-Scale, §§4–6, Tables 1 and 3](https://arxiv.org/pdf/2612.40527v1) · choose and switch a serving rule | FreeInference, MBPP and NL2Bash | [Our admission, placement, validation, switching and rollback replay](rsi/) plus [one GPU](gpu/) | Later work failed the same score in 5 of 34 eligible groups. 29 passed. Another 31 lacked a valid window. In a different burst test, 315 jobs took over twice as long, while 699 finished in under half. |

We compared workload names and release provenance with the reported paper evaluations. This cannot exclude overlap with undisclosed private data or pretraining. In particular, the additional τ² GPU measurements come from a benchmark family also used by RSI-Scale. We label them separately. The external logs contain both genuine user activity and recorded benchmark executions. Only FreeInference supplies the human-driven user turns in our main throughput study.

**Implementation limits.** We did not run four complete production systems. SymbioSys uses audited decision functions from the authors. The other three experiments are independent reimplementations of published decisions. We found no complete public release for these three systems in our paper and repository search. We supply candidates and service models, without proprietary traces, a teacher or an LLM code writer, the original runtime controllers, or a multi-GPU production deployment. We never use held-out outcomes to select the policy. The diagnosis examples, control settings and subgroup analyses were selected after testing. Read each method's protocol before interpreting its numbers.

## Three different questions for RSI-Scale

**Does the same score transfer?** A shuffled input does not guarantee a different schedule. In 62 of 65 changes the candidate admitted jobs in exactly one order across four shuffles. The [timing audit](rsi/audit.md) uses four waves and waits until the calibration data exist. [All five failed checks](rsi/reversals.md) show the effect of changing order, concurrency or placement. August 34 went from +30.61% on calibration to −14.85% on later work relative to the seed. These are group scores, not full-run throughput.

**Who benefits?** In the [simultaneous-arrival stress test](rsi/README.md), changing the stop point from 90% of output to the final token reduced mean throughput improvement from 12.91% to 1.21%. The final rate’s descriptive 95% interval spans zero. [Among the longest initial prompts](rsi/strata.md), 131/520 took over twice as long compared with 12/520 of the shortest. Restoring FIFO reduced the longest group count to 13. With recorded gaps and a calibration cutoff, **202 of 2,080 evaluations** exceeded twice the old time and **423** took less than half. On seven changed coding groups there was no difference under recorded spacing. These are different test designs, with different populations.

**Can aggregate output protect one job?** In July group 7, job 6 finished in 697.38 s under the seed, 4,782.58 s after the switch, and 863.31 s when only the admission order was restored. In the changed run cumulative output never trailed the seed, even between checks. [Our alarm](rsi/rollback.md) cannot flag this case. A rolling-rate monitor may behave differently. The paper optimizes offline generation and reports a real rollback mechanism. A bound on each user's wait is an additional research question. No customer deadlines, incident rate or live service violations were measured.

## Independent execution check

A [clean GitHub runner](https://github.com/wscrony/selfevolvingserving/actions/runs/51962401076) verified the numeric projection digest, ran the four sets of unit checks and regenerated the rolling search, job outcomes, eligibility audit, prompt-length analysis, scoring reversals, rollback study and cumulative-output plot. The counts matched [the asserted results](verify.py). The GPU check reads saved timing records and does not repeat CUDA execution on the CPU runner. The second coding task, MBPP, uses a frozen FreeInference rule for the GPU transfer test. Its CPU experiment uses local selection.

## Data and reproducibility

- [FreeInference](https://huggingface.co/datasets/harvardMadsys/freeinference_agentic_trace) supplies 8,559 multi-call turns with 139,780 calls. We chose the three largest compressed daily files for July and for August. We separate user turns, drop missing, single-call and overlapping records, and infer adjacent prefix reuse from matching block identifiers. A turn is the unit of scheduling. Sessions or users may recur. These six days do not form a random sample.
- [AgentTrace](https://huggingface.co/datasets/pagarsky/agent-trace) supplies 1,396 recorded programming and command tasks across two model sizes. We approximate between-call gaps by summing tool spans in order. [Exgentic](https://huggingface.co/datasets/Exgentic/agent-llm-traces) supplies 1,077 eligible multi-call benchmark runs. Gaps can include unrelated waits. Where exact prefix identity is unavailable, reuse is an assumption.
- [Source revisions and exclusion counts](cohorts.json) · [Input projection](prepare.py) · [Original processing job](https://github.com/wscrony/selfevolvingserving/actions/runs/51956516199). The projection keeps numeric call sizes and timing. The source archives, prompts and responses are omitted. The SymbioSys and ShadowSched studies also acquire separate, pinned data as documented in their directories.
- Use Python 3.11+ on an internet-connected host with sufficient temporary storage. Run the following from the repository root. GPU timings are replayable from measured files without hardware. Fresh timing requires the [CUDA instructions](gpu/README.md).
  
```sh
python -m pip install numpy pyarrow orjson zstandard
python field/prepare.py
python field/sym/run.py
python field/sym/paired.py
python field/sym/gate_bound.py
python field/sym/plan.py
python field/agent/run.py
python field/agent/confirm.py
python field/shadow/run.py
python field/shadow/ablation.py
python field/shadow/demand.py
python field/shadow/ties.py
python field/shadow/cohorts.py
python field/shadow/inspect_case.py
python field/rsi/run.py
python field/rsi/rolling.py
python field/rsi/effects.py
python field/rsi/audit.py
python field/rsi/strata.py
python field/rsi/reversals.py
python field/rsi/rollback.py
python field/rsi/trajectory.py
python field/gpu/analyze.py
python field/gpu/check.py
python field/gpu/tabulate.py
python field/verify.py
```

## Media

[Script source](narrative.py) · [Bilingual cues](script.json) · [Interactive results](explorer.html) · [Renderer](film.py) · [Timeline checks](splice.py)

The new film starts at **1:50:25** in chapter 46 of the lecture, following the earlier illustrative case. The lecture retains 63 numbered chapters. Experiment views select precomputed results. Choosing a block or an alarm period does not start a GPU or train a model.
