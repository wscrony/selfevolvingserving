# What can a one-GPU test establish?

We ran actual forward passes on one **NVIDIA GeForce RTX 4090** using [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B/tree/c1899de289a04d12100db370d81485cdf75e47ca), BF16, PyTorch 2.8.0.dev20250319+cu128 and Transformers 4.57.3. We timed a small admission test inspired by [RSI-Scale §5.2](https://arxiv.org/pdf/2612.40527v1). The full serving system, routing, policy generation by an LLM, live deployment, response quality and multi-turn computation are outside this microbenchmark.

## Where do lengths come from?

Only input and output lengths of final model calls are used. Synthetic token IDs avoid transmitting text. The prefix is recomputed for every call. We take the leading eligible records in the extraction order of the [public projection](../prepare.py). Results are conditional on this short-output filter. The Qwen model generates tokens greedily for a fixed number of steps. Content is never evaluated.

| Family | Maximum input | Output range | Interpretation |
|---|---:|---:|---|
| FreeInference | 24,576 | 8–128 | Separate public workload, short end of its input distribution |
| NL2Bash | 8,192 | 8–256 | AgentTrace code execution logs |
| MBPP | 8,192 | 8–512 | AgentTrace code execution logs |
| τ² airline and retail | 8,192 | 8–128 | Independent recordings from a benchmark family also evaluated in RSI-Scale |

## What exactly is timed?

All 16 calls wait at time zero. First-in, first-out (FIFO), shortest prompt first and longest prompt first pack batches of four. Left padding extends inputs to the longest in each batch. Decoding continues until its longest output is complete. We charge this work, count only useful output, and record each call's completion at its own requested length. Per-token GPU synchronization, PyTorch dispatch, tensor creation and batch transitions are included. This setup has no continuous batching. The same lengths underlie each paired run. Changing positions in a batch can change padding overhead as well as waiting time.

For the four local selection tests, training and validation use the same first 16 calls and five shuffled orders, with policy timing order shuffled separately. We count useful tokens during 5–35% of the FIFO preview duration for two search orders and 5–50% for three validation orders. A call must still be waiting for admission at window end. A zero or missing rate cannot qualify. The score is the worst rate ratio if any order loses to FIFO, otherwise the geometric mean. We require a positive search score and validation score above one. The best eligible score determines the policy. **If FIFO stays in place the timed alternative is diagnostic only.** Sorting a queue of equal release times can cancel an input shuffle. The measurements do not constitute five independent workloads.

**MBPP is a separate transfer test.** We originally planned local selection for this cohort too. Measured decode time on NL2Bash indicated that an entire second search would exceed the remaining single-GPU session. We stopped that uncompleted search before seeing any MBPP scores. We froze the short-first winner from FreeInference and measured it on MBPP. Two FIFO calibration orders on 16 MBPP calls set budgets only. The later calls enter the same paired evaluation. There is no local promotion claim. [transfer.py](transfer.py) runs this variant.

For each later group of 16, we alternate which policy runs first, then reverse the order. Per-job seconds are paired means of the two runs. For each block and policy we average its two rates, then aggregate block rates via the useful-token-weighted harmonic mean. Rate to 90% stops at the first token step reaching 90% of useful output. Rate to finish includes the entire tail. The experimental deadline is a percentile of the pooled 32 FIFO completion observations in the two search runs. No customer deadline appears in the traces. Two timing repeats provide a direction check and are insufficient for precise latency claims.

## Reproduce

The [size list](all_sizes.json) and [raw measurements](.) let readers regenerate summaries offline. Use Python 3.11 or later. A full data refresh also needs the input projection described [above](../README.md).

```sh
python field/gpu/analyze.py
python field/gpu/check.py
python field/gpu/tabulate.py
```

For new timings run the following on an isolated CUDA host from the repository root with a matching PyTorch build and Transformers 4.57.3. The original unchunked implementation ran out of memory on long FreeInference inputs. We discarded that attempt and bounded prefill chunks to 2,048 in the external-workload run. Comparisons are always within one implementation. Run in a fresh checkout or preserve the original raw files separately before rerunning.

```sh
python field/gpu/sample_calls.py
python field/gpu/original.py
mv field/gpu/raw.json field/gpu/raw_overlap.json
python field/gpu/measure.py
mv field/gpu/raw.json field/gpu/raw_chunk.json
python field/gpu/transfer.py
mv field/gpu/raw.json field/gpu/raw_transfer.json
python field/gpu/analyze.py
python field/gpu/check.py
python field/gpu/tabulate.py
```

## Paired results

[Individual calls](calls.csv) · [Aggregate changes and repeated measurements](outcomes.csv) · [All budgets and batches](summary.json)

A positive rate means higher throughput through completion. A positive time means a longer mean wait to finish. Each cell counts a held-out call once. Two runs per policy use opposite timing order. The last column counts calls exceeding 2× in **each** repeat. Do not combine timing results from selected rules, rejected alternatives and transferred rules into a deployment statistic.

| Cohort | Rule | Status | Calls | Full rate | Mean time | Over 2× | Under half | 2× in both |
|---|---|---|---:|---:|---:|---:|---:|---:|
| FreeInference | short first | selected | 64 | +22.26% | -41.55% | 8 | 31 | 8 |
| nl2bash | long first | selected | 32 | +2.38% | -1.45% | 7 | 6 | 7 |
| tau2_airline | long first | selected | 48 | +3.07% | +7.50% | 16 | 12 | 16 |
| tau2_retail | long first | rejected diagnostic | 80 | +9.84% | +13.42% | 27 | 12 | 27 |
| mbpp | short first | external transfer | 32 | +2.23% | -2.78% | 5 | 7 | 5 |

**FreeInference call 34.** Its 15,591 input and 19 output tokens put it in batch one under FIFO. Sorting put it in batch four. It waited 12.84 s before that batch even started, then ran in a batch padded to 23,127 input positions. Its time grew from 3.85 to 19.68 s. The two observed ratios were 5.10× and 5.11×. No call in either arm exceeded the calibration 90th percentile of 53.32 s. Using the median calibration time instead, 25 late calls became six, with three newly late and 22 rescued. This illustrates why the answer depends on the service requirement.

Across all 64 FreeInference calls, input positions including padding fell from 1,062,596 to 832,592. The total number of decode slots grew slightly from 5,588 to 5,644. Useful tokens were unchanged. The full-output gain was 22.33% in the first repeat and 22.18% in the reverse timing order. The small synthetic-token measurement is not an estimate of interactive production latency.
