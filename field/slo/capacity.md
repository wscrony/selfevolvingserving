# How many tokens per second survive a common service target?

Our independent CPU replay changes only the spacing between arrivals. We measure the highest completed output rate on the tested grid for each arm at a common minimum share of timely calls. Their realized shares can differ. This is an offline capacity sweep. The baseline and candidate for each block were frozen before this sweep.

Read each rate cell as useful output tokens/s, timely calls divided by all calls, and the multiplier on recorded gaps. Smaller multipliers offer work faster. A star means the unconstrained peak already qualifies. “Infeasible” means no tested load met the floor. A dash means the gain cannot be calculated. The final column compares both rules at the same eligible load that maximizes the seed rate, with newly late and rescued calls in that order.

## Mooncake Conversation

25 blocks, 24 policy changes, 800 held-out requests and 265,268 output tokens. The trace has 706 repeated release timestamps within blocks and 3 one-token responses.

The starting grid and the two refined grids have 170, 170, 170 points.

### First token <2 s and TPOT ≤35 ms

Even with zero waiting, at most 424/800 (53.00%) can qualify in this model. Original ties bound this count at 358/800 (44.75%) or fewer. Across the grid the most timely calls were 102 for the seed and 197 for the selected policy.

| Required share | Seed | Selected policy | Peak change | Same load change · lost / saved |
|---|---|---|---|---|
| 90% | Infeasible | Infeasible | — | — |
| 95% | Infeasible | Infeasible | — | — |
| 99% | Infeasible | Infeasible | — | — |

### Completion <30 s

Even with zero waiting, at most 795/800 (99.38%) can qualify in this model. Original ties bound this count at 699/800 (87.38%) or fewer. Across the grid the most timely calls were 595 for the seed and 653 for the selected policy.

| Required share | Seed | Selected policy | Peak change | Same load change · lost / saved |
|---|---|---|---|---|
| 90% | Infeasible | Infeasible | — | — |
| 95% | Infeasible | Infeasible | — | — |
| 99% | Infeasible | Infeasible | — | — |

## Mooncake ToolAgent

45 blocks, 12 policy changes, 1,440 held-out requests and 251,612 output tokens. The trace has 1344 repeated release timestamps within blocks and 9 one-token responses.

The starting grid and the two refined grids have 170, 170, 170 points.

### First token <2 s and TPOT ≤35 ms

Even with zero waiting, at most 1,118/1,440 (77.64%) can qualify in this model. Original ties bound this count at 430/1,440 (29.86%) or fewer. Across the grid the most timely calls were 153 for the seed and 160 for the selected policy.

| Required share | Seed | Selected policy | Peak change | Same load change · lost / saved |
|---|---|---|---|---|
| 90% | Infeasible | Infeasible | — | — |
| 95% | Infeasible | Infeasible | — | — |
| 99% | Infeasible | Infeasible | — | — |

### Completion <30 s

Even with zero waiting, at most 1,433/1,440 (99.51%) can qualify in this model. Original ties bound this count at 1,295/1,440 (89.93%) or fewer. Across the grid the most timely calls were 1,048 for the seed and 1,060 for the selected policy.

| Required share | Seed | Selected policy | Peak change | Same load change · lost / saved |
|---|---|---|---|---|
| 90% | Infeasible | Infeasible | — | — |
| 95% | Infeasible | Infeasible | — | — |
| 99% | Infeasible | Infeasible | — | — |

## BurstGPT

272 blocks, 197 policy changes, 8,704 held-out requests and 2,302,165 output tokens. The trace has 355 repeated release timestamps within blocks and 9 one-token responses.

The starting grid and the two refined grids have 170, 365, 590 points.

### First token <2 s and TPOT ≤35 ms

Even with zero waiting, at most 8,704/8,704 (100.00%) can qualify in this model. Original ties bound this count at 8,704/8,704 (100.00%) or fewer. Across the grid the most timely calls were 8,698 for the seed and 8,698 for the selected policy.

| Required share | Seed | Selected policy | Peak change | Same load change · lost / saved |
|---|---|---|---|---|
| 90% | 24.660 · 7,834/8,704 (90.00%) · ×0.23406 | 24.670 · 7,835/8,704 (90.02%) · ×0.23395 | +0.038% | -0.008% · 52 / 55 |
| 95% | 16.885 · 8,269/8,704 (95.00%) · ×0.3438 | 16.884 · 8,269/8,704 (95.00%) · ×0.3438 | -0.003% | -0.003% · 33 / 33 |
| 99% | 7.305 · 8,617/8,704 (99.00%) · ×0.79873 | 7.375 · 8,617/8,704 (99.00%) · ×0.7912 | +0.949% | within 0.0005% · 13 / 14 |

Before refinement, changes at the three floors were -0.001%, -0.002%, +12.202%, respectively. Differences between grids show the sensitivity of a threshold crossing to the tested loads.

### Completion <30 s

Even with zero waiting, at most 8,704/8,704 (100.00%) can qualify in this model. Original ties bound this count at 8,704/8,704 (100.00%) or fewer. Across the grid the most timely calls were 8,704 for the seed and 8,704 for the selected policy.

| Required share | Seed | Selected policy | Peak change | Same load change · lost / saved |
|---|---|---|---|---|
| 90% | 95.446 · 7,836/8,704 (90.03%) · ×0.044114 | 97.181 · 7,837/8,704 (90.04%) · ×0.042589 | +1.819% | +0.126% · 272 / 305 |
| 95% | 78.566 · 8,270/8,704 (95.01%) · ×0.062275 | 78.500 · 8,269/8,704 (95.00%) · ×0.062387 | -0.084% | +0.035% · 157 / 151 |
| 99% | 51.618 · 8,618/8,704 (99.01%) · ×0.10683 | 51.501 · 8,617/8,704 (99.00%) · ×0.10717 | -0.226% | +0.078% · 30 / 27 |

Before refinement, changes at the three floors were +0.186%, -0.027%, +0.069%, respectively. Differences between grids show the sensitivity of a threshold crossing to the tested loads.

## How to interpret the sweep

- The starting grid contains simultaneous release plus 169 multiples of the original gaps, 2^(k/6) for integer k from −72 through 96. For every feasible floor we refine both intervals adjacent to each positive peak with 16 subintervals, twice. Each arm and target is evaluated on the same union of points, down to 1/1,536 of an octave locally. Equal timestamps stay tied. We use one multiplier across every tested block of a workload. Search is exhaustive on that grid. A finer grid may change the apparent optimum.
- We use every 32-request holdout in [the external controls](public_load_all.json). The first 32 requests in each block trained and validated the choice. Testing begins after that calibration replay finishes. Every policy choice remains fixed at every load. Applying a new spacing to held-out calls is an intervention, so the new load levels are simulated. The two Mooncake files can overlap, so their results stay separate.
- Two independent workers each execute one request at a time with no reuse across jobs. Each takes 20 ms plus input length divided by 4,000 for prefill, then decodes 80 tokens per second. We include admission and queue wait, one decode step before the first token, and all idle time within a block. Each block starts empty. There is no padding, dropping, truncation, dynamic rescaling or cross-block queue. We divide all output tokens by summed times to the last completion, not by the sum of request latencies. This measures finite-block capacity, with independent queues per block.
- The [GitLab Duo code generation target](https://runbooks.gitlab.com/ai-gateway/code-suggestions/) applies to non-streaming generation. We transfer its response-time limit to single requests. The [xDeepServe-style test](https://arxiv.org/pdf/2508.02520#page=28) applies a first-token threshold and a mean subsequent token interval limit. At the fixed modeled 12.5 ms interval the second condition never binds. A single token has no later interval. The 90%, 95% and 99% floors are our experimental requirements. These calculations do not estimate actual provider compliance.
- Why spacing alone can fail on Mooncake. For a group released at one timestamp, each timely request must individually fit its deadline D. For k such requests, even the k smallest required service times among these must sum to less than 2D on two workers. We count only work through the first token for the streaming test. Summing group bounds assumes no interference from other groups and is therefore optimistic. Scaling the gaps cannot break an original tie. This argument is specific to the modeled workers and the recorded timestamp precision.
- Grid curves and paired transitions for each load are in [capacity.json](capacity.json). The reported peak compares separately optimized load levels. The same-load comparison uses exactly the same individual requests and times for both arms. Rates are measured after policy selection and omit controller overhead.

Run `python3 field/slo/public_load.py --all` then `python3 field/slo/capacity.py`. The script verifies the input digests, split boundaries, and all hit, transition and duration totals against the separate simultaneous and recorded controls.
