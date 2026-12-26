# 논문별 동작 원리와 실험 근거

영문 슬라이드의 표와 계산, 한국어 해설, 원문 위치를 모았다. 논문에서 측정한 값과 가상의 입력으로 계산한 예시를 구분해 읽는다. 각 항목의 끝에서 [검증할 문제](limitations.md)로 이동할 수 있다.

1–5쪽은 공통 사례, 6–29쪽은 핵심 논문, 30–40쪽은 관련 연구, 41–45쪽은 종합이다. 46쪽부터는 부록이다. [R14 후속 실험](limitations.md#method-28)은 별도로 정리했다.

## 원문 목록

| 논문과 주제 | 화면에서 참조한 쪽 |
| --- | --- |
| [Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) | 1, 2, 3, 4, 44, 45 |
| [Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) | 5, 11, 12, 13, 43 |
| [Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf) | 30, 31 |
| [Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) | 3, 5, 6, 7, 8, 9, 10, 41, 43 |
| [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2) | 3, 5, 14, 15, 16, 17, 41, 43 |
| [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) | 5, 23, 24, 25, 42, 43, 44, 45 |
| [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) | 2, 5, 18, 19, 20, 21, 22, 41, 42, 43, 44 |
| [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1) | 5, 26, 27, 28, 29, 43, 44 |
| [Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940) | 40, 45 |
| [Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695) | 36, 45 |
| [Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344) | 38, 39 |
| [Qiu et al., SHADOWPREFILL, arXiv 2611.13176](https://arxiv.org/abs/2611.13176) | 37 |
| [Choi et al., Not All AI Agents Are Equal, arXiv 2609.19947](https://arxiv.org/abs/2609.19947) | 32 |
| [Yao et al., Mosaic, arXiv 2605.07719v3](https://arxiv.org/abs/2605.07719v3) | 33 |
| [Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2) | 34, 35, 41 |
| [Xiao et al., arXiv 2612.15033 (2026), Fig. 9a](https://arxiv.org/abs/2612.15033) | 50 |
| [Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4](https://arxiv.org/html/2603.05904v1) | 51 |
| [Long et al., APNet 2026, abstract](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/) | 52 |
| [Hwang et al., MLSys 2023, Fig. 1 and Table 7](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf) | 53 |
| [Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8](https://www.usenix.org/system/files/atc24-xiong.pdf) | 54 |
| [Li et al., SIGCOMM 2016, abstract](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/) | 55 |
| [Li et al., SOSP 2017, abstract](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/) | 56 |
| [Niu et al., USENIX ATC 2020, §6.1, Fig. 8](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11) | 57 |
| [Wu et al., NSDI 2026, abstract](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng) | 58 |
| [Guo et al., SOSP 2021, abstract](https://www.microsoft.com/en-us/research/publication/forerunner-constraint-based-speculative-transaction-execution-for-ethereum/) | 59 |
| [Wang et al., ICML 2025, Table 1](https://arxiv.org/html/2501.04694v3) | 60 |

## 01 · Topic 26 · Self-Evolving Scheduling for Agentic AI

How existing systems serve agents across tool calls

**What can a scheduler learn from a trace when the next answer changes?**

MSRA 주제 26번에 관한 문헌 조사입니다. 먼저 도구 호출 한 건을 따라가며 어떤 정보가 실제 로그에 남는지 봅니다. 본문에서 논문의 실측, 시뮬레이션과 설명용 계산을 구분합니다. 부록에는 내부 실험의 요약과 연관 연구를 담았습니다.

Original survey, slides 1–12. Cover illustration created for this talk.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · MSRA Topic 26 seminar outline, December 2026. Background and survey scope.

## 02 · Topic 26 · What happens while an agent waits for a tool?

A model writes a patch. During the two-second test, another job reuses its cache space.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| First call | Patch ready at 4 s | Keep the prompt in the GPU cache. |
| Tool runs | 4 s to 6 s | Another job can take that space. |
| Agent returns | Next call at 6 s | Rebuild the missing key and value (KV) cache. |

**Delaying the first call by three seconds also moves the next call to 9 s.**

코드 수정 작업을 단순화한 예제입니다. KV는 이전 토큰의 attention key와 value입니다. 도구를 기다리는 동안 연산을 쉬어도 이 상태는 메모리를 차지합니다. 도구 호출 자체가 같으면 대기 시간 2초를 재사용할 수 있지만, 다음 호출의 도착 시각은 직전 호출의 종료 시각에서 다시 계산합니다.

Illustration using AgentServeSim, Eq. 2. Times are hypothetical.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

## 03 · Topic 26 · Can the old trace answer a new question?

The log records one patch and one test run. A different model writes a different patch.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Recorded path | One failed test | The model reads the error and retries. |
| New model | A different patch | It might pass without a retry. |
| Missing evidence | Two possible outcomes | The log contains neither new outcome. |

**Replaying the old retry count assumes the very behavior we need to measure.**

같은 로그를 설명하는 두 경우를 구분합니다. 새 모델의 첫 답이 맞아 재시도가 사라질 수도 있고, 잘못된 패치로 더 오래 걸릴 수도 있습니다. 기존 모델의 기록만으로 두 경우를 구별할 수 없습니다. 사용자가 기다리는 전체 시간, 정답 여부, 이웃 작업의 지연을 각각 관측해야 합니다.

Illustrative counterexample. See also CARTA, Table 12, and SymbioSys, Fig. 8.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

## 04 · Topic 26 · Which choices belong in the same decision?

Four questions in the MSRA call apply at different points in the same execution.

| Decision | What the scheduler knows | What can change |
| --- | --- | --- |
| Model and memory | Prompt, free blocks, waiting jobs | Whose context survives |
| Service targets | First token and task deadline | Which answers count |
| Workload | Tool use and recent queue times | When agents return |
| Policy update | Past actions and verified outcomes | What to try on the next job |

**A faster first token can still leave the user waiting for a correct patch.**

공식 공고의 네 축을 코딩 에이전트 예제에 대응시켰습니다. 첫 토큰 지연, 한 호출의 완료 시간, 작업 전체의 마감 내 성공을 구분합니다. 변화하는 부하에 적응한다는 말도 작업마다 다른 계획을 고르는 경우와 계획을 고르는 규칙을 바꾸는 경우로 나눕니다.

Microsoft Research Asia, 2027 research call, Topic 26.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko)

## 05 · Survey · What changes after a policy goes live?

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

원본 5–9쪽의 네 범주를 두 질문으로 풀었습니다. 현재 어떤 결정을 내리고, 이후 무엇이 바뀌는가. CARTA는 학습한 재조회 예측을 사용합니다. Murakkab은 자동 증설도 합니다. ShadowSched의 코드 생성은 모의 평가이고 실제 가중치 배포와 구분합니다.

Comparison based on the six studies that follow.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

## 06 · CARTA · When is a tool result worth masking?

A 212-token result becomes a 12-token marker for four calls. A re-fetch costs 3,424 units.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Potential saving | (212 − 12) × 4 = 800 | Count tokens across all four requests. |
| 10% re-fetch risk | 0.10 × 3,424 = 342.4 | Plan to mask the result. The saving wins. |
| 30% re-fetch risk | 0.30 × 3,424 = 1,027.2 | Keep the result. Recovery costs more. |

**A useful result can still be lost if the agent never asks for it again.**

논문 식 1을 풀어 쓴 가상 예입니다. 결과를 다시 가져오면 현재 문맥 3,000토큰을 한 번 더 처리하고, 두 요청이 지난 뒤 복구한 212토큰을 남은 두 요청에 포함한다고 가정해 비용은 3,424토큰입니다. CARTA는 모델별 과거 실행에서 재조회 확률을 학습하고 고정된 수식으로 절감량과 기대 비용을 비교합니다. 에이전트가 유일한 근거를 잊고도 재조회하지 않는다면 이 수식은 답의 품질 손실을 놓칠 수 있습니다. 이 예에서 절감량 800을 재조회 비용 3,424로 나눈 23.36%가 손익분기점입니다.

Shi et al., CARTA, §3.3, Eq. 1. Worked example with assumed inputs.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[한계와 대조 실험](limitations.md#method-1)

## 07 · CARTA · When can the engine apply the mask?

The first edit falls in unit 3. Compare two possible cache states at allocation.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Plan | Edit unit 3 | Keep the original prompt while waiting. |
| 3 units cached | 3 × 528 = 1,584 tokens | Run unchanged if all three survive. |
| 2 units cached | 2 × 528 = 1,056 tokens | Apply the edit and prefill the suffix. |

**The cache check protects reusable tokens. The model still sees different evidence.**

이 예에서는 세 번째 캐시 단위 안에서 처음으로 도구 결과를 가립니다. 엔진은 첫 메모리 할당 직전까지 접두부를 다시 조회합니다. 대기 중 세 번째 단위가 사라지면 첫 두 단위는 그대로 두고 수정한 나머지 문맥만 새로 계산합니다. 엔진이 적용 여부를 알리고 길이와 해시가 일치해야 실행기가 기록을 갱신합니다. 다른 분기가 세 번째 단위를 공유하고 있다면 수정이 계속 보류되어 예상한 절감이 일어나지 않을 수 있습니다. 일부러 요청을 지연하지 않습니다. 예를 들어 앞 두 단위가 공유 중이라면 자체 캐시를 축출한 뒤에도 다른 세션이 보유한 앞부분에 적중할 수 있습니다.

Shi et al., CARTA, Fig. 7 and §4. Example using the reported 528-token unit.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[한계와 대조 실험](limitations.md#method-1)

## 08 · CARTA · Can the engine admit a fifth session?

A 100-unit pool holds two idle sessions of 30 units each and two active sessions of 20.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Current use | 2 × 30 + 2 × 20 = 100 | All four sessions fill the pool. |
| Planned use | 2 × 20 + 2 × 20 = 80 | Each idle session could shed 10 units. |
| Admission limit | 2 + (100 − 40) / 20 = 5 | Admit one more. Reclaim space as needed. |

**Admission counts planned savings before the engine actually frees the memory.**

별도 산술 예입니다. 유휴 세션에는 압축 후 예상 크기를, 활성 세션에는 전체 크기를 적용합니다. 1초마다 허용치를 갱신하며 순증은 한 번에 한 세션으로 제한합니다. 메모리가 부족하면 식 4에 따라 재계산 토큰당 예상 절감량이 큰 유휴 세션부터 내보내며 공유 중인 블록은 즉시 회수량에서 뺍니다. 이미 수락한 세션은 철회하지 않으므로 여러 세션이 동시에 복귀하면 실제 수요가 예상치를 초과할 수 있습니다. 재생은 세션별 합성 토큰을 사용해 분기 간 도구 결과 공유를 시험하지 않았습니다.

Shi et al., CARTA, §§3.4–3.5, Eqs. 3–4. Worked example with assumed sizes.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[한계와 대조 실험](limitations.md#method-1)

## 09 · CARTA · Which idle cache should the engine evict?

Both contexts hold 100 units. The engine ranks time saved per unit it must rebuild.

| Idle session | Freed × wait | Saving × horizon | Score |
| --- | --- | --- | --- |
| A, no edits | 100 × 2 s | 0 × 4 s | 200 / 100 = 2.00 s |
| B, edit 20 | 100 × 1 s | 20 × 4 s | 180 / 80 = 2.25 s |
| B, 60 shared | 40 × 1 s | 20 × 4 s | 120 / 80 = 1.50 s |

**B goes first with private blocks. Sharing 60 units makes A the better victim.**

식 (4)의 산술 예제입니다. 점수는 (해제량×남은 도구 시간+편집 절감량×유효 시간)/(전체 길이−편집 절감량)입니다. 세 번째 행에서는 B의 앞 60단위가 공유되고 편집은 나머지에 있다고 가정합니다. 절감량이 실현될 때만 계산이 맞습니다. 별도 시간 모형에서 축출 순서만 바꾸면 기본 조건 9B, 10.9 GiB, 6개 시드에서 LRU보다 처리량이 1.6% 늘었습니다. 전체 재생 기록으로 남은 시간을 추정했으므로 과거 기록만 쓸 때의 순위를 검증해야 합니다.

CARTA, §3.5, Eq. 4. Worked example. Eviction-only evaluation in Appendix E.3.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[한계와 대조 실험](limitations.md#method-1)

## 10 · CARTA · Does faster serving preserve task quality?

9B replay at 0.40 sessions/s and 10.9 GiB. A separate 27B test runs real continuations.

| Experiment | Metric | Baseline | CARTA |
| --- | --- | --- | --- |
| 9B vs. Concur | Requests/s | 4.51 | 5.78 |
| 9B vs. Concur | Cold returns | 0.0% | 5.7% |
| 27B vs. unmasked, all 106 | Resolved | 72.6% | 71.7% |
| 27B vs. unmasked, 70 held out | Resolved | 72.9% | 68.6% |

**The held-out change was −4.3 percentage points. Its 95% interval spans −13.0 to +3.6.**

위 두 행은 동일 엔진의 Concur를 기준으로 2개 시드에서 측정한 값입니다. 복귀 시 프롬프트의 5% 미만만 캐시에 남으면 콜드 복귀로 셉니다. 아래 두 행의 기준은 무압축이며, SWE-bench Verified 49개 문제의 106개 분기 중 36개는 추정기 학습에도 쓰였습니다. 별도 품질 실험은 실제 캐시 상실 시점 대신 표본 시점에 결과를 가렸습니다. 미학습 70개 분기의 신뢰구간만으로 품질 동등성을 주장할 수 없습니다. 두 시드의 차이는 +28.2%이며 5개 시드의 +24%와 구분합니다. 표 12에서 27B의 반복 도구 호출은 무압축보다 100회당 4.7회 많았습니다. 95% 구간은 2.9–6.6회입니다.

Shi et al., CARTA, Table 2 and §5.5, App. H. Replay vs. Concur, quality vs. no compaction.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1)

[한계와 대조 실험](limitations.md#method-1)

## 11 · Murakkab · Which tool can move to the CPU?

Verify a student’s video solution against generated code in 30 s. Gemma uses four A100s.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Both on GPU | 4 + 2 = 6 A100s | Both branches finish within 30 s. |
| Both on CPU | 4 + 0 = 4 A100s | OmDet saturates the CPU. The job is late. |
| Whisper on CPU | 4 + 1 = 5 A100s | OmDet stays on GPU. Both finish on time. |

**Only Whisper moves to the CPU. Code generation overlaps the extra speech processing time.**

한 분기에서는 영상 속 학생의 풀이를 읽고 다른 분기에서는 모범 코드를 만듭니다. 두 분기는 병렬로 실행하며 Gemma-3-27B가 쓰는 A100 네 장은 그대로 둡니다. 영상 분기의 객체 탐지기인 OmDet과 음성 인식기인 Whisper에 각각 GPU를 주면 마감은 지키지만 전용 GPU의 이용률이 낮습니다. Whisper만 CPU에 배치하면 추가 시간이 코드 생성과 겹칩니다. 도구별 처리 시간과 장치가 달라지면 같은 배치가 최선이라는 보장은 없습니다.

Chaudhry et al., OSDI 2026, §4.6, Fig. 12. Three measured placements.

[Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

[한계와 대조 실험](limitations.md#method-2)

## 12 · Murakkab · How does a workflow become a deployment plan?

One mixed-integer program chooses the workflow, models, replica counts and traffic split.

| Decision | Input | Output |
| --- | --- | --- |
| Filter plans | Quality and latency targets | Feasible workflows |
| Size the pool | Peak load and GPU budget | Replica counts |
| Share replicas | Mean load and cost | Routing fractions |
| Handle bursts | Live load per replica | Extra capacity |

**The planner normally runs every hour. Autoscaling responds within seconds to minutes.**

워크플로 프로파일은 정확도와 토큰 수를, 모델 프로파일은 장치와 부하에 따른 처리량·지연·비용을 담습니다. 위 세 행은 하나의 혼합정수 선형계획 안에서 함께 정하는 사항입니다. 기본 재최적화 주기는 60분이지만 자동 증설은 초에서 분 단위로 작동하고 급변 시 계획도 일찍 갱신합니다. 주기를 줄이면 장치 준비와 캐시 재사용 손실이 커질 수 있습니다. 이 최적화는 대기 세션별 다음 복귀 시각과 축출 피해를 직접 모델링하지 않습니다.

Chaudhry et al., OSDI 2026, §§3.3–3.4, Fig. 6 and §4.7. System design.

[Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

[한계와 대조 실험](limitations.md#method-2)

## 13 · Murakkab · How many GPUs does joint planning save?

A 24-hour trace drives video QA and coding. Joint planning allows shared model instances.

| Policy | A100s | Energy (MWh) | Cost ($k) |
| --- | --- | --- | --- |
| LangGraph | 2,568 | 82.1 | 211.7 |
| LangGraph + autoscaling | 2,472 | 80.6 | 112.3 |
| Separate optimization | 1,164 | 27.7 | 57.2 |
| Joint optimization | 912 | 22.1 | 47.2 |

**Joint planning with sharing uses 252 fewer GPUs than separate plans, a 21.6% reduction.**

Azure의 채팅과 코딩 요청 도착 시각을 영상 질의와 코드 생성에 각각 대응시킨 24시간 실험입니다. 정확도 우선 70%와 지연 우선 30%에 모두 good 등급을 적용했습니다. 첫 행의 LangGraph는 일부 지연 목표를 놓쳤고 둘째 행에는 Murakkab과 같은 자동 증설 정책을 적용했습니다. 마지막 두 행을 비교하면 공동 배치로 GPU 수가 21.6% 줄고 비용은 57,224달러에서 47,238달러로 줄었습니다. 이 결과만으로 세션별 KV 축출 효과를 알 수는 없습니다.

Chaudhry et al., OSDI 2026, §§4.1 and 4.3, Table 2. Trace-based resource estimates.

[Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

[한계와 대조 실험](limitations.md#method-2)

## 14 · SymbioSys · Which step can use a smaller model?

Three offline candidates for BrowseComp-Plus under congestion on the large model.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| All large | Quality 0.39, 109.0 s | Search, read, answer and review. |
| Medium for answer | Quality 0.40, 22.8 s | Use less reasoning to write the answer. |
| Stop rule | Quality 0.42, 16.0 s | Stop early if evidence is weak. |

**This search kept the large model for gathering evidence and cut work on the final answer.**

그림 8은 대형 모델이 혼잡한 한 조건에서 오프라인으로 여러 후보를 비교한 예입니다. 첫 단계에서는 앱별 20개 과제로 워크플로 구조를 학습합니다. 다음 단계에서는 실제 배경 요청으로 혼잡을 만들어 모델과 추론 강도까지 조정합니다. 이 예에서는 검색을 세 번 수행하고 문서를 읽는 부분을 유지해 후속 답변에 필요한 근거를 확보했습니다. 품질 수치는 후보별 학습 과제 평균이므로 단일 답변의 정답 확률로 해석하면 안 됩니다.

Du et al., SymbioSys v2, §3.4, Fig. 8. Reported offline search example.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[한계와 대조 실험](limitations.md#method-3)

## 15 · SymbioSys · How does an offline lesson affect a live task?

A composer builds a plan once, before the task starts.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Offline search | 20 tasks per app | Test operators with a large model. |
| Stress test | 1×, 2×, 4× latency | Learn which steps tolerate a smaller model. |
| New task | Input and preferences | Read the last 60 s of server statistics. |
| Execution | One JSON plan | A runtime executes the selected steps. |

**The composer can react to recent load. A burst after planning can make its choice stale.**

오프라인에서 평균 품질 하락 허용 폭을 0.05로 잡습니다. 예를 들어 검색 품질은 지키고 답변 단계에서 작은 모델을 쓰라는 지침을 얻습니다. 실제로 한 요청 안에서 세 후보를 연속 실행하지 않습니다. 여섯 앱에서 로컬 호출 14,262회와 교사 호출 164회가 들었고 교사 비용 42.3달러에는 로컬 추론 비용이 빠집니다.

SymbioSys v2, §§3.3–3.5, Figs. 7–8, Table 2.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[한계와 대조 실험](limitations.md#method-3)

## 16 · SymbioSys · How fast is the full workflow under load?

Eight B200 GPUs serve 600 tasks in six benchmarks. Requests arrive over 300 s.

| System | Mean score | Mean time | p95 time |
| --- | --- | --- | --- |
| AFlow + large model | 62.8% | 205 s | 404 s |
| AFlow + HW-Router | 59.6% | 85 s | 270 s |
| Murakkab, capped search | 51.4% | 92 s | 310 s |
| SymbioSys | 66.1% | 34 s | 128 s |

**The score averages six metrics, including success rates and F1. It cannot count timely answers.**

공통 자동 증설 정책 아래 여섯 벤치마크에서 각 100건을 평가한 3회 평균입니다. 성공률과 F1 등 서로 다른 공식 점수에 같은 가중치를 적용했고, 900초 안에 끝나지 않으면 품질 0과 시간 900초를 부여했습니다. 완료 시간에는 계획 생성, 대기, 모델과 도구 실행을 모두 포함합니다. Murakkab에는 프로파일링 예산 상한을 적용했습니다. 평균 품질만으로 개별 마감까지 정답을 낸 작업의 비율은 알 수 없습니다. Murakkab의 프로파일링은 벤치마크당 학습 과제 20개에서 최대 600회로 제한했습니다.

Du et al., SymbioSys v2, §4.1 and Table A9. Medium load, three GPU runs.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[한계와 대조 실험](limitations.md#method-3)

## 17 · SymbioSys · What does changing the workflow add?

At medium load, a composer uses the last 60 s of model statistics to plan each new task.

| Allowed changes | Quality | Mean time |
| --- | --- | --- |
| Stage I, large model only | 64% | 48 s |
| Model only | 61% | 35 s |
| Model + effort/prompt | 63% | 33 s |
| Without serving state | 64% | 43 s |
| Full workflow adaptation | 66% | 34 s |

**Full adaptation gained 3 quality points over the 33 s variant and took 1 s longer on average.**

온라인에서는 중형 모델이 작업마다 한 번씩 학습한 지침과 부하 통계를 읽고 JSON 실행 계획을 만듭니다. 이 비용은 중부하에서 평균 2.3초로 전체 시간에 포함됩니다. 오프라인에서는 20개 과제의 평균 품질이 기준보다 최대 0.05까지만 떨어지도록 후보를 고릅니다. 실행 중 특정 세션이 복귀하거나 부하가 급변할 때까지 이 기준이 유지된다는 보장은 없습니다. 표의 1초 차이는 반올림한 평균의 차이여서 통계적 우열을 뜻하지 않습니다.

Du et al., SymbioSys v2, Tables 3–4 and Appendix F. Rounded medium-load means.

[Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

[한계와 대조 실험](limitations.md#method-3)

## 18 · AgentServeSim · How long does the evolved rule protect A’s KV?

A finishes at 4 s with 40,000 tokens. The tool usually takes 2 s. KV memory is 80% full.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| At 4 s | 2 s × 2 × 0.3 = 1.2 s | The rule protects A until 5.2 s. |
| At 5.5 s | A expired, B protected | A new request needs space and evicts A. |
| At 6 s | 4 s + 2 s = 6 s | A returns and must rebuild its prefix. |

**A could keep its cache past 5.2 s if no other request needed the space.**

논문 식을 적용한 가상 예시입니다. 탐색으로 얻은 규칙은 도구별 과거 대기시간에 문맥 길이 계수와 잔여 공간 계수를 곱합니다. 이 예에서 길이 계수는 40,000을 20,000으로 나눈 2이고, 잔여 공간 비율 0.2에는 하한 0.3을 적용합니다. 보호 기한이 지나도 즉시 삭제하지 않으며, 모든 항목이 보호 중이면 보호된 KV도 밀려날 수 있습니다. 첫 호출 종료가 7초로 밀리면 같은 도구의 복귀도 9초로 바뀝니다.

Rajib et al., arXiv 2606.09613v3, §§3, 5.3, Eqs. 2, 5, 7. Worked example

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[한계와 대조 실험](limitations.md#method-4)

## 19 · AgentServeSim · Can protection change the order at queue entry?

Compare two arrivals. A has used 4 s for 20,000 tokens. B has used 1 s for 2,000.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| A protected | 2,000 + 600 − 2,000 = 600 | A gets a bonus for its protected prefix. |
| B uncached | 1,000 + 60 = 1,060 | The lower score wins, so A runs first. |
| A unprotected | 2,000 + 600 = 2,600 | B now runs first with the same score. |

**PLAS would run B first in both cases because B has received less service.**

앞 장과 별개의 계산 예시입니다. 기본 규칙인 PLAS는 프로그램별 누적 서비스 시간이 짧은 쪽을 먼저 실행합니다. 탐색으로 찾은 규칙은 서비스 시간의 제곱근에 1,000을 곱하고 문맥 토큰당 0.03을 더한 뒤, KV가 보호 중이면 토큰당 0.10을 뺍니다. 본문 식 (8)에는 상주 여부라고 적혀 있지만 부록 F의 실제 코드는 보호 여부를 읽습니다. 따라서 데이터가 아직 남아 있어도 보호만 풀리면 실행 순서가 바뀔 수 있습니다. 두 경우는 각각 대기열에 들어갈 때의 상태입니다. 대기 중 점수가 다시 계산된다는 뜻이 아닙니다.

Rajib et al., arXiv 2606.09613v3, Eq. 8 and App. F, Listings 3–4. Worked example

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[한계와 대조 실험](limitations.md#method-4)

## 20 · AgentServeSim · Does cache protection help under both queue orders?

Handwritten rules in a 70B simulation. Two RTX PRO 6000s, 50 SWE-bench jobs at 0.02 jobs/s.

| KV policy | Scheduling | Mean job time vs. baseline |
| --- | --- | --- |
| LRU | First come, first served | 3,726 s baseline |
| Pressure-aware TTL | First come, first served | +0.4% |
| LRU | Least service first (PLAS) | −3.9% |
| Fixed TTL | Least service first (PLAS) | −3.0% |
| Pressure-aware TTL | Least service first (PLAS) | −5.0% |

**The same cache rule raises mean job time under FCFS and lowers it under PLAS.**

Llama-3.1-70B를 GPU 두 대에 나눠 올린 환경을 모의 실행한 결과입니다. 기준선은 가장 오래 쓰지 않은 항목부터 회수하는 LRU와 선착순 실행을 결합합니다. 메모리가 찰수록 보호 시간을 줄이는 규칙은 선착순에서 평균 완료 시간을 0.4% 늘렸습니다. PLAS에서는 같은 기준선 대비 감소 폭이 3.9%에서 5.0%로 커졌으므로 캐시 규칙을 바꾼 추가 효과는 기준선의 1.1%에 해당합니다. 수작업으로 만든 압력 기반 TTL은 부록 E 식 (9)입니다. 앞선 식 (7)의 학습된 도구별 보호 기간과 다릅니다.

Rajib et al., arXiv 2606.09613v3, §5.2, Table 1 and App. E. Simulation

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[한계와 대조 실험](limitations.md#method-4)

## 21 · AgentServeSim · How much did offline policy search save?

OpenEvolve ran 50 iterations per rule on 30 SWE-bench programs at 0.1 jobs/s, RTX 70B.

| Rule under test | Policy | Mean job time | Change vs. seed |
| --- | --- | --- | --- |
| Retention | Fixed TTL of 2 s | 2,534.3 s | Seed |
| Retention | Learned tool gaps | 2,522.7 s | −0.5% |
| Scheduling | PLAS | 2,619.4 s | Seed |
| Scheduling | Combined priority rule | 2,545.8 s | −2.8% |

**The two searches used different seeds. A joint policy still needs a paired GPU test.**

한 후보를 평가하는 데 CPU 한 코어 기준 중앙값 19분이 들었고 보존 후보 48개 중 40개는 성능 차이가 0.5% 이내였습니다. 별도 실험에서 실제 vLLM과 대조한 20개 조건은 모두 단일 인스턴스였고 RTX에서 평균 완료 시간의 상대 오차는 최대 5.2%였습니다. 절대 시간의 오차만으로 후보 간 순위가 뒤집혔다고 판단할 수는 없습니다. 동일 입력과 GPU로 두 정책을 번갈아 실행해 차이를 확인해야 합니다. 실제 비교 검증 20조건은 단일 인스턴스에서 보호 2초와 PLAS를 사용했습니다. 새 우선순위에는 제곱근 서비스 시간과 문맥 크기도 들어갑니다.

Rajib et al., arXiv 2606.09613v3, §5.3, Table 2 and App. F. Separate simulations

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[한계와 대조 실험](limitations.md#method-4)

## 22 · AgentServeSim · What does the simulator recompute?

A program alternates model calls with tool waits. Its log fixes the amount of work per call.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Trace input | Prompt and output sizes | Keep the recorded tool gap. |
| At dispatch | Queue and KV state | Recompute waiting time and prefix hits. |
| Next call | Finish time + tool gap | Release a dependent call at its new time. |
| Search | Compare mean job time | Evaluate each code change on a CPU. |

**The simulator can move a recorded retry in time. It cannot tell if a new model would retry.**

각 프로그램 상태에 실행 위치, 서비스 시간, KV, 도구 상태를 둡니다. 다음 토큰 길이와 도구 대기 시간은 정책에서 보이지 않습니다. 단일 CPU 코어에서 후보당 평가 시간 중앙값은 19분이었습니다. vLLM과 비교한 20개 단일 인스턴스 조건에서 평균 완료 시간 오차는 B200에서 최대 5.5%, RTX에서 최대 5.2%였습니다.

AgentServeSim v3, Fig. 1, Eqs. 1–5, §§5.1 and 5.3. Trace-based simulation.

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

[한계와 대조 실험](limitations.md#method-4)

## 23 · ShadowSched · How did 212 routing choices become one live test?

On Qwen-Plus short, the team compared time to first token (TTFT) with the deployed router.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Offline search | 212 configurations | Replay past traffic and select one router. |
| 12 h shadow test | Mean −11%, p90 −25% | Simulate both on the same live requests. |
| 24 h live test | Mean −13%, p90 −27% | Two clusters per policy serve real traffic. |

**The simulator missed mean TTFT by less than 3% for both the incumbent and the tested candidate.**

게이트웨이에서 요청을 복제해 현재 정책과 후보를 각각 가상 클러스터에서 실행합니다. 먼저 현재 정책의 모의 지연과 실측 지연을 비교하고, 같은 모의 환경에서 후보를 평가합니다. 기본 검증 기준은 연속 6시간 동안 5분 단위 평균 첫 토큰 지연의 평균 절대 백분율 오차가 8% 이내인 것입니다. 이 사례에서는 12시간 검증 중 현행 정책 오차가 3% 미만이었고, 엔지니어가 동급 클러스터 네 개를 둘씩 나눠 실제 효과를 확인했습니다. 일반적인 통과 조건은 6시간 동안 5분 단위 평균 TTFT의 절대 백분율 오차 평균이 8% 이내인 것입니다. 현행 모의와 현행 실측으로 오차를 추정하고 후보와 현행의 모의 결과로 순위를 정합니다. 카나리 배포에서 채택 후보 하나의 실측을 확인했습니다.

Wang et al., arXiv 2612.14428v1, §4, Fig. 8 and §6.2, Fig. 17. Shadow and live tests

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[한계와 대조 실험](limitations.md#method-5)

## 24 · ShadowSched · What did the coding agent change in the router?

A separate Qwen-Plus short experiment tested new router code against the tuned weights.

| Step | State | Consequence |
| --- | --- | --- |
| Queue estimate | Snapshot + recent arrivals | Count requests sent since the last update. |
| Prefill estimate | 16 points per 50 ms | Penalize a later predicted finish time. |
| One-day replay | Mean −8%, p95 −13% | Compare simulated TTFT with tuned weights. |

**The generated router code was tested only in simulation. The live trial used tuned weights.**

이 사례의 기준선은 앞 장에서 조정한 가중치를 쓰는 라우터입니다. 코드 생성 에이전트는 복제본별로 대기 중인 작업과 접두사 캐시에 없는 토큰 수를 이용해 입력 처리가 끝날 시각을 추정했습니다. 부하 보고 직후에 라우터가 보낸 요청도 반영해 오래된 대기열 정보가 미치는 영향을 줄였습니다. 추가 개선은 하루치 모의실험에서 관측한 평균과 95백분위 지연에 해당하며, 논문 작성 당시 해당 코드는 아직 배포하지 않았습니다.

Wang et al., arXiv 2612.14428v1, §6.2, Fig. 20 and App. D, Alg. 1. Simulation

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[한계와 대조 실험](limitations.md#method-5)

## 25 · ShadowSched · Why can a burst defeat a calibrated simulator?

On Qwen3.8-Max, an engine bug forced requests to recompute prefixes as the queue grew.

| Observation | Reported value | What happened |
| --- | --- | --- |
| KV writes | 5–17% failed | Some prefixes disappeared. |
| Original simulator | 33% below actual | It missed the queue buildup. |
| After calibration | 48% error | It predicted the spike but missed its size. |

**A 1% service-rate error over 120 s of overload can shift estimated wait time by 1.2 s.**

이 사례는 앞 장과 다른 모델에서 관찰한 부하 급증 구간입니다. 엔진의 수치 이상 검사로 일부 KV 저장이 빠지면서 대기열이 커졌습니다. 오류를 모형에 반영하자 지연 급증은 재현했지만 급증 구간의 첫 토큰 지연 예측 오차가 48%에 달했습니다. 도착률이 처리율보다 높은 구간에서 처리율의 작은 상대 오차도 시간에 비례해 대기시간 오차를 키웁니다. 여섯 시간 전체의 평균 오차와 짧은 과부하 구간의 오차를 따로 봐야 합니다.

Wang et al., arXiv 2612.14428v1, §6.3, Fig. 21. Production comparison and estimate

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[한계와 대조 실험](limitations.md#method-5)

## 26 · RSI-Scale · How does the search penalize a bad arrival order?

Each ratio compares output tokens per second with a fixed reference under the same order.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Candidate A | min(1.32, 0.98) = 0.98 | One slowdown sets the score for A. |
| Candidate B | √(1.04 × 1.09) ≈ 1.065 | Both improve. Use the geometric mean. |
| Held-out orders | Every ratio ≥ 1 | The total score must also beat the seed. |

**B wins this example. The score measures throughput for a fixed set of model calls.**

논문의 평가식을 두 가지 도착 순서에 적용한 가상 예시입니다. 한 순서에서라도 기준보다 처리량이 떨어지면 최솟값을 쓰고, 그렇지 않으면 기하평균을 씁니다. 탐색이 끝나면 별도로 남긴 도착 순서에서 초기 최선 정책보다 종합 점수가 높고 개별 순서에서도 손해가 없는지 확인합니다. 호출 간 의존성과 입력 및 출력 길이를 지켜야 하므로 다른 모델이 도구를 잘못 골라 재시도하는 상황의 정답률은 이 점수로 추정할 수 없습니다. 정상 상태 구간에 실행 가능한 대기 호출이 복제본 수 이상이어야 점수를 받습니다. 한 순서라도 처리량 비율이 1 미만이면 최솟값으로 평가하고, 그렇지 않으면 기하평균을 씁니다.

Lan et al., arXiv 2612.40527v1, §§4.1, 5.2, Eq. 1 and Fig. 10. Worked example

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[한계와 대조 실험](limitations.md#method-6)

## 27 · RSI-Scale · How can a live session survive a policy change?

With free KV space a rule can admit long prompts first, then favor short ones under pressure.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Replay | Past placements | Feed the new code the actual assignments. |
| Shadow | Live observations | Discard new decisions and check for faults. |
| Switch | Keep R2 for one more turn | Let the current call finish on R2. |

**The runtime keeps the previous policy ready to restore if the new code fails.**

빠른 제어기는 4~5초마다 동시 실행 한도를 조절하고, 별도로 실행되는 언어 모델은 진단 결과를 읽어 정책 코드를 수정합니다. 새 정책은 과거 배치 기록을 재생해 내부 상태를 복원하고, 실시간 관측값을 받으면서 오류가 없는지 확인합니다. 모든 실행기가 준비되면 호출 사이에 코드를 교체하고 첫 후속 호출도 기존 복제본에 남깁니다. 초기 12회 탐색은 18~25분, 운영 중 증분 갱신은 중앙값 12~40초이며 실제 코드 전환은 약 1.4~3.5밀리초입니다. 실제 배치 이력과 실시간 관측을 넣을 때 모두 새 정책의 출력을 버립니다. 입력 길이 순서를 뒤집는 사례는 그림 11입니다.

Lan et al., arXiv 2612.40527v1, §§4.3, 6.5, Fig. 7. Runtime and measured timings

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[한계와 대조 실험](limitations.md#method-6)

## 28 · RSI-Scale · Which planner wins when GPU roles change?

The simulator starts with 8 prefill and 8 decode replicas. Values are output tokens/s.

| Switch cost | Dynamo | Evolving Infra | RSI-Scale |
| --- | --- | --- | --- |
| 2 s | 765.8 | 862.0 | 854.4 |
| 6.2 s | 763.4 | 852.3 | 852.8 |
| 700 s | 713.0 | 824.2 | 830.4 |

**Evolving Infra leads at 2 s. At 6.2 s the two best planners differ by just 0.5 tokens/s.**

수치는 다섯 워크로드에서 얻은 초당 출력 토큰 수의 기하평균입니다. 복제본의 역할을 바꾸려면 진행 중인 요청을 먼저 처리해야 하고 동시에 전환하는 복제본 수도 제한합니다. 전환 비용이 2초이면 Evolving Infra가 앞서고 6.2초이면 두 정책의 차이가 초당 0.5토큰에 그칩니다. 이 실험은 Sim-Scale에서 역할 배정만 비교했으므로 실장비에서 재시작과 KV 이동 비용을 포함한 효과를 따로 확인해야 합니다.

Lan et al., arXiv 2612.40527v1, §6.3, Table 2. Simulated geometric mean in tokens/s

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[한계와 대조 실험](limitations.md#method-6)

## 29 · RSI-Scale · How much throughput did live updates add?

Each SWE or Lean task branches into 24 rollouts on 64 nodes with limited KV memory.

| Policy | Output tokens/s | Comparison | Run status |
| --- | --- | --- | --- |
| Frozen policy | 12,437 | Same gateway | 15 min |
| Live updates | 18,170 | Same gateway | 15 min |
| llm-d | 13,816 | Other system | 15 min |
| ThunderAgent | 9,537 | Other system | Stopped at 674 s |

**With the same gateway, live updates lift throughput by 46.1%. Correctness remains unmeasured.**

전체 처리량은 15분 동안 잘림 없이 끝난 호출의 토큰으로 SWE와 Lean을 모두 포함합니다. 고정된 초기 정책 대비 46.1%, llm-d 대비 31.5%입니다. 완료한 SWE 에이전트는 llm-d 608개와 RSI-Scale 2,938개입니다. 고유 문제 수나 정답 수와 다릅니다. 업데이트 시간 중앙값은 38.9초입니다. 코드 변경과 파라미터 조정을 분리한 11%의 차이는 KV가 충분한 8노드, 분기 수 8인 별도 조건입니다.

Lan et al., arXiv 2612.40527v1, §6.6, Table 4 and App. A, Table 5. Live cluster

[Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[한계와 대조 실험](limitations.md#method-6)

## 30 · SKILL-DISCO · What happens inside a single skill call?

An agent learns how to submit a new post from several successful WebArena sessions.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Find a pattern | Open, fill, submit | Extract common steps and branches. |
| Compile | A function with arguments | Look up the current field IDs. |
| Execute | One call, several actions | Inspect the page again after each action. |

**The number of model turns can fall even when the browser still does the same work.**

성공 기록에서 행동과 조건을 추출하고 매개변수를 받는 유한상태기계로 바꿉니다. 최신 화면에서 Title과 Submit의 현재 식별자를 다시 찾는 예입니다. 오류가 나거나 세 번 이상 사용한 스킬의 성공률이 30% 미만이면 최대 세 번 수정합니다. 화면이 바뀌면 기존 스킬이 같은 결과를 낸다는 보장이 없습니다.

Guo et al., Findings of EMNLP 2026, Fig. 2 and Listing 8. Simplified WebArena example.

[Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf)

[한계와 대조 실험](limitations.md#method-7)

## 31 · SKILL-DISCO · Do fewer model turns cost less?

GPT-4o with CodeAct on the held-out 406 WebArena episodes.

| Per episode | CodeAct | With skills | Change |
| --- | --- | --- | --- |
| Mean turns | 10.9 | 8.5 | −2.4 |
| Input tokens | 75,962 | 85,649 | +9,687 |
| Inference cost | $0.1435 | $0.1606 | +11.9% |
| Success rate | 20.0% | 22.9% | +2.9 points |

**The cost per episode rises. Dividing by the success rate gives about $0.72 vs. $0.70.**

앞 406개로 스킬을 만들고 뒤 406개에서 평가했습니다. 비용을 성공률로 나눈 값은 같은 수의 에피소드에서 총 추론비를 성공 건수로 나눈 근사치입니다. 반올림을 포함하며 개별 성공 작업당 청구액과 다릅니다. 같은 논문의 ReAct에서는 비용이 1.1% 줄었습니다. 프롬프트와 스킬 설명이 차지한 토큰을 나누어 봐야 합니다.

SKILL-DISCO, Tables 1, 3 and 5. Cost per success calculated from rounded means.

[Guo et al., SKILL-DISCO, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.2260.pdf)

[한계와 대조 실험](limitations.md#method-7)

## 32 · Agent workloads · Should two CPU cores run only two tools?

The experiment caps the number of concurrent tool calls at the CPU core count.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Two cores | A and B running | A third call waits for a slot. |
| CPU-heavy work | Less contention | HotpotQA finishes 3.23× faster. |
| Mixed work | Less overlap | SWE-bench takes 2.76× as long. |

**The same limit helps one workload and hurts another at 0.5 requests per second.**

그림의 두 코어는 동작 예입니다. 배율은 0.5 req/s에서 동시 실행을 제한하지 않은 ReAct와 비교한 원문 평균입니다. CPU 계산 경합과 외부 응답 대기가 섞이면 동시성 제한으로 대기 시간을 가릴 기회를 잃을 수 있습니다. 전체 CPU 예산을 고정하고 실행 제한, CPU 재배정과 입출력 대기를 구분해 측정합니다.

Choi et al., Not All AI Agents Are Equal, §V-A, Fig. 5. Two-core sketch.

[Choi et al., Not All AI Agents Are Equal, arXiv 2609.19947](https://arxiv.org/abs/2609.19947)

[한계와 대조 실험](limitations.md#method-8)

## 33 · Mosaic · Which head groups need older KV?

Mosaic keeps the first 64 tokens and the latest 256 on the GPU.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Classify | Streaming or retrieval | Some heads need older tokens. |
| Queue | Largest access first | An idle CPU or GPU takes the next group. |
| Combine | Merge attention results | Include the always-resident tokens. |

**At 128K, Mosaic decoded 3.4× as fast as Quest (16, 0.05). RULER scores were 24.94 vs. 24.63.**

처음 64개와 최근 256개의 KV는 GPU, 나머지 과거 KV는 CPU에 둡니다. 헤드별 오차와 접근량에 따라 블록 크기와 예산을 고르고 검색 헤드가 있는 GQA 그룹만 공유 큐에 넣습니다. Qwen2.5-7B-Instruct, 배치 4, A100 한 장과 희소 계산용 CPU 20코어의 결과입니다. 속도는 토큰당 지연의 역수이며 Quest는 품질이 높은 고정 설정입니다. 전체 다섯 길이의 RULER 평균은 Mosaic 72.53으로 밀집 방식보다 1.54점 낮습니다. 도구와 CPU를 공유할 때의 경합은 별도 검증해야 합니다.

Yao et al., Mosaic, ATC 2026, §§4–6, Figs. 7–8 and Table 5.

[Yao et al., Mosaic, arXiv 2605.07719v3](https://arxiv.org/abs/2605.07719v3)

[한계와 대조 실험](limitations.md#method-9)

## 34 · OasisKV · Which blocks move before the next token?

With prefill and decode on different nodes, each head selects blocks for the next query.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Select | H0 picks AB, H1 picks GH | Rank blocks with compressed keys. |
| Remote to host | Fetch AB and GH | Fetch only blocks missing on the host. |
| Host to GPU | One packed page | Move only each head’s selected slice. |

**The host holds the union of selected blocks. The GPU receives a different slice per head.**

원격 저장소의 원본을 남기는 호스트 캐시와 attention에 쓸 블록을 고르는 GPU 단계를 구분합니다. 시각 t에 초안으로 다음 질의를 근사하고 t+1에 쓸 KV를 미리 복사합니다. K=128이면 블록당 16토큰으로 선택 2,048토큰에 현재 블록 16토큰이 더해집니다. 선택이 빗나갈 때의 품질과 전송 지연은 각각 측정해야 합니다. 단일 노드에서는 원격 전송이 없습니다. 첫 적재 뒤에는 한 단계에 새로 가져올 수 있는 블록을 기본적으로 예산의 5%로 제한합니다. 따라서 예측한 블록 전체가 매번 들어오는 것은 아닙니다.

Xiao et al., OasisKV v2, §§3.2–3.3, Figs. 7–8.

[Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2)

[한계와 대조 실험](limitations.md#method-10)

## 35 · OasisKV · What changes when fewer blocks reach the GPU?

K is the number of retained blocks per head. Dense vLLM is the throughput baseline.

| Qwen3-8B | Dense | K = 192 | K = 128 | K = 64 |
| --- | --- | --- | --- | --- |
| Throughput ratio | 1.00× | 1.51× | 1.86× | 2.26× |
| AIME24 avg@32 | 76.04 | 76.67 | 75.52 | 71.67 |

**Reducing K from 192 to 64 raises throughput by about 50% and lowers the score by five points.**

그림 11에서 K를 바꾼 비교입니다. 2.26배의 분모는 밀집 vLLM입니다. 두 희소 설정을 직접 비교하면 처리율은 2.26/1.51로 약 1.50배입니다. 별도의 LongBench v2 전체 점수 차이는 33.60에서 33.20으로 작지만 긴 입력에서는 32.41에서 29.63입니다. 데이터 길이에 따른 하위집단 손실을 봐야 합니다.

OasisKV v2, Fig. 11 and Table 2. No additional speculative decoding.

[Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2)

[한계와 대조 실험](limitations.md#method-10)

## 36 · EvoRoute · Can the router learn from answer quality?

On GAIA Level 1, EvoRoute retrieves prior outcomes and samples a model for each step.

| Experience available | Score | Cost | Delay |
| --- | --- | --- | --- |
| No initial history | 69.81% | $29.50 | 6.30 h |
| Greedy selection | 76.50% | $29.80 | 6.40 h |
| Full EvoRoute | 83.02% | $26.50 | 6.10 h |

**The initial history matters. The full method scores 13.21 points above a cold start.**

사용한 모델의 단계별 성공, 최종 정답, 비용과 시간을 기록합니다. 비슷한 이력을 검색하고 Thompson sampling으로 선택합니다. 첫 행은 초기 경험을 비운 뒤 갱신하고, 둘째는 확률 표집을 탐욕적 선택으로 바꾼 실험입니다. 세 행이 모두 같은 초기 정보를 가진 것은 아닙니다. 공유 GPU에서 다른 세션에 미친 피해를 별도로 검증해야 합니다.

Zhang et al., EvoRoute, Eqs. 5–6 and Table 3. GAIA Level 1 ablation.

[Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695)

[한계와 대조 실험](limitations.md#method-11)

## 37 · SHADOWPREFILL · Can the next model start with a warm cache?

A router picks model A. Model B has spare time before the next turn.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Route | A serves this call | The router may choose B next. |
| Idle capacity | B prefills the context | Protect active calls and spill to host. |
| Next call | Switch to B | Reuse the cached prefix. Prefill the rest. |

**For S7/Q72, switch TTFT fell 65.9%. Total LLM time per task barely changed.**

전환할 때 일부만 준비됐다면 그 접두부를 재사용하고 부족한 부분만 계산합니다. S7/Q72는 SWE-agent-LM-7B와 Qwen2.5-72B의 조합입니다. Harvest와 No Shadow를 비교했습니다. 호출 중 13%만 모델을 바꿨고 디코딩 시간이 지배적이었습니다. §5의 22쌍 모의실험과 §6의 16대 H100 실제 재생을 구분합니다. 선택되지 않은 모델의 KV를 미리 채울 수 있는지는 현재 요청의 지연 여유에 달려 있습니다. 경로 자체가 달라지는 정책은 별도 평가가 필요합니다.

SHADOWPREFILL, §3.4 and §§5–6, Figs. 10–11, Table 5. Recorded routes on 16 H100s.

[Qiu et al., SHADOWPREFILL, arXiv 2611.13176](https://arxiv.org/abs/2611.13176)

[한계와 대조 실험](limitations.md#method-12)

## 38 · Tandem · Which program should the router favor?

The router and the worker both divide the uncached prompt length by the service weight.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Premium A | 800 / 2 = 400 | A has twice the weight. |
| Standard B | 300 / 1 = 300 | The lower score puts B first. |
| Warm A | 400 / 2 = 200 | A now goes first on this worker. |

**B wins above 600 uncached tokens for A. Below 600 A wins. Ties use arrival order.**

가중 점수가 같을 때는 먼저 도착한 요청이 앞섭니다. 숫자는 표준 등급과 프리미엄 등급을 비교하기 위한 가정입니다. Tandem은 입장도 제어하고 CPU의 공유 쓰기 지연 캐시에 프로그램 상태를 반영합니다. 코딩 트레이스 두 개와 모델 두 개의 고부하 조건에서 최대 완료 시간 개선 배율은 지표별 최강 기준 대비 1.8–4.9배입니다. 정답률 차이나 관측 상태가 오래될 때의 효과와 구분합니다. 라우터는 이 순서에서 앞선 일감과 뒤쪽의 최대 한 배치 및 신규 요청량을 고려해 인스턴스를 고릅니다. 서로 다른 캐시 추정도 같은 순위를 줄 수 있습니다. Llama-3.1-8B, SWE-bench Pro, 동시 80개, 180분 실험에서 가중치 1 대 1을 4 대 1로 바꾸자 완료한 프리미엄 작업 최대 시간은 13% 줄고 일반 작업은 21% 늘었습니다.

Tandem, §§3–4 and §6.3, Figs. 8–9. Illustrative token counts and weights.

[Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344)

[한계와 대조 실험](limitations.md#method-13)

## 39 · Tandem · Which service class pays for higher priority?

SWE-bench Pro with Llama-3.1-8B. The system runs 80 concurrent programs for 180 minutes.

| Longest completed program | Equal weights | Premium 4 to 1 | Change |
| --- | --- | --- | --- |
| Premium | 77.6 min | 67.2 min | −13% |
| Standard | 76.3 min | 92.3 min | +21% |
| Either class | 77.6 min | 92.3 min | +19% |

**The slowest completed program takes longer overall. Unfinished programs need a separate measure.**

완료된 프로그램만 대상으로 한 최댓값입니다. 끝나지 않은 작업의 현재 나이는 별도 지표입니다. 실험 종료 때 가장 오래 기다린 프리미엄 작업의 나이는 93.5분에서 34.1분으로 줄었습니다. 평균 지연과 등급별 최장 대기를 함께 확인해야 합니다.

Tandem, §6.3, Fig. 9. Weight sensitivity on the same workload.

[Namboori et al., Tandem, arXiv 2612.14344](https://arxiv.org/abs/2612.14344)

[한계와 대조 실험](limitations.md#method-13)

## 40 · Unified AI Gateway · What does joint routing already cover?

Unified AI Gateway considers a model, an execution site and a cache action together.

| Stage | Action or value | What changes |
| --- | --- | --- |
| At arrival | Model and site | Check quality, cost and latency constraints. |
| KV action | Reuse or rebuild | Account for compatibility and transfer. |
| Background | Place or replicate | Prepare for subsequent requests. |
| Evaluation | Eight workload profiles | Analytical estimates of first-token time. |

**Can joint model and cache choices improve timely answers for other users on a shared GPU?**

단말, 엣지, 클라우드를 아우르는 프레임워크입니다. 모델과 KV를 처음으로 공동 선택한다는 주장은 이 선행연구와 겹칩니다. 저자는 여덟 조건의 분석적 시뮬레이션으로 첫 토큰 지연 개선을 추정했습니다. 프로필을 실제 데이터 분포로 보거나 계산한 배율을 배포 결과로 쓰면 안 됩니다.

Lu et al., Unified AI Gateway, arXiv 2609.06940, abstract. Analytical simulation.

[Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940)

[한계와 대조 실험](limitations.md#method-14)

## 41 · Evidence · When does an old execution trace still apply?

A trace records one sequence of actions. Its reuse depends on what the new policy changes.

| Policy change | Can often reuse | Must recompute or observe |
| --- | --- | --- |
| Queue order | Fixed call lengths | Finish times and tool returns |
| Exact KV eviction | Same prompt and model | Rebuild work and timeouts |
| Masking or sparse KV | Input before the change | Evidence, answer and retries |
| Different model | Task and starting state | Tool arguments and next turns |

**Even exact KV recovery can change the tool path if the delay triggers a timeout.**

설명용 분류입니다. 첫 두 행은 디코딩 결과가 같고 도구에 시간 의존성이 없을 때를 전제로 합니다. CARTA 표 12는 27B에서 무압축 대비 도구 100회당 반복 호출이 4.7회 증가했다고 보고합니다. 95% 구간은 2.9–6.6회입니다. OasisKV에서는 실제로 점수가 달라졌습니다. 복원 누락, 희소화, 입력 편집은 동일한 캐시 정책이 아닙니다.

AgentServeSim, Eq. 2. CARTA, Table 12. OasisKV, Fig. 11. SymbioSys, Fig. 8.

[Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Xiao et al., OasisKV, arXiv 2608.08097v2](https://arxiv.org/abs/2608.08097v2) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2)

## 42 · Evidence · Can a perfect fit pick the wrong policy?

A numerical counterexample. Lower time to first token is better.

| Decision or event | State or calculation | Consequence |
| --- | --- | --- |
| Current policy | 100 ms in both cases | The simulator fits the current policy. |
| Candidate | 95 ms in replay | The estimated gain is 5 ms. |
| Live candidate | 105 ms on hardware | The measured loss would be 5 ms. |

**Zero error on the current policy places no bound on the error of a new policy.**

두 번째 정책에서만 동시 복귀가 늘어 10 ms가 더 소요된다고 가정한 산술 반례입니다. ShadowSched에서 이 역전이 실측됐다는 뜻은 아닙니다. 반대로 시뮬레이터 평균 오차가 기대 개선폭보다 크다는 이유만으로 순위가 틀렸다고 단정할 수도 없습니다. 같은 요청을 사용해 후보별 차이의 부호와 선택 후 손실을 측정해야 합니다.

Constructed example for this survey. Compare ShadowSched, Figs. 17 and 21.

[Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3)

## 43 · Evidence · What have the experiments established?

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

각 행은 논문 안의 대응 조건만 비교합니다. CARTA는 2개 시드 재생, SymbioSys는 중부하 제거 실험, RSI-Scale은 64노드의 메모리 부족 조건입니다. 요청 처리량과 정답률을 다른 실행에서 가져와 곱하면 느린 오답과 빠른 정답의 상관관계를 잃습니다. 각 작업에서 두 사건을 함께 기록해야 합니다.

CARTA T2, Murakkab T2, SymbioSys T4, AgentServeSim T1, ShadowSched F17, RSI-Scale T4.

[Shi et al., CARTA, arXiv 2612.14381v1](https://arxiv.org/abs/2612.14381v1) · [Chaudhry et al., Murakkab, OSDI 2026](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) · [Du et al., SymbioSys, arXiv 2612.32668v2](https://arxiv.org/abs/2612.32668v2) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

## 44 · Open questions · Which experiments would settle the open questions?

These comparisons are proposed tests. The published studies use different workloads.

| Question | Matched comparison | What to measure |
| --- | --- | --- |
| Do calls change? | Paired live runs vs. predicted change | Retries and final answers |
| Does reuse help peers? | Vary retention at fixed capacity | Late jobs by user group |
| Can replay rank policies? | Paired runs on unseen loads | Wrong choices and GPU cost |
| Does rewriting help? | Tune weights vs. change code | Net gain after search costs |

**The main metric is the fraction of all arriving tasks answered correctly by their deadline.**

검증 제안입니다. 코딩, 도구 호출, 검색 작업을 시간순으로 탐색·보정·최종평가로 분리하고 각 구간의 동시 도착 집단을 보존합니다. 동일한 모델·메모리·탐색 예산에서 비교하고 취소 및 마감 미완료도 분모에 둡니다. 서로 간섭하는 작업은 분리된 풀에서 집단 단위로 대응 비교합니다. 결과는 실험을 실시하기 전까지 열린 질문입니다. 최초 도착부터 시간을 잽니다. 마감 내 정답 수를 전체 도착 수로 나누고 시간당 성공 수와 탐색 비용은 따로 보고합니다. 두 정책 모두 실환경에서 측정한 뒤 재생이 예측한 차이를 대조합니다. 이웃 효과는 같은 용량, 같은 모델에서 보존만 바꾸고 별도로 용량을 바꿉니다. 신뢰구간은 개별 호출 대신 동시 도착 집단으로 계산합니다.

Proposed controls based on the experiments above. No new GPU measurements.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Rajib et al., AgentServeSim, arXiv 2606.09613v3](https://arxiv.org/abs/2606.09613v3) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1) · [Lan et al., RSI-Scale, arXiv 2612.40527v1](https://arxiv.org/abs/2612.40527v1)

[한계와 대조 실험](limitations.md#method-15)

## 45 · Open questions · What remains hard to measure?

Changing a decision can change both the answer and the work that runs next.

| Missing evidence | Why it is missing | A useful check |
| --- | --- | --- |
| An untried model | Only the chosen reply is logged | Run a sample of alternatives |
| A displaced user | A route affects a shared pool | Compare whole arrival groups |
| A future workload | The policy saw earlier traffic | Hold out a later workload |
| A rejected policy | Replay chose which ones to test | Audit a random rejected sample |

**Which parts of a changed run must we execute again to trust the comparison?**

연구의 초점은 특정 정책을 미리 정하는 데 있지 않습니다. 이미 있는 방법 중 어떤 변화가 답변을 바꾸는지, 어떤 비용을 기록으로 계산할 수 있는지 구분하는 것이 출발점입니다. 선택되지 않은 모델과 탈락 정책의 결과를 전혀 관측하지 않으면 후보 선정 오차를 검증할 수 없습니다. 이후는 보충 자료입니다.

Synthesis and proposed checks. End of the main talk.

[Microsoft Research Asia, 2027 joint research call, Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [Zhang et al., EvoRoute, arXiv 2601.02695](https://arxiv.org/abs/2601.02695) · [Lu et al., Unified AI Gateway, arXiv 2609.06940](https://arxiv.org/abs/2609.06940) · [Wang et al., ShadowSched, arXiv 2612.14428v1](https://arxiv.org/abs/2612.14428v1)

[한계와 대조 실험](limitations.md#method-15)

## 46 · Relay · What happens when a fifth user arrives?

Two Qwen2.5 models run on separate RTX 4090s. Two users on each GPU wait for tools.

| Event | Block count | Memory pressure |
| --- | --- | --- |
| Waiting on 7B | 94 + 94 = 188 blocks | The GPU has 239 usable blocks. |
| New prompt | 2,192 ÷ 16 = 137 | Only 51 blocks are free. |
| Shortfall | 325 − 239 = 86 | At least 86 blocks must go. |

**One possible eviction takes 86 blocks from B. Its eight remaining blocks stay on the GPU.**

미공개 R6의 실험 요약입니다. 작은 모델 1.5B와 큰 모델 7B에 SVAMP와 WikiSQL을 한 건씩 둡니다. 새 GSM8K 한 건이 들어오면 해당 장치의 기존 사용자에게만 압박이 생깁니다. 각 풀은 240블록 중 239개를 쓸 수 있습니다. 그림은 최소 부족량과 가능한 한 가지 축출 순서를 나타냅니다. 도구 인자 또는 중간 계산과 최종 답을 모두 검증하며 마감은 신규 작업 배정 시점부터 잽니다. 작은 모델과 큰 모델의 기존 사용자 마감은 각각 933 ms, 965 ms이며 새 사용자는 1,060 ms입니다.

Relay R6, §2.  Calculations use 16 tokens per block.   /   Unpublished experiment

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[한계와 대조 실험](limitations.md#method-16)

## 47 · Relay · Who gains when the new user gets the 7B model?

48 groups of five. Timely jobs pass both checks by the deadline measured from dispatch.

| Count | 1.5B route | 7B route | Change |
| --- | --- | --- | --- |
| Correct, any time | 128 / 240 | 140 / 240 | +12 |
| New users, timely | 20 / 48 | 31 / 48 | +11 |
| Peers, timely | 100 / 192 | 69 / 192 | −31 |
| All users, timely | 120 / 240 | 100 / 240 | −20 |

**The new users gain 11 timely answers. The other users lose 31.**

R6 표 1의 기존 사용자 수는 각각 36+64와 37+32입니다. 새 작업에서 이득이 나도 전체 마감 내 정답은 20건 줄었습니다. 한편 큰 모델에서 복귀 순서를 미리 아는 정책이 늦게 돌아오는 사용자를 우선하면 먼저 돌아올 사용자를 우대한 경우보다 완전 적중은 48에서 29로 줄고 마감 내 정답은 96건 중 32에서 50으로 늘었습니다. 온라인에서 미래를 안다는 가정은 할 수 없습니다.

Relay R6, Table 1, arms SN and LN. Native eviction.   /   Unpublished experiment

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[한계와 대조 실험](limitations.md#method-16)

## 48 · Relay · Does the routing penalty survive a larger cache?

The larger pool ran later. The comparison covers 12 matched groups of five jobs.

| Pool and route | Timely peers | Timely arrivals | Total |
| --- | --- | --- | --- |
| 240 blocks, 1.5B | 30 / 48 | 2 / 12 | 32 / 60 |
| 240 blocks, 7B | 24 / 48 | 8 / 12 | 32 / 60 |
| 512 blocks, 1.5B | 31 / 48 | 2 / 12 | 33 / 60 |
| 512 blocks, 7B | 31 / 48 | 8 / 12 | 39 / 60 |

**At 512 blocks the peers tie. The 7B model wins by six answers.**

여기서는 240건 전체 대신 60건만 비교합니다. 기존 48건의 적중이 큰 풀에서 모두 복원됩니다. 두 용량 실험의 실행 시점이 달라 시간 효과를 완전히 배제할 수 없습니다. 동일 시드에서 용량과 실험군의 실행 순서를 교차 무작위화하면 이를 분리하기 쉽습니다.

Relay R6, §3.1 and Fig. 2A. New-job counts derived by subtraction.   /   Unpublished experiment

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[한계와 대조 실험](limitations.md#method-16)

## 49 · Relay · Does learning the return order improve results?

A fresh run uses 36 groups of five. Route first chooses the model before allocating KV.

| Controller | 7B routes / 36 | Timely arrivals | Timely peers | Total / 180 |
| --- | --- | --- | --- | --- |
| Route first | 36 | 24 | 76 | 100 |
| Last order | 8 | 18 | 81 | 99 |
| Neutral | 15 | 19 | 78 | 97 |
| Relay | 13 | 19 | 78 | 97 |

**Relay ties the neutral rule and trails route first by three timely answers.**

R6 표 2에서 Relay는 전이 확률을 갱신하지만 같은 입력의 균등 추정과 건수가 같습니다. 이 결과가 모든 공동 최적화가 무의미하다는 뜻은 아닙니다. 별도 표 3의 새 작업 240건에서는 공동 결정 126건, 순차 결정 122건이며 복귀 순서 학습을 켜고 꺼도 총계가 같았습니다. 표 5의 41.94–48회는 과거 48개 집단에서 다섯 쌍의 정책 비교별로 기존 사용자 순이득 부호를 정확히 판정하는 최악 배치의 기대 쌍 검사량입니다. 미래 GPU 실행 비용의 보편 하한이 아닙니다. Neutral과 Relay가 큰 모델로 보낸 신규 작업은 각각 15건, 13건입니다. 두 방법의 총계가 같아도 동등성의 증거로는 부족합니다.

Relay R6, Table 2. Fresh online deployment. Neutral assigns equal odds to each return order.   /   Unpublished experiment

Relay R6, Which Returning Agent Should Keep Its Cache? Internal manuscript

[한계와 대조 실험](limitations.md#method-16)

## 50 · NetGenie · Which congestion signals should a rule use?

A WebRTC bitrate controller gets up to 1,200 LLM conversations per search.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Inner loop | Keep signals fixed | Test new bitrate rules on the same signals. |
| Outer loop | Revise the signals | Check which signals track available capacity. |
| Joint search | 1,200 conversations | Changing both at once gives mean QoE 0.23. |
| Nested search | 513 conversations | The two loops raise mean QoE to 0.50. |

**A simulator knows link capacity. Logs cannot show how an untried model would answer.**

안쪽 루프에서는 혼잡을 표현하는 변수를 고정하고 비트레이트 규칙을 바꿉니다. 바깥쪽 루프에서는 여러 규칙의 기록을 모아 어떤 변수가 실제 대역폭과 함께 변하는지 봅니다. 그림 9a는 두 탐색 방식의 평균 체감 품질(QoE)을 비교하며, 실제 배포 중 정책 교체를 검증한 실험과는 구분해야 합니다. 모델 배정에 적용하려면 후보를 만든 요청과 평가할 요청을 나누고 선택하지 않았던 모델의 응답도 일부 직접 채점해야 합니다.

Xiao et al., arXiv 2612.15033 (2026), Fig. 9a

[Xiao et al., arXiv 2612.15033 (2026), Fig. 9a](https://arxiv.org/abs/2612.15033)

[한계와 대조 실험](limitations.md#method-17)

## 51 · LUMINA · Which GPU designs improve on the A100?

LLMCompass simulates one GPT-3 layer with a batch of 8 and 2,048 input tokens.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Reference | A100 | Estimate both latency and chip area. |
| Diagnosis | Vary resource budgets | Use the bottleneck to choose a design change. |
| Simulation | 20 candidates | Revise the rule when predictions miss. |
| Selection | 6 of 20 | Both latency and area beat the reference. |

**The six designs still need testing on other workloads and against real hardware.**

FP16과 텐서 병렬도 8을 적용한 실험에서 LLM은 시뮬레이터 코드와 자원별 민감도를 바탕으로 후보를 골랐습니다. LLMCompass로 20개를 평가하는 데 약 일주일이 걸렸고 6개가 면적과 지연에서 A100을 앞섰습니다. 별도 지붕선 모형 실험에서 나온 17.5배는 좋은 설계를 찾는 표본 효율을 뜻합니다. 다른 입력 길이와 배치에서도 후보 순위가 유지되는지 독립적인 비용 모형과 실장비로 확인할 필요가 있습니다.

Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4

[Zhang et al., arXiv 2603.05904v1 (2026), §§5.2–5.3, Tables 3–4](https://arxiv.org/html/2603.05904v1)

[한계와 대조 실험](limitations.md#method-18)

## 52 · OptiFlow · Who decides when a GPU sends each chunk?

All-Gather on 32 A100 GPUs requires every GPU to receive all input chunks.

| Stage | Action or value | What changes |
| --- | --- | --- |
| LLM | Choose transfers | Specify which chunks each GPU should send. |
| Scheduler | Order the transfers | Compile a schedule that respects dependencies. |
| Hardware | Time the schedule | Use the measurements to revise the proposal. |
| Best case | 3.75× vs. NCCL | The gain depends on the test configuration. |

**A deployment must run the schedule often enough to recover the cost of the search.**

LLM은 전용 언어로 데이터 이동을 기술하고 결정론적 스케줄러가 실행 순서를 정합니다. 새로운 후보를 고를 때 실측값을 사용하되 모델 가중치는 바꾸지 않습니다. 초록의 NCCL 대비 3.75배, TACCL 대비 5.12배, TE-CCL 대비 3.28배는 각각 최대값입니다. 같은 메시지 크기와 토폴로지에서 탐색 시간까지 합쳐 몇 번 재사용해야 이득이 나는지 비교해야 합니다.

Long et al., APNet 2026, abstract

[Long et al., APNet 2026, abstract](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/)

[한계와 대조 실험](limitations.md#method-19)

## 53 · Tutel · How does a busy expert change the schedule?

In SwinV2-MoE, different batches send different numbers of tokens to each expert.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Routing | Count tokens | Find the busiest expert in this batch. |
| Execution | Adjust parallelism | Keep the tensor layout as the pipeline changes. |
| 64 GPUs | 429 vs. 835 images/s | Fairseq and Tutel on the same inference task. |
| 128 GPUs | 375 vs. 792 images/s | Tutel reaches 2.11× the Fairseq rate. |

**The full system includes faster communication. The table cannot isolate scheduling gains.**

전문가가 처리할 토큰 수에 따라 병렬화 방식과 파이프라인을 바꾸고 텐서 배치는 유지합니다. 표 7에서 64개 GPU의 추론 처리량은 Fairseq 대비 1.95배, 128개에서는 2.11배입니다. 2,048개 A100에서 보고한 5.75배는 단일 MoE 층의 수치입니다. 통신 커널을 고정하고 스케줄만 바꿔 얻는 효과를 따로 재야 합니다.

Hwang et al., MLSys 2023, Fig. 1 and Table 7

[Hwang et al., MLSys 2023, Fig. 1 and Table 7](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf)

[한계와 대조 실험](limitations.md#method-20)

## 54 · SuperBench · How much testing does a GPU node need?

A 30-day simulation compares test time per node and mean time between incidents.

| Stage | Action or value | What changes |
| --- | --- | --- |
| No tests | 0 h of testing | Incidents occur 11.59 h apart on average. |
| All tests | 100.40 h of testing | Mean time between incidents rises to 236.26 h. |
| Selected tests | 7.96 h of testing | Risk and test cost guide the selection. |
| Outcome | 262.05 h apart | That is 1.11× the interval under full testing. |

**Longer uptime can raise the incident count. The selected tests saw more incidents.**

Selector는 노드별 위험과 검사 비용으로 항목을 고르고 Validator는 측정값을 학습한 기준과 비교합니다. 표 4의 평균 장애 간격은 무검사 대비 22.61배지만 전체 검사 대비로는 1.11배입니다. 모의실험은 전체 검사가 모든 결함을 잡는다고 가정했고 선택 검사에서는 장애가 평균 4.79건으로 전체 검사보다 0.16건 많았습니다. 실제 배포에서는 학습 때 보지 못한 결함에 대한 검출률도 같은 가동 시간 기준으로 비교해야 합니다.

Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8

[Xiong et al., USENIX ATC 2024, Table 4 and Fig. 8](https://www.usenix.org/system/files/atc24-xiong.pdf)

[한계와 대조 실험](limitations.md#method-21)

## 55 · ClickNP · Can a packet filter keep up with the link?

A programmable FPGA runs a chain of network functions on a 40 Gbps link.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Program | C-like modules | Connect packet processing stages in software. |
| Compilation | FPGA pipeline | Different stages can work on different packets. |
| Prototype | 40 Gbps | The pipeline keeps up across packet sizes. |

**Line rate leaves one question open. How much time does a policy change take?**

패킷 필터처럼 반복되는 처리를 여러 모듈로 나눈 뒤 FPGA에서 파이프라인으로 실행합니다. 저자들은 프로토타입이 패킷 크기에 관계없이 40 Gbps 회선 속도를 달성했다고 보고합니다. 에이전트 스케줄러에 적용하려면 호스트에 남는 분기와 상태 갱신 비용을 따로 재야 합니다. 동일한 정책을 CPU와 FPGA에서 실행하고 변경 빈도를 늘리면서 재구성 시간까지 포함해 비교할 수 있습니다.

Li et al., SIGCOMM 2016, abstract

[Li et al., SIGCOMM 2016, abstract](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/)

[한계와 대조 실험](limitations.md#method-22)

## 56 · KV-Direct · How far can the network card take a lookup?

A client reads a key from a general-purpose in-memory key-value store.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Request | Remote lookup | A programmable network card handles the key. |
| Memory access | PCIe transfer | The card reads the value from host memory. |
| One card | Up to 180 million ops/s | The design overlaps memory accesses. |
| Ten cards | 1.22 billion ops/s | Aggregate rate on a single server. |

**Attention caches move different amounts of data. Compare bytes per lookup, too.**

이 논문의 KV는 범용 키와 값입니다. 네트워크 카드가 호스트 주메모리에 접근하므로 CPU 병목을 줄인 뒤에는 PCIe 처리량과 지연이 중요해집니다. 카드 한 장의 최대 처리량과 열 장의 합산 처리량은 연산 크기와 부하를 맞춘 뒤 비교해야 합니다. LLM 캐시에 적용할 때는 같은 PCIe 대역폭에서 블록 크기별 전송량과 복귀 요청의 p99를 함께 재는 편이 좋습니다.

Li et al., SOSP 2017, abstract

[Li et al., SOSP 2017, abstract](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/)

[한계와 대조 실험](limitations.md#method-23)

## 57 · NetKernel · Can three gateways share fewer CPU cores?

The authors replayed traffic from three busy application gateways.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Separate stacks | 3 × 4 = 12 cores | Each VM reserves enough CPU for its own peak. |
| Applications | 3 × 1 = 3 cores | Move TCP work out of the guest VMs. |
| Shared TCP | 5 + 1 = 6 cores | Five run the stack. One runs CoreEngine. |
| Total | 3 + 6 = 9 cores | The same traffic needs 25% fewer cores. |

**Overlapping bursts leave less spare capacity for the gateways to share.**

같은 TCP 처리를 여러 가상 머신에서 반복하는 대신 공용 네트워크 모듈에 모읍니다. 기존에는 각 게이트웨이의 피크에 맞춰 네 코어씩 확보했지만 공유하면 세 게이트웨이의 합산 피크만 감당하면 됩니다. 세 코어 절약은 그림 8의 실제 트래픽 재생 결과입니다. 세 피크를 의도적으로 겹친 뒤 총 코어 수를 고정하고 격리 방식과 공유 방식의 p99를 비교하면 효과가 사라지는 조건을 찾을 수 있습니다.

Niu et al., USENIX ATC 2020, §6.1, Fig. 8

[Niu et al., USENIX ATC 2020, §6.1, Fig. 8](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11)

[한계와 대조 실험](limitations.md#method-24)

## 58 · SmartSwitch · What can a switch safely let a policy change?

Azure uses SONiC DASH to run network services on a single T1 switch.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Specification | P4 behavior | Define the permitted packet operations. |
| Execution | Fixed DASH pipeline | Keep the processing stages in a fixed order. |
| Hardware | One T1 switch | Combine network and data processing units. |
| Deployment | 1.53 Tbps | Power efficiency is 1.8× the previous model’s. |

**A fixed pipeline limits what a new rule can express. Exceptions need a separate test.**

P4 명세가 동작을 정의하고 고정된 DASH 파이프라인이 허용된 처리를 수행합니다. 한 대의 T1 스위치에 NPU와 DPU를 통합한 구조로, 저자들은 네트워크 서비스 처리량 1.53 Tbps와 이전 세대 대비 약 1.8배의 전력 효율을 보고합니다. 이를 스케줄러에 응용하려면 자동 생성된 규칙이 바꿀 수 있는 상태와 연산을 먼저 한정해야 합니다. 표현할 수 없는 요청의 비율과 예외 처리 지연을 따로 측정할 수 있습니다.

Wu et al., NSDI 2026, abstract

[Wu et al., NSDI 2026, abstract](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng)

[한계와 대조 실험](limitations.md#method-25)

## 59 · Forerunner · When can an earlier execution be reused?

Forerunner tracked 13 million live Ethereum transactions before and after consensus.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Before consensus | Speculative execution | Run a transaction under possible states. |
| After consensus | Check constraints | Reuse a path if the actual state permits it. |
| Heard early | 8.39× faster | This subset covers 95.71% of transactions. |
| All transactions | 6.06× faster | The overall speedup includes unseen arrivals. |

**Reusing an agent response also requires checking whether its tool inputs have changed.**

거래를 미리 받으면 몇 가지 가능한 상태에서 실행하고 경로별 재사용 조건과 중간 결과를 보관합니다. 실제 상태가 조건을 만족할 때만 경로를 재사용합니다. 전파 단계에서 관측한 거래의 평균 가속비 8.39배와 전체 거래의 가속비 6.06배는 분모가 다릅니다. 에이전트에 적용하려면 도구 결과의 버전과 문맥이 달라진 사례에서 잘못된 재사용 비율과 조건 판정 비용을 함께 재야 합니다.

Guo et al., SOSP 2021, abstract

[Guo et al., SOSP 2021, abstract](https://www.microsoft.com/en-us/research/publication/forerunner-constraint-based-speculative-transaction-execution-for-ethereum/)

[한계와 대조 실험](limitations.md#method-26)

## 60 · EpiCoder · Which model writes better code on one try?

Greedy pass@1 for Qwen2.5-Coder-7B-Instruct and EpiCoder-Qwen-7B, respectively.

| Stage | Action or value | What changes |
| --- | --- | --- |
| Training data | Function hierarchy | Extract a tree of features from source code. |
| New exercises | Vary subtree size | Generate tasks of different depth and breadth. |
| BigCodeBench | 20.3% vs. 27.7% | EpiCoder leads on the Hard Complete subset. |
| HumanEval+ | 84.1% vs. 82.3% | Qwen2.5-Coder now leads by 1.8 points. |

**The ranking changes by benchmark. Scheduler code needs its own tests for policy failures.**

EpiCoder는 코드에서 기능을 계층적으로 추출한 뒤 하위 트리의 깊이와 폭을 바꿔 훈련 문제를 합성합니다. 표 1에서 EpiCoder는 BigCodeBench-Hard Complete에서 7.4%포인트 앞서지만 HumanEval+에서는 1.8%포인트 낮습니다. 이 수치만으로 스케줄러 코드의 안전성을 예측하기는 어렵습니다. 동일한 생성 토큰 예산을 주고 처음 보는 메모리 제약과 정책 복구 경로를 실행해 위반 횟수를 비교해야 합니다.

Wang et al., ICML 2025, Table 1

[Wang et al., ICML 2025, Table 1](https://arxiv.org/html/2501.04694v3)

[한계와 대조 실험](limitations.md#method-27)
