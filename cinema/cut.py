"""Compile one continuous film with a 63-page index and a step index per page."""
from pathlib import Path
import json,re
here=Path(__file__).resolve().parent
def j(path):return json.loads((here/path).read_text())
# Keys are the IDs in lesson.chapters. Page numbers stay consistent with the handout.
pages=[2,14,17,9,21,37,41,26,29,33,35,36,39,40,43,44,49,*range(53,64)]
sizes=[11,14,14,14,14,12,12,13,14,7,7,7,7,7,7,7,7,5,5,5,4,4,4,4,4,4,4,4]
cases=[4,4,4,4,4,3,3,3,3]
def compile_cut():
 deck=j('../data.json')['deck']
 notes=j('narration.json')
 walk={}
 for part in sorted(here.glob('walk_*.json')):
  data=j(part)
  assert not walk.keys() & data.keys()
  walk.update(data)
 assert set(walk)==set(map(str,range(len(pages))))
 # A fully revealed slide serves as a recap where the trace has already built the example.
 summary={
 2:[['각 단계가 빨라도 한 번의 재계산으로 남은 여유가 사라질 수 있습니다. 이제 모델의 행동을 바꿔 보죠.','One rebuild can consume the entire margin. What if the model also changes its next action?']],
 9:[['여기서는 네 번의 호출에서 아낄 양과 다시 읽는 비용을 비교했습니다. 한 번 더 확인할 조건이 있습니다.','We compared the saving over four calls with the cost of a second lookup. One more check matters.']],
 21:[['이 그림은 메모리를 회수한 경우입니다. 보호가 끝난 시각과 실제로 회수한 시각을 구분해 보세요.','This is the eviction case. Protection ends at 5.2 seconds. Reclamation happens later, at 5.5.']],
 33:[['브라우저가 하는 일과 모델을 부르는 횟수는 다릅니다. 이제 전체 요청 비용을 확인해 보죠.','A single model call can still trigger many browser actions. What happens to the cost per task?']],
 41:[['두 요청의 순서를 결정한 것은 등급과 다시 읽을 양이었습니다. 실제로 누가 더 오래 기다렸을까요?','Both class and uncached work affected the order. Which users actually waited longer?']],
 49:[['여기서 계산한 것은 확보할 공간의 최솟값입니다. 다음 표는 실제 실행에서 마감 안에 맞힌 답을 셉니다.','The shortfall is a minimum space requirement. The next table counts timely answers in actual runs.']]
 }
 cues=[]
 def add(page,step,cid,scene,pairs):
  assert pairs,(page,cid,scene)
  for h,(ko,en) in enumerate(pairs):
   assert re.search('[가-힣]',ko) and not re.search('[가-힣]',en) and len(en)<=110,(ko,en)
   cues.append([page,step,cid,scene,h,len(pairs),ko,en])
 def trace(page,cid,idx):
  add(page,0,cid,str(idx),walk[str(cid)][str(idx)])
 for i,d in enumerate(deck,1):
  if i in pages:
   cid=pages.index(i)
   count=cases[cid] if cid<len(cases) else 0
   assert set(walk[str(cid)])=={str(n) for n in range(sizes[cid])}|{'p'+str(n) for n in range(count)},cid
   if cid==0:
    for k in [0,1,2,3,4,5,6,8]:trace(i,0,k)
   elif cid==15:
    for k in [0,1,2]:trace(i,15,k)
   elif cid==16:
    for k in [0,1,2]:trace(i,16,k)
   else:
    for k in range(sizes[cid]):trace(i,cid,k)
   for k in range(count):trace(i,cid,'p'+str(k))
  if i in {5,6,7}:trace(i,0,7 if i==5 else i+3)
  if i==45:trace(i,15,4)
  if i==47:
   for k in [3,5]:trace(i,15,k)
  if i==48:trace(i,15,6)
  if i==50:trace(i,16,3)
  if i==51:trace(i,16,4)
  groups=notes[str(i)]
  last=len(groups)-1
  if i in summary:
   add(i,last,None,None,summary[i])
  elif i>=53 or i in (10,17,26,35,36,37,40,43):
   # Keep measurements, evidence caveats and distinctions that complement each trace.
   pick={10:[2,3,4,5],17:[1,3,4,5],26:[2,3,4,5,6],35:[3,5],36:[0,5],37:[4,5],40:[-2,-1],43:[-2,-1],
    53:[4,5,6,7,8],54:[4,6,7],55:[4,6,7],56:[4,5,6,7],57:[1,2,3,4,5,6,7,8],58:[4,5],59:[5,6,7],
    60:[1,5,6,7],61:[6,7],62:[4,5,6,7],63:[4,5,6,7,8]}
   flat=[x for g in groups for x in g]
   pairs=[flat[n] for n in pick[i]]
   if i==17:pairs.insert(0,['앞에서는 개별 질문을 봤습니다. 이제 논문에서 학습용 문제들을 실행한 평균을 보죠.','Now switch from one example to the paper’s averages over training questions.'])
   if i==35:pairs.insert(0,['논문은 도구의 동시 실행 수를 코어 수로 제한했습니다. 두 데이터셋에서 효과가 반대로 나타났습니다.','The paper capped simultaneous tools at the core count. Two workloads gave opposite results.'])
   if i==26:pairs.insert(0,['지금까지는 가상 수치였습니다. 실제로 논문에서는 이백열두 설정 중 하나를 골라 이렇게 검증했습니다.','Now turn to the paper. The authors selected one of 212 settings for this evaluation.'])
   if i==63:pairs.extend([['처음 청구서로 돌아가면, 사용자가 원한 건 정확한 금액을 제때 확인하는 일이었습니다.','Return to Alice. What mattered was checking the right amount in time.'],['새 정책이 실제로 바꾼 행동을 다시 실행하고, 같은 자원을 쓴 모든 사용자의 결과를 함께 세어야 합니다.','Rerun the actions a policy changes and count outcomes for everyone sharing the resources.']])
   add(i,last,None,None,pairs)
  else:
   for step,lines in enumerate(groups):
    if i==52:lines=[x for x in lines if 'R14' not in x[1]]
    if i==1:lines=lines[:-1]+[['여섯 가지 핵심 방법과 관련 연구를 보겠습니다. 각 예제에서 입력부터 결과까지 따라가며 조건도 바꿔 보죠.','We will trace six main methods and related work from input to outcome, then vary the conditions.']]
    if i==29 and step==0:lines=[['이번에는 두 후보를 직접 비교합니다. 앞선 예시와 처리율이 다르니 첫 줄의 수치부터 보세요.','Use a fresh pair of candidates. Start with the two throughput ratios in the first row.']]+lines[1:]
    if i==14 and step==0:lines=[['여기까지가 가정한 시간으로 계산한 예입니다. 이번에는 논문 그림 십이의 실제 배치를 봅니다.','We used assumed durations. Now compare the placements in Figure 12 of the paper.']]+lines[1:]
    if i==12 and step==0:lines=[['공유된 메모리 때문에 회수 순서가 바뀌는지, 더 작은 숫자로 새 예를 들어 보죠.','Use a new, smaller example to see how shared memory can reverse the eviction order.']]+lines[1:]
    if lines:add(i,step,None,None,lines)
  if i==52:
   for k in [5,6]:trace(i,16,k)
 seen={(q[2],q[3]) for q in cues if q[2]!=None}
 assert len(seen)==sum(sizes)+sum(cases)==253
 assert {q[0] for q in cues if q[2]==None}==set(range(1,64))
 return cues
if __name__=='__main__':
 cut=compile_cut()
 print('Compiled',len(cut),'speech cues,',sum(q[4]==0 for q in cut),'visuals')
