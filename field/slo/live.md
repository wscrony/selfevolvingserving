# One GPU, four arrival spacings

[Replay any measured call](https://selfserving.streamlit.app/?view=study&tab=live) · [Raw token clocks](live_gpu.json) · [Measured rates](live_summary.json) · [Shared-clock sensitivity](live_control.json)

**A faster batch can still give a user a slower first response.** In the airline burst, placing the longest prompts first increases throughput by 7.61% and reduces jointly timely executions from 16 to 8 of 32. Requiring both policies to meet both streaming criteria on all measured calls instead gives 72.95 → 72.83 useful tokens/s. They then admit exactly the same groups. Two passes cannot distinguish that 0.17% difference from timing variation.

## What ran

One NVIDIA GeForce RTX 4090 ran Qwen3-0.6B in BF16, PyTorch 2.8.0+cu128, Transformers 4.57.3, SDPA. [The measured script](live_gpu.py) pins the model revision, limits prefill chunks to 2,048 tokens and synchronizes each generated step. The input and output sizes are from the earlier [public length projection](../gpu/all_sizes.json). We used synthetic IDs and greedy generation to fixed lengths. All useful tokens count through the last completion, even if late. The test measures neither answer quality nor production network latency.

The test isolates one ordering decision inspired by [RSI-Scale §5.2](https://arxiv.org/pdf/2612.40527v1). We use the previously selected rule for each family, without a new search. FreeInference uses short prompts first. NL2Bash and τ² airline use long prompts first. The latter is a benchmark family present in the paper. The first 16 eligible lengths in each family calibrate the spacing. We take the next 16 final calls as held-out relative to that selection. These are reused from the earlier evaluation. They are a small filtered sample, not new independent users. We never send user text to the GPU.

For each workload, let T be the wall time for FIFO on 16 calibration calls. Release four waves of four calls at times 0, gT/4, gT/2 and 3gT/4 for g in {0, 0.5, 1, 1.5}. If fewer than four calls are available, advance the logical clock to the next four. Once the GPU is free, rank only waiting calls, take four and measure their forward passes. Batches close until their longest output completes. Each call finishes at its own token count. Idle time enters the rate denominator. We did not model changing tool paths, online networking, the full distributed controller or continuous batching.

The two orders run in alternating sequence in two repetitions. This gives 48 distinct length records × 4 spacings × 2 orders × 2 repetitions = **768 call executions**, plus calibration and warm-up. Each cell below pools the two repetitions for the corresponding order and gap. The two orders use the same log, not the same generated answers. The timing script records the first token and each later step. TTFT includes waiting and prefill. Per-call TPOT equals (last-token time − first-token time) / (output length − 1).

## The same number of completions

Each result uses the fastest tested spacing per order that finishes all 32 executions on time. Different policies may need different spacings. This common count is reachable for both orders on the 30-second screen in all three workloads. It is a sample result, not a claim of 100% future reliability.

| Workload | Deadline | FIFO gap → selected gap | FIFO → selected tokens/s | Change |
|---|---|---:|---:|---:|
| FreeInference | Finish <30 s | 0.5 → 0 | 19.444 → 23.135 | +18.98% |
| NL2Bash | Finish <30 s | 1 → 1 | 93.988 → 94.312 | +0.34% |
| τ² airline | Finish <30 s | 1 → 0 | 72.951 → 76.496 | +4.86% |
| FreeInference | TTFT <2 s and TPOT ≤35 ms | No common load pair | — | Unavailable |
| NL2Bash | TTFT <2 s and TPOT ≤35 ms | 1.5 → 1 | 68.695 → 94.312 | +37.29%¹ |
| τ² airline | TTFT <2 s and TPOT ≤35 ms | 1 → 1 | 72.951 → 72.825 | −0.17% |

¹ **The NL2Bash streaming figure is unstable.** At gap 1, batch membership is identical in both orders. Four FIFO calls miss in one repetition, averaging 35.59–35.74 ms per later token. All pass in the other repetition. At gap 1.5 it is the selected rule that misses four. The 100% condition forces FIFO to the much wider gap. A sub-millisecond difference and a coarse grid create an apparent 37.29% gain. It cannot be attributed to better queue ordering. At a 90% exact expected joint share the measured mixture gives +8.28%. With the same arrival spacing of 1 the raw throughput change is only +0.34%.

The FreeInference ordering benefit is tied to the burst. At gap 0, 22 → 32 calls finish under 30 seconds. At the common gap 0.5, 32 → 32 finish under 30 seconds and the rate improves by only 2.07%. At gaps 1 and 1.5 the membership and rate are nearly identical. On the joint streaming test, across all four spacings FIFO never passes an execution, and the selected rule passes at most 8 of 32. No 90% comparison is possible.

## Individual outcomes and timing controls

For NL2Bash at gap zero, both orders pass 28/32 on the 30-second criterion, but four formerly timely executions miss and four recover. Both pass 8/32 on the joint streaming criterion, with six losses and six recoveries. In repetition 1, call 1 changes from batch 1 to batch 4. Its first token arrives at 0.14 → 23.58 s, even though its later tokens meet the speed threshold in both orders. The [interactive page](https://selfserving.streamlit.app/?view=study&tab=live) lets readers select both repetitions and any call.

The [shared-clock check](live_control.py) pools measured per-token times of identical sets of four calls, ignoring row order. It separately replays both schedules. An unseen group excludes the spacing for both policies. Coverage is 4/4, 3/4 and 4/4 for FreeInference, NL2Bash and airline. At spacings 1 and 1.5 both rules have identical groups in all three workloads. With a common clock per group, the rate differences there are exactly zero. This removes both noise and any genuine effect of row order. It cannot separate them.

The [GitLab generation threshold](https://runbooks.gitlab.com/ai-gateway/code-suggestions/) and [Huawei xDeepServe thresholds](https://arxiv.org/html/2508.02520v6) are external comparison criteria. The 90/95/99/100% targets are ours. The [multi-turn CPU comparison](populations.md) uses longer tasks, paired scheduler decisions and a different clock. Its rates cannot be combined with this one-GPU study.

## Verification

From the repository root, run the following commands to audit stored measurements without a GPU.

```sh
python3 field/slo/live_analyze.py -o /tmp/verified.json
python3 field/slo/live_control.py -o /tmp/shared.json
```

The verifier recomputes waiting queues, eligibility, all first and final tokens, latency over the remaining tokens, deadline outcomes, both repetitions and mixtures. It rejects incomplete data. To repeat the hardware run on an existing GPU, use a separate output path.

```sh
python3 -u field/slo/live_gpu.py --blocks 1 --repeats 2 --loads 0 0.5 1 1.5 --seconds 2820 --out /tmp/new-timings.json
python3 field/slo/live_analyze.py /tmp/new-timings.json -o /tmp/new-results.json
```
