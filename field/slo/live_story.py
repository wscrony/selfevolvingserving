"""Append the population checks and forward passes to the published SLO story."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
load=lambda filename:json.loads((here/filename).read_text())
items=load('script.json')
def page(part,title,tag,chart,lines,ref):
    rows=[r.split('|') for r in lines.strip().splitlines()]
    assert len(rows)==3 and all(len(r)==4 for r in rows)
    items.append(dict(part='field-'+part,key='slo%02d'%len(items),
        scope='RSI-Scale   /   Service objectives',tag=tag,ref=ref,title=title,chart=chart,rows=rows))
def flow(t,*v):return ['flow',t,v]
def bars(t,*v):return ['bars',t,v]
gpu='Our GPU test  ·  RTX 4090  ·  Qwen3-0.6B  ·  Synthetic IDs, fixed lengths'
fi='Our FreeInference replay   ·   Fixed gateway times   ·   32 held-out turns per block'
pop=load('populations.json')
def value(key,n=1730,metric='sync',goal=.9):
    return next(r for r in pop[key][str(n)]['rows'] if r['target']==metric and r['goal']==goal)
page('scope','Which arrivals count in the comparison?','OUR REPLAY  /  POPULATION CHECK',
 bars('Start from all complete test periods. The three groups overlap.',
 ['All blocks',132,'4,224 turns','base'],['Changes only',65,'2,080 turns'],['Non-overlapping changes',27,'864 turns','warn']),"""
Include every block|The starting rule stays in place in 67 of 132 blocks.|앞서 본 육십오 개 구간은 정책을 바꾼 경우입니다. 그대로 둔 예순일곱 개까지 포함하면 결과가 같을까요?|There are 132 complete blocks. In 67 of them, the policy stays in place.
Updates only|At recorded arrivals, all 59 net losses come from the 65 updates.|원래 도착 시각에서는 새 정책을 적용한 구간에서만 제시간에 끝난 작업이 모두 쉰아홉 건 줄어듭니다.|Only the changed blocks contribute to the loss of 59 on-time turns at fixed arrivals.
Overlap check|A subset of 27 avoids overlapping periods. The other rows can reuse turns.|시각이 겹치지 않는 스물일곱 구간도 따로 봅니다. 세 집단은 서로 포함되므로 더하면 안 됩니다.|Twenty-seven update periods do not overlap. These are nested checks on the same records.
""",fi)
page('scope','A finer load sweep changes the estimate','OUR REPLAY  /  90% BY 15 MIN',
 ['signed','All 132 blocks   ·   Rate change at exactly 90% expected completion within 900 seconds',
 [[f'{n:,} loads',value('all',n)['matched_pct'],f"{value('all',n)['matched_pct']:+.2f}%"] for n in (218,866,1730)]],"""
Original grid|Allow two different gaps per policy to match 90% in expectation.|이번에는 전체 구간에서 작업의 구십 퍼센트를 십오 분 안에 마치도록 맞춥니다. 처음에는 약 삼 퍼센트 빨라 보입니다.|Across all blocks the initial grid suggests a gain of about three percent.
Finer spacing|New arrival gaps can change which calls are waiting at dispatch.|도착 간격을 더 촘촘히 훑으면 다음 묶음에 들어갈 수 있는 요청이 달라집니다. 두 정책에 유리한 간격도 달라집니다.|Changing the gap changes the queue. The best achievable rates can move on both sides.
1,730 loads|The estimate crosses zero. There is no stable gain at this target.|천칠백삼십 가지 간격에서는 오히려 일 퍼센트 가까이 느려집니다. 개선됐다고 단정할 수 없습니다.|The sign changes on the finest grid. The small full-workload gain is unstable.
""",fi+'   ·   Intermediate 434-load result +1.99%')
page('scope','Exactly 1,872 turns finish on time in both runs','OUR REPLAY  /  ONE LOAD EACH',
 bars('65 changed blocks   ·   1,872 of 2,080 turns by 900 s   ·   Useful output tokens per second',
 ['Starting policy',5.08173,'5.082','base'],['Updated policy',4.58323,'4.583','bad'],['Difference in rate',.49851,'−0.499','warn']),"""
Fix the count|Choose the fastest tested spacing with 1,872 timely turns for each policy.|이번에는 여러 부하를 섞지 않고, 두 정책이 정확히 천팔백칠십이 건을 기한 안에 끝낸 경우만 비교합니다.|Each policy gets one tested arrival gap. Both finish exactly 90% of turns on time.
Check the rate|The new policy needs wider gaps, 3.655 times recorded spacing versus 3.198.|기존 정책은 도착 간격을 원래의 삼 점 이 배로 늘렸을 때 기준을 맞춥니다. 새 정책은 삼 점 육육 배까지 벌려야 합니다.|The updated policy needs wider gaps and completes 9.81% fewer output tokens per second.
Change the unit|Match 30,685 on-time calls instead. The same update gains 9.36%.|반면 작업 중간의 모델 호출이 삼십 초 안에 끝난 수를 같게 맞추면 구 점 삼육 퍼센트 더 처리합니다.|Matching calls instead yields a 9.36% gain. A timely call cannot certify a timely task.
""",fi+'   ·   1,730 load levels   ·   Changed blocks only')
page('scope','One count and an average target answer different questions','OUR REPLAY  /  ALL 132 BLOCKS',
 ['signed','All blocks   ·   15 minutes per turn   ·   Throughput change for three ways to match about 90%',
 [['Same integer count',9.3274,'+9.33%'],['Exact expectation',-.8679,'−0.87%'],['Vary the gaps',.9686,'+0.97%']]],"""
Same count|Both policies finish 3,802 of 4,224 on time. Single-load rates are 4.78 and 5.22.|전체 구간에서 사천이백이십사 건 중 삼천팔백이 건을 똑같이 맞추면, 이번에는 새 정책이 구 점 삼삼 퍼센트 빠릅니다.|Both complete 3,802 turns in time, just over 90%. The updated rule wins this discrete comparison.
Mix two gaps|At exactly 90% on average, the best rates become 5.46 and 5.41.|두 도착 간격을 섞도록 허용하면 기존 정책도 더 빨리 처리할 수 있습니다. 평균을 정확히 구십 퍼센트로 맞추면 차이가 작아집니다.|Mixing two loads lets both policies reach the exact expected share. The seed improves more.
Allow variation|Vary nonzero gaps by about 5%. The difference is again around 1%.|도착 간격을 오 퍼센트 정도 흔들어 보아도 차이는 일 퍼센트 안팎입니다. 한 번의 유리한 결과를 배포 근거로 삼기 어렵습니다.|About five percent gap variation leaves a small gain. The nine percent figure is sensitive to how load is chosen.
""",fi+'   ·   29 log-spaced gap factors per nonzero center')
page('live','What can one GPU measure directly?','OUR GPU EXPERIMENT  /  METHOD',
 ['waves','16 calls per workload   ·   Four arrive together in each wave   ·   A batch needs four ready calls'],
 """
Inputs|FreeInference, NL2Bash and τ² airline provide 48 held-out length pairs.|이번에는 그래픽 카드 한 대에서 실제로 모델을 실행합니다. 세 기록에서 마지막 모델 호출 열여섯 개씩을 가져와 입력과 출력 길이만 맞춥니다.|We use 16 held-out lengths per workload. Synthetic tokens keep the original text private.
Arrivals|Release all calls at once, then separate four waves by three different gaps.|먼저 열여섯 건을 동시에 보냅니다. 이어 네 건씩 네 번에 나누어 보내되, 묶음 사이의 간격을 세 가지로 바꿉니다.|Four load settings vary the spacing of four waves. Only released calls can enter a batch.
Clocks|Two orders × two runs. Record the first token, later tokens and finish.|도착 순서와 이전에 선택한 길이 순서를 두 번씩 비교합니다. 첫 토큰이 나오는 순간부터 마지막 토큰까지 모두 시간을 잽니다.|We measure every decoding step. The replay clock includes queueing and skips over idle gaps.
""",gpu+'   ·   Admission only, no live cluster or quality evaluation')
page('live','The first token can miss even when generation is fast','OUR GPU EXPERIMENT  /  NL2BASH',
 ['time','Call 1   ·   1,562 input tokens, 224 output tokens   ·   All arrive together   ·   Run 1   ·   First token',26,2,[['Arrival order',0,.14],['Long first',23.47,23.58]]],"""
Arrival order|Call 1 enters batch 1. The first token arrives after 0.14 s.|명령어를 만들어 달라는 첫 번째 요청입니다. 도착 순서대로 처리하면 첫 묶음에 들어가서 영 점 일사 초 만에 첫 토큰을 받습니다.|NL2Bash call 1 starts immediately and gets its first token in 0.14 seconds.
Long inputs first|It waits behind three batches. Its first token arrives at 23.58 s.|긴 입력부터 고르면 같은 요청은 세 묶음이 끝나기를 기다립니다. 첫 토큰을 받기까지 이십삼 초가 넘게 걸립니다.|The tan bar is queueing time. The same call waits for three full batches.
Token pace|33.69 → 34.62 ms per later token. Both pass 35 ms. Only FIFO passes both.|이후 토큰은 양쪽 다 기준보다 빠릅니다. 하지만 새 순서에서는 첫 응답이 이 초를 넘겨, 결합 조건을 통과하지 못합니다.|Both token rates pass. Only arrival order also meets the two-second first-token target.
""",gpu+'   ·   Huawei xDeepServe §7.2 threshold applied by us')
page('live','Faster output can hide fewer timely replies','OUR GPU EXPERIMENT  /  AIRLINE',
 bars('τ² airline   ·   All arrive together   ·   First token under 2 s and later tokens at most 35 ms each on average',
 ['Arrival order',16,'16 / 32','base'],['Long prompts first',8,'8 / 32','bad'],['All replies by 30 s',32,'32 / 32 each']),"""
Overall output|71.09 → 76.50 useful tokens/s across the two runs. A gain of 7.61%.|항공 예약을 돕는 작업입니다. 긴 입력부터 처리하니 초당 출력이 칠 점 육일 퍼센트 늘었습니다.|Long prompts first raise throughput by 7.61% for these simultaneous arrivals.
Streaming target|Only 8 of 32 pass both streaming conditions, down from 16.|두 번 실행한 서른두 건 중 첫 응답과 토큰 속도를 모두 만족한 수는 열여섯에서 여덟으로 줄었습니다.|Executions meeting both streaming conditions fall from 16 to eight.
Completion target|The same 32 executions all finish in under 30 s for both orders.|반면 삼십 초 안에 끝났는지만 보면 양쪽 모두 전부 통과합니다. 첫 응답을 기다린 차이가 사라집니다.|A 30-second completion check passes everyone and misses the first-token delay.
""",gpu+'   ·   τ² is a benchmark family shared with the paper')
page('live','Do all replies finish under 30 seconds?','OUR GPU EXPERIMENT  /  EQUAL COUNTS',
 bars('FreeInference   ·   Both policies must finish all 32 executions in under 30 seconds   ·   Useful tokens per second',
 ['FIFO at zero gap',19.525,'22 / 32','bad'],['FIFO at half gap',19.444,'32 / 32','base'],['Short first at zero gap',23.135,'32 / 32']),"""
Original burst|FIFO delivers 19.53 tokens/s but misses 10 deadlines.|프리인퍼런스에서 열여섯 건씩 두 번을 한꺼번에 보내면, 도착 순서에서는 열 건이 삼십 초를 넘깁니다.|We now require all 32 measured executions to finish in under 30 seconds.
Match the count|Spacing the four waves 6.66 s apart gives FIFO 19.44 tokens/s with no misses.|네 건씩 약 육 점 육육 초 간격으로 보내면 도착 순서에서도 모두 통과합니다. 초당 십구 점 사사 토큰입니다.|FIFO now meets the target at 19.44 tokens per second with a 6.66-second gap.
Short prompts first|23.13 tokens/s at zero gap. At equal 32/32 this is an 18.98% gain.|짧은 입력부터 처리하면 동시에 보내도 다 통과합니다. 같은 통과 수에서 처리량은 십팔 점 구팔 퍼센트 높습니다.|The selected order passes the same 32 calls with no spacing. Its best qualifying rate is 18.98% higher.
""",gpu+'   ·   GitLab generation threshold   ·   Two runs')
page('live','What remains when every call must pass?','OUR GPU EXPERIMENT  /  LOAD SWEEP',
 ['signed','Best tested throughput at the same 32 of 32 finishes under 30 s   ·   Different gaps are allowed',
 [['FreeInference',18.982,'+18.98%'],['NL2Bash',.345,'+0.34%'],['τ² airline',4.859,'+4.86%']]],
 """
FreeInference|Short-first can change the batches, even at the highest load.|똑같이 서른두 번을 모두 통과시켜도 어떤 작업인지에 따라 이득이 다릅니다. 긴 입력이 섞인 첫 기록에서 가장 컸습니다.|All three tests use the 30-second completion screen. FreeInference shows the largest gain.
NL2Bash|At the best qualifying gap both policies form the same four groups.|명령어 생성에서는 네 건씩 도착할 때마다 바로 묶여서, 두 정책이 묶은 요청들이 같습니다. 차이는 일 퍼센트도 안 됩니다.|The best qualifying load leaves the same four calls in each batch. The small timing difference is uncertain.
Airline|A 4.86% gain on completion time changes under the two streaming limits.|항공 예약에서는 사 점 팔육 퍼센트 이득이 남습니다. 그런데 첫 토큰과 이후 토큰 간격까지 지켜야 한다면 결과가 달라집니다.|Airline gains 4.86% under the completion target. Now require a timely first token and a fast stream as well.
""",gpu+'   ·   16 lengths per workload, two runs')
page('live','Meeting both streaming targets leaves no choice in this example','OUR GPU EXPERIMENT  /  LIMITS',
 flow('Airline   ·   Both conditions on every call   ·   First token under 2 s and later tokens at most 35 ms on average',
 ['Burst','16 vs 8 pass'],['Space the arrivals','32 vs 32 pass'],['Same batches','72.95 vs 72.83 tok/s']),"""
Find a usable gap|The best passing gap for both is one quarter of the calibration time.|항공 예약 요청을 네 건씩 나누고, 보정 실험에 걸린 시간의 사분의 일 간격으로 보냅니다. 두 순서 모두 이번에는 모든 기준을 지킵니다.|At the best passing gap, both orders meet the two timing conditions for all 32 executions.
Inspect each batch|Only four calls are ready. Both rules admit the same four.|한 묶음을 시작하는 시점에 대기 중인 요청이 딱 네 개입니다. 네 개를 뽑아야 하니, 어느 순서를 쓰든 같은 요청들이 들어갑니다.|The scheduler needs four calls and finds just four. Both orders form identical groups.
Interpret the change|A measured −0.17% is too small to distinguish from timing noise.|처리량 차이는 마이너스 영 점 일칠 퍼센트로 작습니다. 이 표본으로는 개선이라고 볼 근거가 없습니다.|The measured difference is tiny. Sharing one clock per identical batch makes it zero.
""",gpu+'   ·   Two runs, four tested spacings')
page('live','Why a 37% gain needs a closer look','OUR GPU EXPERIMENT  /  SENSITIVITY',
 bars('NL2Bash   ·   Require the first token under 2 s and at most 35 ms per later token   ·   Two runs',
 ['FIFO at 1× spacing',28,'28 / 32','base'],['Long first at 1×',32,'32 / 32'],['FIFO at 1.5×',32,'32 / 32','base']),"""
Same groups|With 1× spacing, both orders admit the same four calls each time.|명령어 생성 기록에서는 두 순서가 매번 같은 네 건을 처리합니다. 그런데 도착 순서에서 네 건이 기준을 넘습니다.|Both policies form the same groups. Four FIFO calls miss the token-speed target in one run.
Small overshoot|Four calls average 35.59–35.74 ms. In the second run all four pass.|첫 실행에서 토큰 하나에 약 삼십오 점 육 밀리초가 걸렸습니다. 기준을 일 밀리초도 안 되게 넘긴 겁니다. 다시 실행하면 네 건 모두 통과합니다.|A delay of less than a millisecond per token disappears on the repeat.
Large rate change|FIFO moves to 1.5× spacing. The apparent 37.29% advantage is fragile.|전부 통과해야 한다고 하면 도착 순서는 다음 간격까지 밀려납니다. 삼십칠 퍼센트의 차이를 정렬 정책의 성과로 해석할 수 없습니다.|The next qualifying FIFO gap is 50% wider. This amplifies timing variation into a 37.29% rate difference.
""",gpu+'   ·   Four gaps   ·   Pooled counts include both runs')
page('live','What should a deployment test preserve?','OUR CONCLUSION  /  LIMITS',
 flow('Start with the service the user expects, then measure how much work can still be completed.',
 ['Define the event','First word, call or task?'],['Match the share','Try several arrival rates'],['Audit each loss','Which requests waited?']),"""
Service objective|An early first token, fast generation and a timely turn are different events.|사용자가 첫 응답을 기다리는지, 아니면 여러 단계를 거치는 작업의 완료를 기다리는지 먼저 정해야 합니다.|Choose the event before comparing throughput. One timing objective cannot stand in for all three.
Observed limit|On FreeInference neither order reaches the 90% joint target in this GPU trial.|프리인퍼런스의 작은 그래픽 카드 실험에서는 네 가지 부하 모두 두 순서가 결합 기준 구십 퍼센트를 채우지 못했습니다.|Neither order qualifies on FreeInference. That makes the joint comparison unavailable.
Scope|This tests admission order on one GPU. Distributed serving remains open.|한 대에서 확인한 것은 실행 순서의 효과입니다. 실제 분산 환경에서는 대기 시간과 작업 전체의 마감을 지키며 처리량을 높일 수 있는지 확인해야 합니다.|A cluster test must include batching, routing, tool gaps and complete agent turns.
""",gpu+'   ·   Lan et al., RSI-Scale §5.2')
(here/'live_script.json').write_text(json.dumps(items,ensure_ascii=False,indent=1))
