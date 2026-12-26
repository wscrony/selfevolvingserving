"""Source for the bilingual film. Numbers refer to saved outputs in the same directory."""
from pathlib import Path
import json
base=Path(__file__).resolve().parent
S=[]
def scene(key,title,chart,lines,tag=None):
    rows=[x.split('|') for x in lines.strip().split('\n')]
    assert len(rows)==3 and all(len(r)==4 for r in rows)
    S.append(dict(scope=scope,tag=tag or evidence,ref=ref,part=part,key=key,title=title,rows=rows,chart=chart))
part="field";scope='Trace study   /   Research question';evidence='OUR EXPERIMENTS';ref='Nixon et al. 2026, FreeInference  ·  Exgentic  ·  AgentTrace  ·  RouterBench trajectories  ·  Mooncake  ·  BurstGPT'
scene('e01','Does a faster system finish your task sooner?',
['flow','Two software agents finish their tests and wait for a final report.',[['Choose','Can the policy change?'],['Time','Who finishes first?'],['Compare','Who fell behind?']]],"""
Starting point|The earlier two-job example showed a possible conflict.|앞에서는 코딩 에이전트 두 개가 테스트를 마치고 결과를 보고하는 상황을 봤습니다. 먼저 처리할 작업을 바꾸면 한 명은 늦을 수 있었습니다.|Two agents finished testing. Changing who reports first could delay one of them.
New evidence|Here we replay recorded calls and time a real model separately.|이번에는 공개 실행 기록에 남은 입력 길이와 출력 길이, 호출 사이의 간격을 사용합니다. 별도로 실제 그래픽 카드에서도 추론 시간을 쟀습니다.|We replay recorded lengths and gaps. We also time inference on a physical GPU.
Paired comparison|Each policy gets the same work. We match the outcomes by job.|두 정책에 같은 작업을 주고, 작업 번호를 따라가며 누가 빨라지고 누가 늦어졌는지 확인하겠습니다.|We match each job under both policies to see who gains and who loses.
""")
scene('e02','What did we actually run?',
['flow','The four papers make decisions at different points.',[['Author code','SymbioSys functions'],['CPU replay','Three policy tests'],['GPU timing','One model, one GPU']]],"""
Decision code|We ran the authors’ quality and placement functions on graded tasks.|첫 번째 방법에서는 저자가 공개한 품질 검사와 모델 선택 코드를 가져와, 채점이 끝난 실제 작업 기록에 적용했습니다.|For SymbioSys we ran the authors’ decision functions on independently graded runs.
Serving model|We implemented the other three decision rules in our own replay engines.|나머지 세 논문은 공개된 규칙을 직접 구현했습니다. 논문의 전체 시스템과 실행 환경까지 재현한 것은 아닙니다.|We implemented parts of three published mechanisms. The authors’ complete clusters were unavailable.
Measurement|We timed real model calls with synthetic token IDs and recorded lengths.|실제 그래픽 카드 실험에서도 원래 문장 대신 같은 길이의 토큰을 넣었습니다. 이 실험으로는 정답률을 판단할 수 없습니다.|The GPU ran tokens at recorded lengths. It did not solve or grade the original tasks.
""")
part='field-symbio';scope='01   /   SymbioSys';ref='Du et al.  ·  arXiv 2612.32668v2, §3.4 and Table A1  ·  RouterBench trajectories  ·  field/sym';evidence='AUTHOR FUNCTIONS  /  OUR TRANSFER TEST'
scene('e03','Can twenty software repairs certify a faster model?',
['bars','SWE-bench Verified   /   cases solved out of 20 during calibration',[['Kimi K3',17,'17 / 20','base'],['DeepSeek V4 Flash',16,'16 / 20'],['Allowed loss',1,'1 task','warn']]],"""
Source|Du et al. test workflow changes before serving the next request.|첫 논문은 심비오시스입니다. 작업을 실행하기 전에, 더 빠른 모델로 바꾸더라도 품질이 유지되는지를 확인합니다.|Du and colleagues check whether a faster assignment preserves quality.
Adapter|One graded agent workflow is one choice in this experiment.|이번 실험에서는 하나의 코드 수정 작업 전체를 한 번의 선택으로 취급했습니다. 같은 스무 문제에서 두 모델의 정답을 셉니다.|We treat one entire graded repair workflow as the unit of choice.
Decision|The alternative solves one fewer problem and passes the check.|기준 모델은 열일곱 개, 대체 모델은 열여섯 개를 해결했습니다. 한 문제 차이까지 허용하므로 더 빠른 대체 모델이 통과합니다.|The faster model solves 16 instead of 17. A one-task drop passes this check.
""")
scene('e04','What happens on the next 91 repairs?',
['bars','A fixed split   /   solved tasks on the same held-out problems',[['Original choice',68,'68 / 91','base'],['Faster choice',61,'61 / 91','bad'],['Net loss',7,'7 tasks','bad']]],"""
Held out|15 fixes are lost and 8 previously missed fixes are gained.|선택에 쓰지 않은 아흔한 문제에서는 원래 풀던 열다섯 문제를 놓치고, 대신 여덟 문제를 새로 풀었습니다.|The switch loses 15 existing fixes and gains eight others on held-out work.
Repeat|Verified loses over 5 percentage points in 43 of 240 switches.|표본을 바꿔 오백 번 반복했습니다. 실제 모델을 바꾼 이백사십 번 중 마흔세 번에서 정답률이 오 퍼센트포인트 넘게 떨어졌습니다.|Across 500 overlapping splits, 43 of the 240 switches lost more than five percentage points.
Counterevidence|Mean accuracy rose 1.46 points on Verified. Multilingual lost 13.01.|모델을 바꾼 경우만 평균하면 이 데이터에서는 오히려 좋아졌습니다. 다국어 문제에서는 평균 십삼 퍼센트포인트가 떨어졌습니다.|Mean accuracy rose on Verified but fell on Multilingual. The sampled problems matter.
""")
part='field-agent';scope='02   /   AgentServeSim';ref='Rajib et al.  ·  arXiv 2606.09613v3, Eq. 8 and Appendix A  ·  FreeInference and Exgentic  ·  field/agent';evidence='OUR CPU REPLAY'
scene('e05','Which returning program gets the next slot?',
['flow','Rajib et al.   /   A lower score runs earlier.',[['Past service','Square root of time'],['Context','Add a size penalty'],['Protection','Subtract a cache credit']]],"""
Decision|The scheduler sees earlier service, context size and cache protection.|라집 연구진의 방법입니다. 도구를 실행하고 돌아온 작업들이 한 자리를 두고 경쟁합니다. 지금까지 받은 서비스가 길면 순위가 내려갑니다.|Rajib and colleagues rank returning programs by service so far, context size and protection.
Tradeoff|A large protected context can jump ahead of a smaller job.|입력이 길수록 불리하지만, 보호된 캐시가 있으면 그만큼 더 큰 혜택을 받아 앞으로 나올 수 있습니다.|A large protected context can get enough credit to move ahead of a smaller job.
Unknown output|The length of the next answer is hidden when the rule fires.|문제는 앞에 세운 작업이 이번에 답을 얼마나 길게 쓸지는 아직 알 수 없다는 점입니다.|The next answer length stays hidden until the selected call runs.
""")
scene('e06','The average improves while some programs wait',
['bars','FreeInference, July   /   modeled high load, 3,170 held-out programs',[['Over 20% faster',1666,'1,666'],['Over 20% slower',526,'526','bad'],['Within 20%',978,'978','base']]],"""
Reference|PLAS gives precedence to less service received so far.|비교 대상은 지금까지 서비스 받은 시간이 적은 작업부터 처리합니다. 같은 작업들로 부하를 높여 두 정책을 비교했습니다.|The reference prioritizes programs with less service so far. Both face identical high load.
Result|Mean completion time fell 11.20%. Yet 526 jobs took over 20% longer.|칠월 기록에서 평균 완료 시간은 십일 퍼센트 줄었습니다. 그런데 오백스물여섯 작업은 오히려 이십 퍼센트 넘게 느려졌습니다.|July mean completion fell 11.20%, while 526 programs took over 20% longer.
Cross-check|August shows the same split. Mean falls 11.40%, 839 of 5,329 lose over 20%.|팔월에도 비슷합니다. 평균은 좋아졌지만 팔백서른아홉 작업은 이십 퍼센트 넘게 더 기다렸습니다.|August repeats the pattern. The mean falls, yet 839 of 5,329 jobs take over 20% longer.
""")
scene('e07','Why can a tiny cache loss matter?',
['bars','Retail agent workload   /   extra seconds per job in one selected replay',[['Total increase',105.04,'105.04 s','bad'],['Extra waiting',104.36,'104.36 s','warn'],['Extra service',.67,'0.67 s','base']]],"""
Mechanism|Less cache reuse adds work. Later calls wait behind it.|소매 업무에서 지연이 컸던 한 실행을 분해했습니다. 캐시를 덜 재사용해서 늘어난 계산은 작업당 일 초도 안 됩니다.|In one severe retail run, the extra computation per program was under one second.
Queue|Over 99% of the additional time came from waiting.|그런데 뒤따르는 호출들이 줄을 섰습니다. 작업당 백오 초의 추가 지연 중 백사 초 이상이 대기 시간이었습니다.|Waiting accounted for over 104 of the 105 additional seconds per program.
Sensitivity|10 of 100 runs regress over 10% and 9 gain over 10%. Halving reuse removes large losses.|도착 간격을 바꾼 백 번 중 열 번에서 평균이 십 퍼센트 넘게 악화됐습니다. 재사용 길이를 절반으로 줄이면 그런 경우는 사라졌습니다.|Ten of 100 new schedules regressed over 10%. Halving inferred prefix reuse removed that result.
""")
part='field-shadow';scope='03   /   ShadowSched';ref='Wang et al.  ·  arXiv 2612.14428v1, §4 and Appendix A  ·  Mooncake ToolAgent  ·  field/shadow';evidence='OUR CPU REPLAY  /  SHORTENED CHECK'
scene('e08','Can the router still rescue the next request?',
['bars','Wang et al.   /   first-token budget misses among 8,032 later arrivals',[['Chat-C1',877,'877','base'],['Selected router',236,'236'],['New misses',49,'49','bad']]],"""
Choose a router|Rank policies on past traffic. Test them on later arrivals.|왕 연구진의 섀도 스케줄러입니다. 이전 트래픽을 재생해서 서버 배정 규칙을 고르고, 이후에 들어온 요청에서 시험했습니다.|Wang and colleagues replay traffic to choose a router. We test on later arrivals.
Benefit|Mean time to first token fell from 1.578 to 1.055 seconds.|첫 토큰까지의 평균 시간은 삼분의 일 줄었습니다. 늦었던 요청 중 육백아흔 개가 제시간에 첫 토큰을 받았습니다.|Mean first-token time fell by a third. The selected router rescued 690 requests.
New failures|49 previously timely calls became late. We use 20 minutes of validation.|반대로 마흔아홉 개는 새로 늦어졌습니다. 이 자료가 짧아 논문의 여섯 시간 검증을 이십 분으로 줄인 결과입니다.|Another 49 calls became late. With this short trace we could validate for only 20 minutes.
""")
scene('e09','One request arrives after every queue has filled',
['time','At 3,452.999 s   /   tan shows queueing, color shows computation',6.5,3.264,[['Old history',2.719,3.021],['New history',5.406,5.708]]],"""
Same work|A 5,026-token prompt needs 0.302 seconds of computation in either run.|한 요청을 따라갑니다. 입력은 오천이십육 토큰입니다. 계산에는 어느 쪽이든 약 영 점 삼 초가 걸립니다.|Follow one 5,026-token prompt. Both runs need 0.302 seconds of modeled computation.
Different queues|Earlier placements changed the backlog. The fastest server takes 5.708 s.|이전 요청들의 배정이 달라져 줄이 길어졌습니다. 네 서버 중 가장 빠른 곳을 골라도 오 점 칠 초가 걸립니다.|Earlier routing decisions filled the queues. Even the best available route now takes 5.708 seconds.
Too late to reroute|48 of 49 have no timely route if the earlier placements stay fixed.|이전 배정을 그대로 두면 새로 늦어진 마흔아홉 건 중 마흔여덟 건은 마지막에 서버만 바꿔서는 살릴 수 없었습니다.|For 48 of 49 new misses, changing only the last routing decision could not rescue the request.
""")
part='field-rsi';scope='04   /   RSI-Scale';ref='Lan et al.  ·  arXiv 2612.40527v1, §§4.1, 5.2, 6.1 and 7.2  ·  Our code in field/rsi';evidence='OUR REIMPLEMENTATION  /  CPU'
scene('e10','What must a new policy prove before it runs?',
['flow','Lan et al.   /   The score rewards sustained output across input orders.',[['Generate','Admission and routing'],['Validate','Check every test order'],['Select','Beat the strongest seed']]],"""
Scope|The paper deploys live policies for large offline data synthesis jobs.|란 연구진의 알에스아이 스케일은 대량의 학습 데이터를 만드는 시스템입니다. 실제 서버에서 실행 도중 정책까지 교체합니다.|Lan and colleagues switch scheduling code on live clusters that generate training data.
Our implementation|We search a finite set of admission and routing rules on two modeled workers.|저희는 두 서버를 가정하고, 동시에 받을 작업 수와 순서, 서버 배정 규칙을 조합했습니다. 정책을 쓰는 언어 모델은 재현하지 않았습니다.|We search a finite set of admission and routing rules on two modeled workers. We omit the LLM writer.
Question|Will a policy that passes the score help the next group of agents?|검증 때 모든 순서에서 기준을 넘긴 정책이 다음 작업 묶음에서도 좋을까요? 그리고 개별 작업은 어떻게 될까요?|A policy clears the throughput test. What happens to the next group and to each job?
""")
scene('e11','A change of order is only one kind of change',
['flow','FreeInference   /   disjoint sets of recorded human-driven agent turns',[['First 32','Search on two orders'],['Same 32','Validate on four more'],['Next 32','Freeze and test']]],"""
Data|Six days of public logs give 8,559 multi-call user turns.|실제 사용자가 에이전트를 쓴 엿새 기록에서 여러 번 모델을 호출한 사용자 요청 팔천오백쉰아홉 개를 추렸습니다.|Six days of public logs give 8,559 human-driven turns with multiple calls.
Qualification|Count tokens in a fixed time window while runnable work remains queued.|처음 서른두 작업으로 정책을 찾습니다. 대기 작업이 충분할 때, 일정한 시간 안에 생성한 토큰을 세어 순서를 바꿔 가며 검증합니다.|On the first 32 jobs, we count tokens inside a common window with sustained demand.
Transfer|The next 32 have new lengths and tool waits. This is an offline test.|다음 서른두 작업은 응답 길이와 도구 대기 시간 자체가 달라집니다. 시간 순으로 묶은 오프라인 검증입니다.|The next 32 bring different lengths and tool gaps. This is an offline transfer test.
""")
scene('e12','How often did the selected policy carry over?',
['bars','FreeInference   /   number of complete 64-job groups',[['All groups',133,'133','base'],['Eligible score',79,'79','warn'],['Policy changed',65,'65']]],"""
Coverage|54 groups lack a valid comparison window. We exclude them.|백서른세 묶음 중 쉰네 묶음에서는 공통 검증 조건을 충족하지 못했습니다. 이 경우를 정책 실패로 세지 않았습니다.|Of 133 groups, 54 lack a valid comparison window. We do not count them as failures.
Selection|The strongest starting policy stays in place in 14 eligible groups.|남은 일흔아홉 묶음 중 열네 묶음은 기존 정책을 유지했습니다. 예순다섯 묶음에서 정책을 교체했습니다.|Fourteen eligible groups keep their seed. Sixty-five select a different policy.
Transfer|18 of 65 lose throughput through 90% of output on new jobs.|교체한 예순다섯 묶음 중 열여덟 묶음은 새 작업에서 출력의 구십 퍼센트를 만들 때까지의 처리량이 떨어졌습니다.|On new jobs, 18 of 65 changes reduced throughput through the first 90% of output.
""")
scene('e13','The last tenth changes the conclusion',
['bars','Average relative throughput change across 65 paired groups',[['Through 90% of output',12.91,'+12.91%'],['Through final output',1.21,'+1.21%','warn']]],"""
Two clocks|Divide output by time. First stop at 90%, then wait for everyone.|같은 실행에 두 개의 시계를 놓습니다. 하나는 전체 토큰의 구십 퍼센트가 나올 때 멈춥니다.|On the same run, stop one clock when 90% of the output has arrived.
Last completion|The 95% resampling interval for full throughput spans −1.56% to +3.77%.|나머지 십 퍼센트까지 기다리면 평균 개선 폭이 일 퍼센트대로 줄어듭니다. 표본을 다시 뽑으면 개선 여부도 불확실합니다.|Waiting for everyone reduces the mean gain to 1.21%. The interval includes zero.
Interpretation|A nearly empty cluster can still have one very long chain left.|다른 작업은 다 끝났는데, 한 에이전트만 도구를 부르고 응답을 받는 과정을 반복하면 이런 차이가 생깁니다.|A single remaining agent may keep alternating between tool calls and model replies.
""")
scene('e14','A lower miss count can hide newly late users',
['bars','2,080 paired jobs   /   a deadline based on the calibration reference',[['Newly late',122,'122','bad'],['Rescued',162,'162'],['Net reduction',40,'40','base']]],"""
External test|Budget = the reference completion time at the 90th percentile in calibration.|실제 고객 마감 정보는 공개되지 않았습니다. 그래서 기준 정책에서 열 건 중 아홉 건이 끝나는 시간을 실험용 마감으로 정했습니다.|We set an experimental deadline at the reference’s calibration 90th percentile. Real user deadlines are unknown.
Match by job|413 late jobs become 373. Of the old misses, 162 recover.|기존에는 사백열세 건이 늦었습니다. 이 중 백예순두 건이 새 정책 덕분에 제시간에 끝났습니다.|Of the 413 previous misses, 162 now finish on time.
Hidden cost|122 other jobs become late. In 11 groups, output rate rises and misses increase.|반대로 백스물두 건이 새로 늦어져 모두 삼백일흔세 건이 됩니다. 열한 묶음에서는 처리량이 오르면서 마감 위반도 늘었습니다.|Another 122 became late. In 11 groups, both the 90% output rate and the miss count rose.
""")
scene('e15','Follow one long prompt through the admission queue',
['time','July, block 11, job 5   /   tan = time before first service, color = rest of job',10200,8084,[['Original rule',38.5,6316],['Short first',3853,9202]]],"""
Recorded job|445,822 input tokens on the first call, 22 calls, 2,754 output tokens.|칠월 사례 한 건을 따라가겠습니다. 첫 입력이 사십사만 토큰을 넘습니다. 이후 도구를 쓰며 총 스물두 번 모델을 호출합니다.|This July job starts with over 445,000 input tokens and calls the model 22 times.
Simultaneous load|With eight jobs active, a short-prompt rule defers first service by over an hour.|동시에 여덟 작업을 받는데, 짧은 입력부터 들여보내니 이 작업은 첫 계산을 시작하기 전에 한 시간 넘게 기다립니다.|Admitting eight jobs at a time and taking short prompts first delays the first service by over an hour.
One change|Restore arrival order alone. This job finishes in 6,316 modeled seconds again.|새 정책에서 입장 순서만 원래대로 되돌렸습니다. 다시 마감 안에 끝납니다. 그림의 시간은 모형에서 계산한 값입니다.|Restore arrival order alone and this job finishes on time again. These are simulated seconds.
""")
scene('e16','How much harm comes from reordering?',
['bars','Jobs taking more than twice their previous time   /   same 2,080 evaluations',[['Selected rules',315,'315','bad'],['Restore arrival order',67,'67'],['Recorded arrival gaps',211,'211','warn']]],"""
Policy effect|315 jobs take over twice as long. 699 take less than half as long.|두 배 넘게 걸린 작업은 삼백열다섯 개입니다. 절반도 안 걸린 작업은 육백아흔아홉 개로 더 많았습니다.|315 jobs take more than twice as long. A larger group of 699 takes less than half as long.
Order only|Restoring arrival order cuts the count to 67 and the 90% rate gain to 5.12%.|입장 순서만 되돌리면 심하게 느려진 작업은 예순일곱 개로 줄어듭니다. 대신 처리량 이득도 줄어듭니다.|Restoring admission order cuts severe slowdowns to 67. It also gives up some throughput.
Arrival control|Keep the new policy and restore recorded gaps instead. This job now meets its budget.|이번에는 정책을 두고 실제 도착 간격을 복원했습니다. 아까 본 작업은 이제 제때 끝납니다. 동시 도착 여부가 중요합니다.|Keep the new rule but restore arrival gaps. The example now finishes on time.
""")
part='field-lengths'
scene('e16b','Long inputs account for a disproportionate share',
['bars','Over twice as long   /   eight shortest and eight longest first prompts per group',[['Shortest inputs',12,'12 / 520','base'],['Longest inputs',131,'131 / 520','bad'],['Longest, restore FIFO',13,'13 / 520']]],"""
Grouping|Rank the first prompts within each group. Compare the outer quarters.|어떤 작업이 위험한지 확인해 보겠습니다. 각 묶음의 첫 입력을 길이순으로 세워서, 가장 짧은 여덟 개와 긴 여덟 개를 비교합니다.|Within each group of 32 we compare the eight shortest inputs with the eight longest.
Exposure|2.3% of the shortest and 25.2% of the longest took over twice as long.|짧은 쪽에서는 열두 건, 긴 쪽에서는 백서른한 건이 두 배 넘게 걸렸습니다. 긴 입력 쪽에서는 네 건 중 한 건입니다.|Completion times more than doubled for 2.3% of short inputs and 25.2% of long inputs.
Intervention|Changing admission alone brings the longest group down to 13 of 520.|입장 순서만 도착 순서로 바꾸면, 긴 쪽에서 두 배 넘게 걸린 경우가 열세 건으로 줄어듭니다.|Restoring first-in, first-out admission cuts that count from 131 to 13 for the longest inputs.
""")
part='field-audit'
scene('e17','When four shuffles produce just one decision',
['flow','A stricter offline check   /   hold the selected policy fixed',[['62 of 65','Same admission order'],['Four waves','Eight arrivals at a time'],['Later work','Wait for calibration to end']]],"""
Weak test|Sorting all available prompts can undo every input shuffle.|입력을 네 번 섞어도 정책이 다시 길이순으로 정렬합니다. 예순두 묶음에서는 검사한 입장 순서가 사실상 하나였습니다.|Sorting by prompt length canceled the input shuffle in 62 of 65 cases.
Two changes|896 of 2,080 started before calibration ended. Retest later jobs in four waves.|원래 시험 작업 중 팔백아흔여섯 개는 검증이 끝나기 전에 시작했습니다. 이번엔 검증이 끝난 뒤의 작업만 골라 여덟 개씩 네 차례 도착시켰습니다.|We stagger arrivals in four waves and test only after calibration finishes.
Same score|34 groups qualify. 29 pass the original scoring rule in replay, 5 fail, 31 lack a score.|이번에는 같은 처리량 심사 기준을 적용했습니다. 서른네 묶음 중 다섯 묶음이 통과하지 못했습니다. 나머지 서른한 묶음은 채점할 수 없었습니다.|With the same score, 29 pass and five fail. Another 31 lack a valid scoring window.
""")
scene('e17b','A score that reverses on the next workload',
['flow','August group 34   /   the largest score loss among five failures',[['+30.61%','Validation vs. seed'],['−14.85%','Later work vs. seed'],['−7.67%','Restore the limit to 12']]],"""
Selection|Replace 12 active jobs with 4. Admit short inputs first. Prefer the last server.|팔월의 삼십사 번 묶음을 보겠습니다. 동시 작업 수를 열두 개에서 네 개로 줄이고 짧은 입력부터 받아 이전 서버를 선호합니다.|In August block 34 we admit four jobs, prioritize short inputs and prefer the previous server.
Reversal|The seed is the reference. One losing order sets the score to the worst ratio.|검증 점수는 삼십 퍼센트 넘게 올랐습니다. 새 작업에서는 네 순서 중 하나라도 지면 가장 낮은 비율을 씁니다. 그 결과 약 십오 퍼센트 하락합니다.|The seed equals the reference here. Once any order loses, the worst throughput ratio sets the score.
Diagnosis|Restoring concurrency alone reduces the loss. Another order still loses.|동시 실행 한도만 원래대로 바꾸면 손실은 절반 정도로 줄어듭니다. 그래도 다른 도착 순서에서 여전히 기준에 못 미칩니다.|Restoring the 12-job limit cuts the loss to 7.67%. It does not fix every ordering.
""")
scene('e17c','Why two busy servers can deliver fewer tokens',
['bars','August group 34   /   output tokens per second in the selected rule’s worst ordering',[['Seed',27.411,'27.41','base'],['Four active',23.340,'23.34','bad'],['Twelve active',29.811,'29.81']]],"""
Accounting|The service model splits time into input work, output and idle time.|문제가 된 네 번째 도착 순서만 확대합니다. 두 서버에서 입력을 읽는 시간과 출력을 만드는 시간, 쉬는 시간을 따로 셉니다.|Zoom in on order four. We split worker time between input processing, decoding and idling.
Bottleneck|Input processing grows from 82.87% to 85.19%. Idle time is just 0.22%.|기다리는 작업은 충분합니다. 서버가 노는 시간은 일 퍼센트도 안 됩니다. 다만 입력을 처리하는 비중이 늘어서 출력할 시간이 줄었습니다.|With four active jobs the servers barely idle, but more time goes to input processing.
Control|At 12 active jobs, 18.63% of time goes to output. This order now wins.|동시 작업 수를 열두 개로 복원하면 이 순서에서는 출력에 쓰는 시간이 늘어나 기존 방식보다 빨라집니다. 다른 순서까지 보장하지는 않습니다.|Restoring 12 active jobs lifts decoding time from 14.59% to 18.63%. This order now wins.
""")
scene('e18','Do these effects survive a less crowded replay?',
['bars','Recorded arrival gaps after the calibration cutoff   /   2,080 evaluations',[['Newly late',77,'77','bad'],['Rescued',76,'76'],['Over twice as long',202,'202','warn']]],"""
Timing|Wait for calibration to end, then retain the next jobs’ actual arrival gaps.|여기서는 검증이 끝난 후의 작업을 뽑고, 실제 도착 간격도 살려서 재생했습니다. 여러 구간에서 일부 작업이 겹칩니다.|After calibration finishes, preserve actual arrival gaps. Some test windows overlap.
Distribution|77 become late and 76 recover. There are 2,069 distinct jobs.|새로 늦어진 작업은 일흔일곱 건, 다시 제때 끝난 작업은 일흔여섯 건입니다. 합계로는 차이가 한 건뿐입니다.|77 newly late and 76 rescued leave a net difference of just one.
Implication|Mean time falls 8.73%. 202 take over twice as long and 423 take less than half.|평균 완료 시간은 거의 구 퍼센트 줄었습니다. 하지만 이백두 건은 두 배 넘게 걸렸고 사백스물세 건은 절반도 걸리지 않았습니다. 실제 고객 마감은 알 수 없습니다.|The people waiting change even when the total hardly moves. Actual customer deadlines were unavailable.
""")
scene('e18b','A control where changing order makes no difference',
['flow','AgentTrace   /   MBPP programming tasks and NL2Bash shell commands',[['7 of 20','Groups that changed'],['−0.09%','Mean rate to 90% in bursts'],['0 changes','Use the recorded spacing']]],"""
Input|We also ran 224 held-out coding programs from seven changed groups.|이번에는 파이썬 코드와 셸 명령을 생성한 실행 기록을 사용했습니다. 정책을 바꾼 일곱 묶음에 시험 작업이 이백스물네 개 있습니다.|We test 224 coding programs in the seven groups where validation changed the policy.
Burst|16 programs newly miss the budget. 25 recover. Throughput barely changes.|동시에 몰리면 열여섯 작업이 새로 늦어지고 스물다섯 작업은 제때 끝납니다. 처리량 변화는 거의 없습니다.|With simultaneous arrivals, 16 programs become late and 25 recover. Mean throughput barely moves.
Recorded gaps|All completion times agree under the recorded spacing.|기록에 남은 실제 간격을 주면 모든 작업의 완료 시간이 같습니다. 순서를 바꿀 만큼 대기 작업이 쌓이는지부터 봐야 합니다.|With the recorded spacing, all paired times agree. Reordering needs competing work.
""")
part='field-rollback';scope='04   /   RSI-Scale · rollback';ref='Lan et al., §4 and Fig. 8   ·   Our cumulative-output rule and timings   ·   field/rsi/rollback.py';evidence='OUR CONTROL  /  MODELED SWITCH'
scene('e18c','Could a rollback prevent the delay?',
['flow','65 later groups of 32   /   simultaneous arrivals after the calibration cutoff',[['Start','Run the seed policy'],['At 5%','Switch between calls'],['Every 5%','Compare cumulative output']]],"""
Reference|Use the time the calibration reference took to finish as our clock.|원 논문에는 문제가 생기면 이전 정책으로 되돌아가는 장치가 있습니다. 그 장치가 개별 지연까지 막아 줄까요? 여기서는 검증 작업의 기준 실행 시간을 시계로 씁니다.|The paper supports rollback. Can that protect individual jobs? We use the reference calibration duration as our clock.
Continuity|Keep assigned calls. Pin the first new turn of each active job to its last server.|기준 시간의 오 퍼센트가 지나면 정책을 바꿉니다. 이미 배정한 호출은 유지하고, 진행 중인 작업의 다음 호출은 이전 서버에 보냅니다.|We switch at 5%. Existing assignments stay in place. Each active job returns once to its previous server.
Our test|Revert instantly if total tokens fall behind an unchanged parallel run.|별도로 기존 정책도 계속 돌린다고 가정합니다. 같은 간격마다 누적 출력이 조금이라도 뒤처지면 즉시 복귀합니다. 이 조건은 저희가 정한 것입니다.|At each check, revert on any cumulative output deficit. This ideal parallel comparison is our own test.
""")
scene('e18d','Rollback helps, but some delays never raise an alarm',
['bars','Jobs taking over twice as long as the unchanged seed   /   2,080 evaluations',[['Without rollback',112,'112','bad'],['Check every 5%',70,'70','warn'],['Check every 1%',42,'42']]],"""
No rollback|With a mid-run switch, 112 jobs take over twice as long.|이번에는 실행 도중에 정책을 바꿨습니다. 복귀를 허용하지 않으면 백열두 건이 두 배 넘게 걸립니다.|A mid-run switch leaves 112 jobs taking over twice as long without rollback.
Main check|54 of 65 groups revert. 44 slowdowns disappear and two new ones appear.|예순다섯 묶음 중 쉰네 묶음에서 복귀했습니다. 심한 지연 마흔네 건이 사라지고 두 건이 생겨서 일흔 건이 남았습니다.|Reverting in 54 groups removes 44 severe delays but creates two. Seventy remain.
Faster checks|24 of the 70 occur without an alarm. Checking five times as often leaves 42 in total.|일흔 건 중 스물네 건은 경보가 한 번도 울리지 않은 묶음에서 생겼습니다. 검사 횟수를 다섯 배로 늘려도 전체에서 마흔두 건이 남습니다.|Of those 70, 24 occur in groups with no alarm. Five times as many checks still leave 42 delays overall.
""")
scene('e18e','One job takes 6.86 times as long without an alarm',
['time','July block 7   /   job 6   /   tan shows waiting until the first service',5100,3808.36,[['Seed',336.26,697.38],['Switched',4391.83,4782.58],['Restore FIFO',554.31,863.31]]],"""
Input|The first request carries 292,967 tokens. Three calls complete the job.|칠월 칠 번 묶음에서 여섯 번 작업을 보겠습니다. 첫 요청에 약 이십구만 토큰이 들어 있고 모델을 세 번 호출합니다. 기존에는 육백구십칠 초에 끝났습니다.|Job 6 has a long first prompt and three calls. The original policy finishes it in 697 seconds.
Switch|The new policy starts this job at 4,392 seconds, after its 3,808-second budget.|새 정책은 마감인 삼천팔백팔 초가 지나도 첫 호출을 시작하지 않았습니다. 완료까지 걸린 시간이 기존의 여섯 점 팔육 배입니다.|The switched policy starts this job after its budget has already expired. It takes 6.86 times as long.
Control|Restoring arrival order alone brings the job back inside its budget.|동시 실행 한도와 배치 규칙은 그대로 두고 입장 순서만 되돌렸습니다. 이제 팔백육십삼 초에 끝납니다.|Keep the new limit and placement. Restoring arrival order alone cuts completion time to 863 seconds.
""")
scene('e18f','Could a faster cumulative counter have caught it?',
['curve','Cumulative output tokens   /   July group 7, both workers',[['6,888','Seed output'],['12,559','Output with the switch'],['+2.05%','Rate through final output']]],"""
Output|Other jobs are generating tokens while job 6 waits.|기존 방식이 이 작업을 끝낸 시점에 새 정책은 이미 만 이천 개 넘는 토큰을 만들었습니다. 다른 작업의 출력이 지연을 가린 겁니다.|The new policy has produced 12,559 tokens elsewhere. The seed has produced 6,888.
Check|We compare at the switch and all 1,066 later decode boundaries. The lead never goes negative.|교체 시점과 이후 토큰 생성 속도가 변하는 지점 천예순여섯 곳을 확인했습니다. 그 사이는 직선이라서 새 정책의 누적 출력은 한순간도 뒤처지지 않았습니다.|Compare at all 1,066 later boundaries. Output is linear in between. The switched policy never falls behind.
Scope|This applies to cumulative output. A short-window rate or a per-job timer can differ.|따라서 누적량만 보는 복귀 조건은 이 사례를 놓칩니다. 짧은 구간의 처리량이나 개별 대기 시간을 직접 관찰하면 결과가 달라질 수 있습니다.|A cumulative counter misses this delay. A rolling rate or a job timer could behave differently.
""")

part='field-gpu';scope='05   /   GPU measurements';ref='Our measurement   ·   NVIDIA RTX 4090   ·   Qwen3-0.6B, BF16   ·   field/gpu';evidence='REAL FORWARD PASSES  /  RECORDED LENGTHS'
scene('e19','What can we measure on one GPU?',
['flow','An admission test under controlled load',[['16 calls','Use recorded lengths'],['4 at a time','Pad to the longest input'],['Run twice','Reverse policy order']]],"""
Input|Each call uses synthetic token IDs at a recorded final-call length.|이제 실제 그래픽 카드 한 장에서 실험합니다. 기록에서 마지막 호출의 입력과 출력 길이만 가져옵니다. 원문은 사용하지 않습니다.|We use only the final call lengths from the logs. Token identities are synthetic.
Execution|Run Qwen3-0.6B. Decode to the recorded length. Count useful tokens only.|열여섯 개를 동시에 대기시키고 네 개씩 묶습니다. 실제 모델을 실행하면서 각 요청의 길이만큼만 유효한 출력으로 셉니다.|Sixteen calls queue together. We execute four at once and count useful output only.
Comparison|The first 16 select a rule. Each later group runs twice per rule.|처음 열여섯 개로 순서를 고르고 다음 묶음으로 시험합니다. 어느 정책을 먼저 실행하느냐도 바꿔 두 번씩 쟀습니다.|Select an order on the first 16 calls. Test later groups twice per rule, alternating which runs first.
""")
scene('e20','One rule passes on airline calls and fails on retail',
['bars','Airline   /   validation throughput with long prompts first, relative to FIFO',[['Shuffle 1',9.3,'+9.3%'],['Shuffle 2',3.5,'+3.5%'],['Shuffle 3',6.8,'+6.8%']]],"""
Related workloads|These are new recordings from the same benchmark family used by RSI-Scale.|먼저 논문도 사용한 벤치마크 계열을 별도 기록으로 확인합니다. 긴 입력부터 묶는 정책을 도착 순서와 비교합니다.|These are separate traces from a benchmark family also used in RSI-Scale.
Airline|All three orders pass on the 16 calibration calls.|항공 업무에서는 세 가지 검증 순서 모두 처리량이 높아져 후보 정책을 채택했습니다.|The airline candidate wins on all three validation orders and is selected.
Retail|One validation order loses 6.4%. The original policy stays in place.|소매 업무에서는 한 순서에서 육 퍼센트 넘게 낮아집니다. 이때는 기존 정책을 유지합니다.|Retail loses 6.4% on one validation order. The gate keeps FIFO.
""")
scene('e21','The GPU finished more tokens per second. Who waited?',
['bars','Airline   /   48 later calls, development budget of 4.144 seconds',[['Late with FIFO',18,'18 / 48','base'],['Late with long first',21,'21 / 48','bad'],['Newly late',17,'17 / 48','warn']]],"""
Transfer|Full output rate rose 3.07%. Mean completion time rose 7.5%.|항공 업무의 다음 마흔여덟 호출에서 전체 처리량은 삼 퍼센트 올랐습니다. 그런데 평균 완료 시간은 칠 점 오 퍼센트 늘었습니다.|On the next 48 calls the final output rate rose 3.07%. Mean completion took 7.5% longer.
Paired result|The late count rose by three. 17 became late and 14 recovered.|실험용 마감을 넘긴 호출은 세 개 늘었습니다. 세부적으로는 열일곱 개가 새로 늦어졌고 열네 개가 구제됐습니다.|Three more calls missed the experimental deadline. Seventeen became late and 14 recovered.
Limits|One GPU, fixed batches, no live traffic or answer grading.|이것은 한 장의 그래픽 카드에서 순서의 효과를 잰 결과입니다. 논문 전체 시스템의 장애율로 해석할 수 없습니다.|The measurement isolates order on one GPU. It does not estimate deployment failures.
""")
scene('e22','A new workload on the GPU rewards shorter inputs first',
['bars','FreeInference   /   64 later calls   /   useful output tokens per second',[['FIFO, full run',23.292,'23.29','base'],['Short first, full run',28.476,'28.48'],['Short first, to 90%',31.586,'31.59']]],"""
Admission|Short prompts first wins all three validation orders on the first 16 calls.|이제 논문의 평가 목록에 없는 프리 인퍼런스 기록을 사용합니다. 처음 열여섯 개로 검사하니 짧은 입력부터 묶는 방식이 세 순서에서 모두 이겼습니다.|FreeInference is outside the paper’s reported workloads. Short prompts first wins all three validation orders.
Measurement|Padded input drops from 1,062,596 to 832,592 positions. Full rate rises 22.26%.|다음 예순네 호출을 비슷한 길이끼리 묶으니 빈칸까지 포함한 입력 크기가 줄었습니다. 마지막까지 잰 처리량은 이십이 퍼센트 올랐습니다.|Grouping similar lengths reduces padded input. The final output rate rises by 22.26%.
Distribution|Mean time drops from 21.42 to 12.52 s. Eight more than double. 31 take under half.|평균 완료 시간은 이십일 초에서 십이 초대로 줄었습니다. 서른한 건은 절반도 안 걸렸지만 여덟 건은 두 배 넘게 걸렸습니다.|Mean time falls 41.6%. Thirty-one finish in under half the time, while eight take more than twice as long.
""")
scene('e23','Follow call 34 through four batches',
['batch','Numbers are call IDs. Bar length represents input size. Call 34 has 15,591 input and 19 output tokens.',[['Batch 1','FIFO finishes in 3.85 s'],['Batch 4','Wait 12.84 s to start'],['19.68 s','5.11× the original time']]],"""
Arrival order|This is the second call in the third group of 16. FIFO starts it immediately.|예순네 개 중 서른네 번째 호출입니다. 입력은 만 오천 토큰이 넘고 출력은 열아홉 개입니다. 도착 순서에서는 첫 배치로 바로 시작합니다.|This call is second in its group. FIFO puts it in batch one and finishes in 3.85 seconds.
Reordered|It now waits for three batches. Its new batch pads to 23,127 input positions.|길이순으로 바꾸면 세 배치를 기다립니다. 마지막 배치에서도 가장 긴 입력에 맞춰 이만 삼천 토큰이 넘는 길이로 계산합니다.|After sorting, it waits for three batches. Its new batch pads to 23,127 input positions.
Both runs|5.10× and 5.11× in two runs. Neither rule misses the 53.32 s test budget.|두 번 모두 다섯 배 넘게 걸렸습니다. 다만 이번 실험의 마감은 오십삼 초가 넘어서 두 정책 모두 마감 위반은 없었습니다.|Both runs show over five times the delay. No call misses the 53.32-second experimental budget in either policy.
""")

scene('e24','Which GPU results describe an approved change?',
['cohorts','All recorded GPU cohorts   /   full rate and completion time relative to first-in, first-out',[]],"""
Decision|Keep FIFO unless the candidate clears the throughput check.|마지막으로 그래픽 카드에서 측정한 워크로드를 나란히 보겠습니다. 승인 표시가 있어야 실제로 선택된 순서입니다. 보류된 경우 기존 순서를 유지합니다.|An approved row is a selected change. If validation holds the change, FIFO stays in place.
Diagnostic|For a held rule, the measurements show what would have happened if used.|보류하더라도 비교를 위해 후보 순서를 별도로 실행했습니다. 이 수치는 만약 적용했다면 어떻게 되었을지를 보여줍니다.|We time a rejected alternative separately. Its measurements describe a control run only.
Read across|Higher throughput and shorter average time can coexist with individual delays.|행마다 처리량과 평균 시간만 보지 마시고, 오른쪽에서 두 배 넘게 걸린 요청과 절반도 안 걸린 요청을 함께 비교해 보세요.|Read the last columns together. They count calls that took over twice as long or under half the time.
""")
part='field-close';scope='06   /   What remains open';ref='Our interpretation   ·   See field/rsi/audit.md, reversals.md and strata.md for the paired checks.';evidence='RESEARCH QUESTION'
scene('e30','What should policy validation protect?',
['flow','A decision rule can pass one test and fail another.',[['Before release','Vary jobs and arrivals'],['During rollout','Track delays by input size'],['After a change','Count both harm and benefit']]],"""
Transfer|Different shuffles can collapse to one execution. Test new work too.|첫째, 같은 작업을 계속 섞어도 실제 순서는 같을 수 있습니다. 검증이 끝난 뒤 새로 들어온 작업으로도 성능을 확인해야 합니다.|Different shuffles can produce one execution order. Test genuinely later work as well.
Objective|Offline synthesis values aggregate throughput. A deadline is an extra constraint.|둘째, 원 논문의 목표는 대량 데이터 생성의 처리량입니다. 대화형 서비스에 쓰려면 개별 사용자의 대기 시간이라는 조건을 추가해야 합니다.|RSI-Scale targets offline synthesis throughput. Interactive use adds a per-job requirement.
Question|How much throughput can we retain while bounding delays for each group?|결국 중요한 질문은 이겁니다. 입력이 긴 사용자도 대기 시간이 지나치게 늘지 않도록 하면서 처리량 이득을 얼마나 지킬 수 있을까요?|How much throughput can a new policy keep while limiting slowdowns for each group?
""")
(base/'script.json').write_text(json.dumps(S,indent=1,ensure_ascii=False))
