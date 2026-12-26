"""English on-screen text and Korean narration. See README.md for sources."""
import json
from pathlib import Path
items=[]
def page(part,title,tag,chart,lines,ref):
    rows=[r.split('|') for r in lines.strip().splitlines()]
    assert len(rows)==3 and all(len(r)==4 for r in rows)
    items.append(dict(part='field-'+part,key='slo%02d'%len(items),scope='RSI-Scale   /   Service objectives',tag=tag,ref=ref,title=title,chart=chart,rows=rows))
def flow(t,*v):return ['flow',t,v]
def bars(t,*v):return ['bars',t,v]
src='Lan et al.  ·  RSI-Scale, §§4–6 and p. 23  ·  arXiv:2612.40527v1'
fi='Our CPU replay   /   FreeInference, six days   ·   65 policy changes   ·   Two workers with fixed recorded call durations'
gpu='Our archived GPU measurements   /   RTX 4090   ·   Qwen3-0.6B   ·   Fixed batches of four   ·   Two passes'
page('slo','If a task takes twice as long, did it miss a deadline?','PAPER  /  OUR QUESTION',
 flow('Lan et al.   ·   RSI-Scale: Evolving Agentic Data Synthesis Systems at Scale in Minutes',
 ['A request','One model call'],['An agent turn','Calls, tools and waits'],['A service objective','Which clock matters?']),"""
What we measure|A code assistant can call the model many times for one request.|코딩 도우미에게 오류 하나를 고쳐 달라고 합시다. 코드를 읽고 테스트하고 고치는 동안 모델을 여러 번 부릅니다.|One repair may take several model calls, with tests between them.
Paper objective|RSI-Scale searches for higher throughput in offline data synthesis.|원 논문은 오프라인 학습 데이터를 더 많이 만들기 위해 실행 기록으로 처리 정책을 찾습니다.|RSI-Scale optimizes offline data synthesis throughput.
Our question|How much output survives if the same share must finish on time?|이번에는 서비스 기준을 하나 더 붙입니다. 제시간에 끝내는 비율을 같게 맞추면 초당 출력은 얼마나 달라질까요?|We add a service constraint. How much output remains at equal on-time shares?
""",src+'   ·   Our independent scheduler replay')
page('slo','Three clocks measure different events','SERVICE SOURCES',
 flow('A service-level objective (SLO) must specify both the event and its clock.',
 ['First token','Under 2 s, then ≤35 ms/token'],['One complete call','Under 30 s for generation'],['One agent turn','900 s or 3,600 s limit']),"""
Huawei xDeepServe|First response and subsequent generation speed are measured separately.|화웨이는 첫 토큰까지 이 초 미만, 이후에는 토큰당 삼십오 밀리초를 목표로 합니다. 긴 입력은 별도 처리하기도 합니다.|Huawei reports two targets. A fast first token alone does not suffice.
GitLab Duo|Code generation under 30 s is a non-streaming call screen here.|깃랩 듀오는 코드 생성 응답에 삼십 초 미만을 씁니다. 여기서는 호출이 끝날 때까지 걸린 시간을 비교합니다.|We transfer GitLab Duo’s generation threshold to individual calls.
AWS AgentCore|15 min for synchronous requests. The harness defaults to one hour.|아마존의 동기 요청 제한은 십오 분입니다. 실행 도구의 기본 제한은 한 시간입니다. 둘은 별개입니다.|AWS publishes timeouts. We choose the required share ourselves.
""",'Huawei Cloud §7.2   ·   GitLab Duo, Code Suggestions runbook   ·   Amazon Bedrock AgentCore, invocation limits')
page('slo','What do the original gateway records show?','OBSERVED  /  NO POLICY ATTRIBUTION',
 bars('FreeInference   ·   139,778 streamed calls with usable timings   ·   External thresholds',
 ['First token under 2 s',63484,'63,484','base'],['≤35 ms per later token',138793,'138,793','base'],['Both conditions',63153,'63,153']),"""
Original records|Six days contain 8,559 multi-call turns. Two calls lack usable timing.|먼저 실제 기록을 봅니다. 여섯 날의 기록에서 첫 토큰 시간을 쓸 수 없는 호출 두 건을 뺐습니다.|We start with the recorded gateway times and exclude two unusable calls.
Bottleneck|Generation speed passes much more often than the first token.|후속 토큰은 대부분 빠릅니다. 반면 첫 토큰을 이 초 안에 받은 호출은 절반이 안 됩니다.|Most calls pass the generation-speed test. Fewer than half pass the first-token test.
Scope|The trace contains no customer deadline or experimental scheduler.|이 수치는 공개 기록에 다른 서비스의 기준을 대입한 값입니다. 고객 계약 위반율로 읽을 수는 없습니다.|These external thresholds tell us nothing about the source service’s own contract.
""",'Nixon et al.  ·  FreeInference   /   Huawei Cloud xDeepServe, §7.2   ·   See identity.json')
page('slo','Replay the same work before changing the load','OUR EXPERIMENT  /  CPU',
 flow('The seed is the strongest eligible starting rule in the original validation. Both policies stay fixed during testing.',
 ['32 earlier turns','Search and validate'],['Freeze the pair','Seed and promoted policy'],['32 later turns','Start after calibration ends']),"""
Choose|Rules set admission order, concurrency and placement.|앞의 서른두 작업으로 동시에 받아들일 수와 순서, 어느 서버로 보낼지를 정합니다. 기존 정책과 새 정책을 고정합니다.|A finite set of rules replaces the paper’s policy writer.
Replay|65 switches × 32 turns = 2,080 evaluations and 34,070 calls.|검증이 끝난 뒤 시작한 작업을 두 정책에 똑같이 넣습니다. 정책이 바뀐 예순다섯 구간에서 이천팔십 번 평가합니다.|We compare 2,080 turn evaluations on the same 34,070 calls.
Clock|Hold recorded call durations fixed. Add queueing at two workers.|기록된 호출 시간은 그대로 두고 앞단의 두 서버에서 기다리는 시간을 더합니다. 원래 서비스의 대기도 이미 들어 있을 수 있습니다.|The gateway duration can include upstream waiting. Only the extra queue changes.
""",fi)
page('slo','At the original arrival times, which score improves?','OUR EXPERIMENT  /  FIXED LOAD',
 flow('Count every useful output token through the final completion, including idle time within a test block.',
 ['Call deadline','841 more calls on time'],['Turn deadline','59 fewer turns on time'],['Output rate','Down 0.21%']),"""
Calls under 30 s|29,191 → 30,032 of 34,070. More model calls meet the threshold.|같은 도착 간격에서 삼십 초 안에 끝난 모델 호출은 팔백마흔한 건 늘었습니다.|At fixed arrivals, 841 more model calls finish within the threshold.
Turns by 900 s|1,760 → 1,701 of 2,080. A turn can miss even if later calls are fast.|그런데 사용자가 요청한 작업 전체를 보면 십오 분 안에 끝난 건 오히려 쉰아홉 건 줄었습니다.|Yet 59 fewer complete turns finish within 15 minutes.
Full output rate|10.069 → 10.048 tokens/s. The pooled change is −0.21%.|모든 작업이 끝날 때까지 센 초당 토큰 수는 거의 같습니다. 왜 두 기준은 서로 다른 방향으로 갈까요?|Throughput changes by only −0.21%. Why do the two counts move in opposite directions?
""",fi)
page('slo','The wait moves in front of the first call','OUR EXPERIMENT  /  ONE CHANGE AT A TIME',
 bars('Mean time from arrival to first service   ·   Same output lengths and the same tool gaps',
 ['Seed',45.37,'45.37 s','base'],['Promoted',150.86,'150.86 s','bad'],['Restore concurrency',43.07,'43.07 s']),"""
Before admission|Mean time to first service rises by 105.49 s.|기존에는 첫 서비스를 받기까지 평균 사십오 초를 기다립니다. 새 정책에서는 백오십일 초입니다.|The average turn waits 105 seconds longer before any work starts.
After admission|Waiting across later calls falls from 96.85 to 56.85 s per turn.|일단 시작한 작업은 뒷부분에서 사십 초를 절약합니다. 하지만 처음에 더 기다린 시간을 만회하지 못합니다.|Later calls save 40 seconds per turn, too little to recover the extra initial wait.
Control|Restore only the old admission limit. Timely turns rise to 1,763.|처리 순서와 배치는 그대로 두고 동시 실행 개수만 복원했습니다. 제시간에 끝난 작업이 천칠백예순세 건으로 돌아왔습니다.|Changing only the concurrency limit recovers the original on-time count and three more.
""",fi)
page('capacity','How do we hold attainment at exactly 90%?','OUR ANALYSIS  /  OFFLINE CAPACITY',
 flow('For each policy, keep the same work and vary only the time between arriving turns.',
 ['218 load points','Include simultaneous arrivals'],['Match the share','Mix two measured replays'],['Compare rates','Tokens divided by total time']),"""
Sweep|Shorter gaps create more competition. Longer gaps can leave workers idle.|작업을 더 자주 보내면 줄이 길어집니다. 간격을 늘리면 늦는 작업은 줄어도 서버가 쉴 수 있습니다.|We stretch or compress arrival gaps, keeping each turn’s calls unchanged.
Match|If two runs attain 89% and 91%, giving each half the repeats yields 90%.|예를 들어 한 부하에서 팔십구 퍼센트, 다른 부하에서 구십일 퍼센트라면, 같은 작업 집합을 절반씩 반복해 구십 퍼센트를 맞춥니다.|Example only. Equal repetitions at 89% and 91% attainment average to 90%.
Measure|Choose the fastest such mixture on the grid. Pool time before dividing.|이렇게 목표를 맞추는 조합 중 처리량이 가장 큰 것을 찾습니다. 사후에 추정한 용량입니다.|We divide total output by total elapsed time. This estimates capacity after testing.
""",fi+'   ·   Experimental attainment targets')
page('capacity','The answer reverses when we change the deadline','OUR ANALYSIS  /  LOAD MIXTURES',
 bars('FreeInference   ·   Relative change in useful tokens per second at equal expected attainment',
 ['30 s per call   /   90%',10.56,'+10.56%'],['900 s per turn   /   90%',8.76,'−8.76%','bad'],['3,600 s per turn   /   95%',4,'−4.00%','bad']),"""
Model call|At 90%, throughput rises from 7.47 to 8.26 tokens/s.|두 정책 모두 모델 호출의 구십 퍼센트를 삼십 초 안에 끝내게 맞추면, 새 정책이 십 점 오육 퍼센트 더 처리합니다.|Matching the share of individual calls favors the new policy.
Whole turn|At 90%, throughput falls from 5.01 to 4.57 tokens/s.|같은 구십 퍼센트라도 작업 전체가 십오 분 안에 끝나야 한다면, 새 정책의 처리량이 팔 점 칠육 퍼센트 낮아집니다.|At 90% for whole turns, the selected policy loses 8.76%.
Longer budget|At 95% by one hour, the rate falls from 14.64 to 14.06 tokens/s.|한 시간 기준으로 구십오 퍼센트를 맞춰도 사 퍼센트 줄었습니다. 요청 단위와 작업 단위를 구분해야 합니다.|At a one-hour deadline and 95% attainment, the new policy still loses 4%.
""",fi+'   ·   16,912,675 tokens per pass')
page('capacity','What if arrival times cannot move?','OUR ANALYSIS  /  FIXED ARRIVALS',
 flow('FreeInference   ·   900 seconds per turn   ·   Preserve exactly 1,760 timely turns out of 2,080',
 ['Apply all changes','1,701 on time'],['Screen on past work','1,754 on time'],['Hindsight ceiling','1,760 on time, +0.080%']),"""
All promotions|Applying all 65 policies misses the original target by 59 turns.|이제 도착 시각을 고정합니다. 정책을 모두 바꾸면 제시간에 끝나는 작업이 쉰아홉 건 모자랍니다.|At fixed arrivals, rolling out every change falls 59 turns short.
Past-only check|Accept 46 updates that preserve or improve the earlier count. Six short.|과거 기록에서 성공 수가 줄지 않은 마흔여섯 번만 바꿔도 여섯 건이 부족합니다.|Screening on earlier work still leaves six fewer timely turns.
Oracle|Knowing the future, keep 15 changes. Sixteen new misses offset 16 rescues.|미래를 다 안다고 해도 이 후보들로 같은 성공 수를 유지할 때 최대 이득은 영 점 영팔 퍼센트입니다. 기한을 놓친 작업 열여섯 건은 새로 생깁니다.|A hindsight choice gains at most 0.080% in this menu, with 16 losses and 16 rescues.
""",fi+'   ·   Oracle chooses only seed or candidate per block')
page('capacity','How much survives on other service traces?','OUR EXPERIMENT  /  SINGLE CALLS',
 flow('xDeepServe timing screen   ·   Two modeled workers   ·   4,000 input and 80 output tokens/s per worker',
 ['BurstGPT','8,617 / 8,704 in both runs'],['Conversation','At most 424 / 800'],['ToolAgent','At most 1,118 / 1,440']),"""
BurstGPT|At 99% attainment the two grid peaks are 7.305 and 7.375 tokens/s.|버스트 지피티에서는 두 정책 모두 팔천육백열일곱 건을 제때 끝낸 부하를 찾았습니다. 처리량 차이는 일 퍼센트 미만입니다.|The best two qualifying loads differ. Both have exactly 8,617 timely calls, a 0.95% rate gain.
Mooncake Conversation|Even without waiting, only 53% could meet the first-token deadline.|문케이크 대화 기록은 대기 시간을 영으로 해도 이 서버 속도로는 절반 정도만 첫 토큰 기한을 맞춥니다.|The modeled prefill alone rules out 90% attainment on Conversation.
Mooncake ToolAgent|At most 77.6% qualify. No 90% rate can be compared on either trace.|도구 사용 기록도 상한이 칠십팔 퍼센트 미만입니다. 이 상황을 성능 차이가 영이라고 적으면 안 됩니다.|With these workers the target is infeasible. No gain can be assigned.
""",'Our CPU controls   /   Mooncake FAST 2025 release and BurstGPT   ·   Each request is independent   ·   See capacity.md')
page('gpucheck','Even a matching count can hide two reversals','OUR GPU DATA  /  NL2BASH',
 ['time','GPU call 1   ·   1,562 input tokens and 224 output tokens   ·   Four calls per batch',33,30,[['Arrival order',0,7.34],['Long inputs first',0,30.15]]],"""
Earlier policy|Call 1 starts in batch 1 and finishes in 7.34 s.|이번에는 실제 그래픽 카드로 실행한 기록입니다. 명령어 생성 요청 일 번은 원래 첫 묶음에서 칠 점 삼사 초 만에 끝납니다.|We timed real model execution using synthetic IDs and recorded call lengths.
Selected policy|The same call moves to batch 4 and finishes in 30.15 s.|긴 입력부터 처리하자 일 번이 네 번째 묶음까지 밀립니다. 삼십 초를 근소하게 넘깁니다.|Long prompts go first. Call 1 now misses the 30-second threshold.
Other side|Call 16 moves from batch 4 to 2. It improves from 30.22 to 14.57 s.|반대로 십육 번은 네 번째에서 두 번째로 당겨져 삼십 초 넘게 걸리던 일이 십오 초 안에 끝납니다.|Call 16 moves in the opposite direction and now passes.
""",gpu)
page('gpucheck','How much does the GPU comparison tell us?','OUR GPU DATA  /  ARCHIVED PAIRS',
 flow('Hold the measured ordering fixed, then score both runs against the same strict time limit.',
 ['Under 30 s','27 → 28 of 32'],['Under 10 s','8 → 8 of 32'],['Useful output','104.49 → 106.98 tokens/s']),"""
Generation|At 30 seconds, two lose and three recover. The net change is one.|삼십 초 기준으로 두 건이 새로 늦고 세 건이 회복됐습니다. 전체로는 한 건이 더 통과합니다.|At 30 seconds, attainment improves, so this is not an exact tie.
Completion tolerance|At 10 seconds, five lose and five recover. Both pass only 25%.|십 초 기준을 적용하면 통과 수가 여덟 건으로 같습니다. 다섯 건씩 서로 바뀝니다. 통과율 자체는 사분의 일에 불과합니다.|Ten seconds is a different completion threshold. Equal shares can both be too low.
Interpretation|Throughput gains 2.38%. The ordering is only one part of the scheduler.|이때 처리량 이득은 이 점 삼팔 퍼센트입니다. 단일 그래픽 카드에서 순서의 효과만 분리한 결과입니다.|The 2.38% gain tests ordering on one GPU. It does not measure a deployed cluster.
""",gpu+'   ·   GitLab Duo runbook')
page('accounts','Do the same accounts lose repeatedly?','OUR EXPERIMENT  /  2,069 UNIQUE TURNS',
 bars('900 s per turn   ·   Newly late among turns that the seed finished in time',
 ['Shortest quarter',2.89855,'12 / 414','base'],['Longest quarter',10.245,'46 / 449','bad'],['All turns',5.654,'99 / 1,751','warn']),"""
Deduplicate|Remove 11 repeated evaluations. Use the earliest replay of each turn.|중복된 평가 열한 건을 제거합니다. 기존에는 통과했던 작업 중 짧은 입력에서는 약 삼 퍼센트가 새로 늦습니다.|We keep one result per turn. The shortest quarter loses 2.9% of previously timely turns.
Long prompts|10.2% newly late, about 3.5 times the short-prompt rate.|긴 입력에서는 십 점 이 퍼센트로 세 배 반입니다. 각 구간 안에서 첫 입력의 길이로 네 그룹을 만들었습니다.|The longest quarter has about 3.5 times the new-miss rate.
Accounts|25 of 82 eligible accounts lose twice or more. Thirteen span multiple blocks.|기존에 두 차례 이상 통과한 계정 여든두 개 중 스물다섯 개가 두 번 이상 새로 기한을 놓쳤습니다.|Twenty-five accounts lose timely service at least twice. Thirteen do so across blocks.
""",fi+'   ·   Aggregate counts only')
page('accounts','Is an account itself the risk factor?','OUR ANALYSIS  /  EXPOSURE CONTROL',
 bars('Pairs of newly late turns belonging to one account   ·   Three new misses contribute three pairs',
 ['Observed in replay',149,'149','bad'],['Match window',141.66,'141.7','base'],['Match window and length',157.67,'157.7','base']),"""
Count pairs|A frequent account naturally has more opportunities to lose.|많이 사용하는 계정은 늦는 일도 여러 번 생길 수 있습니다. 같은 계정에서 새로 늦은 작업 두 개를 한 쌍으로 셉니다.|An account with many turns has more chances to lose service twice.
Control|Randomly reassign misses within window and length group. Expect 157.7 pairs.|같은 시간 구간과 입력 길이 그룹 안에서 지연을 무작위로 배정했을 때의 기댓값이 실제 관측보다 큽니다.|The matched random reference expects more pairs than the observed 149.
Conclusion|Repeated harm is visible. Extra account-specific concentration is unproven.|반복 피해는 있지만 특정 계정이기 때문에 더 피해를 본다는 증거는 부족합니다. 작업 길이와 대기 시간을 함께 봐야 합니다.|Track long prompts and waiting. This comparison does not establish account-specific harm.
""",fi+'   ·   Exact conditional expectation')
page('accounts','The service objective changes the decision','OUR CONCLUSION  /  SCOPE',
 flow('In the fixed-duration replay the bottleneck moves from later calls to admission.',
 ['Protect calls','Check response latency'],['Protect turns','Budget the first wait'],['Before rollout','Test who crosses the line']),"""
Use the right clock|Per-call improvements need not carry through to an agent turn.|모델을 한 번 부를 때마다 빨라져도 사용자가 일을 맡긴 순간부터 재면 결과가 달라집니다.|Measure from the point at which the user starts waiting.
Check sensitivity|At fixed arrivals, the token-cost model gains 142 timely turns. Fixed durations lose 59.|토큰 비용으로 계산하면 제시간에 끝난 작업이 백마흔두 건 늘지만, 기록된 시간을 쓰면 쉰아홉 건 줄어듭니다.|Changing the service-time model reverses the sign. Neither replay estimates live incidents.
Open challenge|Validate the full turn under changed demand and protect long inputs.|앞으로 풀 문제는 새 부하에서도 작업 전체의 마감과 긴 입력을 보호하면서 얼마나 더 처리할 수 있느냐입니다.|A deployment test must count complete turns, including those still waiting to start.
""",src+'   ·   Added service constraints and analysis by us')
(Path(__file__).parent/'script.json').write_text(json.dumps(items,ensure_ascii=False,indent=1))
