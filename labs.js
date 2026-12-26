// Model-level teaching experiments. All timing assumptions are local to a lab.
const fmt=(x,n=2)=>Number(x.toFixed(n)).toLocaleString('en-US',{maximumFractionDigits:n});
const L={
'CARTA':{
name:'도구 결과를 지우면 언제 손해가 날까?',ref:'식 1의 기대 비용과 접두부 확인을 단순화했습니다. 총 절감량은 토큰 상당량입니다. 실제 품질은 계산하지 않습니다.',
proof:'논문 표 12에서 27B는 무압축보다 도구 100회당 반복 호출이 4.7회 늘었습니다.',
p:['재조회가 드물 때','재조회가 잦을 때','접두부가 남았을 때','근거를 잃을 때'],v:[[10,4,2,0],[30,4,2,0],[10,4,3,0],[5,4,2,1]],
fields:[['재조회 확률','%',0,100,1],['남은 호출','회',2,10,1],['남은 접두부','단위',0,4,1],['유일한 정답 근거','',0,1,1,['아니요','예']]],
run([p,n,k,essential]){let sav=200*n,cost=(3000+212*(n-2))*p/100,plan=cost<sav,apply=plan&&k<3;return {steps:[
['마스킹 후보','212토큰을 12토큰으로 줄이면 '+n+'회에 걸쳐 '+sav+'토큰을 아낍니다.'],
['기대 비용','재조회 시 3,000 + 212 × '+(n-2)+'토큰입니다. 확률을 곱하면 '+fmt(cost)+'입니다.'],
['계획 선택',plan?'기대 절감량이 '+fmt(sav-cost)+'이므로 편집을 예약합니다.':'재조회 비용이 절감량 이상이므로 원문을 유지합니다.'],
['할당 직전',!plan?'편집 계획이 없습니다.':k<3?'세 번째 단위가 캐시에 없습니다. 편집한 나머지를 계산합니다.':'세 번째 단위에 적중합니다. 원문으로 그대로 실행합니다.']],
bars:[['잠재 절감',sav],['기대 재조회 비용',cost]],bad:!!(apply&&essential),out:apply?(essential?'마스킹으로 유일한 근거가 사라집니다.':'마스킹 적용. 예상 순절감 '+fmt(sav-cost)+'토큰.'):plan?'접두부가 남아 실제 절감은 0입니다.':'재조회 비용을 고려해 원문을 보존합니다.',why:essential&&apply?'모델이 누락을 눈치채지 못하면 재조회 확률이 낮아도 답이 틀릴 수 있습니다.':'재조회 확률이 '+fmt(100*sav/(3000+212*(n-2)),1)+'% 미만이고 세 번째 단위에 적중하지 않아야 편집합니다.'}}},
'Murakkab':{
name:'CPU로 옮기면 GPU 한 장을 아낄 수 있을까?',ref:'그림 12의 배치 후보를 축소한 모의실험입니다. 코드 생성과 영상 처리는 병렬이고 영상 경로에서는 두 도구를 순서대로 실행한다고 가정합니다. 시간은 가상값입니다.',
proof:'논문 그림 12에서 30초 목표를 충족한 배치는 GPU 6장과 5장이었습니다. 두 도구를 모두 CPU로 옮긴 4장 배치는 실패했습니다.',
p:['30초 목표','음성 지연 증가','여유 있는 마감','GPU 부족'],v:[[30,14,32,6],[30,26,32,6],[50,14,32,6],[30,14,32,4]],
fields:[['마감','초',15,65,1],['CPU 음성 인식','초',5,35,1],['CPU 객체 검출','초',10,40,1],['GPU 한도','장',4,6,1]],
run([d,w,o,g]){let t=(a,b)=>Math.max(20,a+b)+3,choices=[[6,t(5,4)],[5,t(5,w)],[5,t(o,4)],[4,t(o,w)]],names=['두 도구 모두 GPU','음성만 CPU','검출만 CPU','모두 CPU'],good=choices.map(([gpu,time],j)=>({gpu,time,j})).filter(x=>x.gpu<=g&&x.time<=d).sort((u,v)=>u.gpu-v.gpu||u.time-v.time),best=good[0];return {steps:[
['계산 전제','코드 생성은 4 GPU로 20초입니다. GPU에서 검출 5초, 음성 4초가 들고 마지막 검증은 3초입니다.'],
['병렬 실행','각 후보의 완료 시간은 20초와 두 도구 시간의 합 중 큰 값에 3초를 더합니다.'],
['장치 한도',g+'장과 '+d+'초를 모두 만족한 후보는 '+good.length+'개입니다.'],
['비용 비교',best?'GPU가 가장 적게 드는 안을 고릅니다. 동률이면 먼저 끝나는 안을 택합니다.':'장치 수를 늘리거나 작업 계획과 마감을 다시 정해야 합니다.']],
bars:choices.map(([gpu,t],j)=>[names[j]+' ('+gpu+'장)',t]),unit:'초',bad:!best||best.gpu>5,out:best?names[best.j]+' 배치로 '+best.gpu+'장, '+best.time+'초입니다.':'마감을 지킬 수 있는 배치가 없습니다.',why:'가장 싼 네 장 배치는 검출과 음성의 합이 '+(d-3)+'초 이하이고 코드 생성도 마감 안에 끝나야 합니다. 네 후보만 비교합니다.'}}},
'SymbioSys':{
name:'부하가 변해도 처음 고른 계획이 유리할까?',ref:'그림 8의 세 오프라인 후보 중 품질 기준을 만족하는 가장 빠른 계획을 고릅니다. 실제 LLM 계획 생성기를 대신한 설명용 비교입니다. 추가 대기와 점수 하락은 가정입니다.',
proof:'중부하 제거 실험에서 모델과 추론 강도만 조정하면 63%와 33초, 전체 조정은 66%와 34초였습니다.',
p:['기존 조건','새 작업의 근거 누락','중형 모델 급증','두 후보 모두 악화'],v:[[39,0,0],[39,5,0],[39,0,100],[39,6,100]],
fields:[['요구 점수','/100',35,42,1],['조기 종료 손실','점',0,15,1],['중형 모델 추가 대기','초',0,150,5]],
run([q,loss,delay]){let names=['대형 모델만','답변만 중형','중형과 조기 종료'],t=[109,22.8+delay,16+delay],a=[39,40,42-loss],j=[0,1,2].filter(j=>a[j]>=q).sort((x,y)=>t[x]-t[y])[0],bad=j!==2;return {steps:[
['기록에서 선택','이전 점수 39, 40, 42 중 기준을 만족하면서 가장 빠른 세 번째 계획은 16초입니다.'],
['작업 변경','조기 종료로 점수가 '+loss+'점 낮아지면 세 번째 계획의 점수는 '+a[2]+'입니다.'],
['부하 변경','두 중형 모델 후보에 대기 '+delay+'초가 추가됩니다. 대형 모델만 쓰면 109초입니다.'],
['사후 비교',j===undefined?'세 후보 모두 품질 기준 미달입니다.':names[j]+' 계획이 '+a[j]+'점, '+fmt(t[j])+'초입니다.']],
bars:t.map((x,h)=>[names[h]+' ('+a[h]+'점)',x]),unit:'초',bad,out:bad?'기존 계획을 그대로 쓰면 품질 기준을 놓치거나 더 늦습니다.':'이 조건에서는 기존 계획이 가장 빠릅니다.',why:'사후 점수는 배정 순간에 보이지 않습니다. 품질과 부하를 새로 관측하지 않으면 역전을 놓칠 수 있습니다.'}}},
'AgentServeSim':{
name:'보호 시간이 끝나는 순간에 KV를 버릴까?',ref:'식 2와 식 7을 사용했습니다. 한 번만 메모리 압박이 있고 다른 후보가 보호 중이라고 가정합니다. 4초에 첫 호출이 끝나고 캐시를 잃으면 0.3초를 추가합니다.',
proof:'논문 표 1에서 수작업 TTL은 선착순에서 시간을 늘렸지만 압력 기반 TTL과 PLAS의 조합은 공통 기준보다 5.0% 짧았습니다.',
p:['압력 없는 복귀','5.5초에 축출','일찍 복귀','보호 연장'],v:[[80,2,2,0],[80,2,2,1],[80,2,1,1],[45,2,2,1]],
fields:[['KV 사용률','%',10,100,5],['예상 도구 시간','초',.5,5,.1],['실제 도구 시간','초',.5,5,.1],['5.5초에 압박','',0,1,1,['없음','있음']]],
run([u,g,a,p]){let life=g*2*Math.max(.3,1-u/100),end=4+life,ret=4+a,ev=!!p&&end<=5.5&&ret>5.5;return {steps:[
['보호 기간','40,000토큰의 길이 계수는 2입니다. '+g+' × 2 × '+fmt(Math.max(.3,1-u/100))+' = '+fmt(life)+'초입니다.'],
['만료','시각 '+fmt(end)+'초까지 우선 보호합니다. 기한이 지나도 자동으로 지우지 않습니다.'],
['회수',!p?'공간 압박이 없어 캐시는 남습니다.':ret<=5.5?'이미 복귀해 사용 중입니다.':ev?'5.5초에 우선 보호가 끝난 이 캐시를 회수합니다.':'아직 보호 중입니다. 같은 우선순위에서 다른 후보를 회수한다고 둡니다.'],
['다음 호출',fmt(ret)+'초에 복귀합니다. '+(ev?'재계산 후 '+fmt(ret+.3)+'초에 준비됩니다.':'바로 접두부를 재사용합니다.')]],
bars:[['보호 기간',life],['실제 도구 시간',a],['압박까지 간격',1.5]],unit:'초',bad:ev,out:ev?'캐시를 잃어 300 ms가 더 듭니다.':'접두부를 다시 쓸 수 있습니다.',why:'보호가 끝난 뒤부터 복귀 전까지 공간이 필요해야 이 예의 축출이 일어납니다. 동시각에는 복귀를 먼저 처리합니다.'}}},
'ShadowSched':{
name:'기존 정책의 예측 오차가 작으면 충분할까?',ref:'현행 평균 TTFT 100 ms, 후보 모의값 95 ms를 둡니다. 여섯 시간 동안 모든 5분 구간의 오차가 같다고 가정해 §4의 8% 기준을 적용합니다. 실제 배포 실험과 구분한 모의 예제입니다.',
proof:'실제 그림 17의 카나리에서 평균 TTFT는 13%, p90은 27% 감소했습니다. 다른 모델의 급증 구간에서는 보정 후에도 오차가 48%였습니다.',
p:['예측과 일치','후보 순위 역전','보정 필요'],v:[[0,0],[0,10],[12,10]],
fields:[['현행 모형의 편차','ms',-15,15,1],['후보의 실제 추가 지연','ms',-10,30,1]],
run([bias,extra]){let cur=100+bias,real=95+extra,pass=Math.abs(bias)<=8,sel=pass&&cur>95,regret=sel?Math.max(0,real-100):Math.max(0,100-real);
return {steps:[['현행 검증','실측 100 ms, 모의 '+cur+' ms입니다. 절대 백분율 오차는 '+Math.abs(bias)+'%입니다.'],['모의 비교',!pass?'8%를 초과해 추천을 보류하고 보정합니다.':sel?'후보의 95 ms가 더 짧아 시험 대상으로 추천합니다.':'현행이 더 빠르거나 같아 후보를 추천하지 않습니다.'],['검증용 참값','예제에서 후보가 실제로 '+real+' ms라고 둡니다. 이 값은 모의 비교에 쓰지 않습니다.'],['판정',!pass?'보정 후에 후보를 다시 평가합니다.':'모의 추천을 그대로 따를 때 최선 대비 차이는 '+regret+' ms입니다.']],
bars:[['현행 실측 기준',100],['현행 모의',cur],['후보 모의',95],['후보 가정값',real]],unit:' ms',bad:!pass||regret>0,out:!pass?'현행 오차 기준을 넘었습니다.':regret?'현행 검증을 통과해도 잘못 고를 수 있습니다.':'이 예제에서는 더 빠른 쪽을 골랐습니다.',why:'현행을 완벽히 맞혀도 후보에서 빠진 비용이 5 ms보다 크면 추천이 뒤집힙니다. 실제 후보는 소규모 배포로 확인합니다.'}}},
'RSI-Scale':{
name:'처리량이 높아지면 더 많은 문제를 풀까?',ref:'논문 식 1을 두 입력 순서에 적용합니다. 검증 순서에도 같은 비율을 가정하고 초기 점수는 1입니다. 정답 수는 목적함수 차이를 설명하는 가상값입니다.',
proof:'같은 게이트웨이에서 64노드 실행의 출력 처리율은 12,437에서 18,170 tok/s로 늘었습니다. 두 수치는 정답 수가 아닙니다.',
p:['안정적인 향상','한 순서에서 손실','정답 수 감소'],v:[[104,109,81],[132,98,86],[115,110,68]],
fields:[['첫 순서의 처리량','%',80,150,1],['둘째 순서의 처리량','%',80,150,1],['후보의 마감 내 정답','/100',40,100,1]],
run([a,b,q]){let m=Math.min(a,b),score=(m<100?m:Math.sqrt(a*b))/100,pass=m>=100&&score>1;return {steps:[['순서별 재생','고정 기준 처리량의 '+a+'%와 '+b+'%입니다. 실행 가능한 요청이 충분하다고 둡니다.'],['점수 계산',(m<100?'한쪽이 느려져 최솟값':'두 순서 모두 유지해 기하평균')+'을 씁니다. 점수는 '+fmt(score,3)+'입니다.'],['교체 조건',pass?'처리량 조건을 통과합니다. 실제 시스템에서는 배치 이력 복원과 동작 검사를 더 거칩니다.':'한 순서에서 느려지거나 초기 점수를 넘지 못해 교체하지 않습니다.'],['다른 목적','현행 정답 80건, 후보 '+q+'건으로 가정합니다. 이 수치는 처리량 점수에 들어가지 않습니다.']],
bars:[['순서 1',a],['순서 2',b],['기준 처리량',100]],unit:'%',bad:!pass||q<80,out:pass?(q<80?'처리량이 올라도 마감 내 정답은 '+(80-q)+'건 줄었습니다.':'두 순서의 처리량 기준을 통과합니다.'):'후보는 처리량 검사에서 탈락합니다.',why:'출력 토큰 수와 정답 수의 관계를 검증하려면 같은 도착 집단을 끝까지 채점해야 합니다.'}}},
'OasisKV':{
name:'최소 점수를 지키는 가장 빠른 설정은?',ref:'그림 11과 표 2의 Qwen3-8B AIME24 집계값만 사용합니다. 네 설정 사이를 보간하지 않습니다.',
proof:'K를 192에서 64로 줄이면 처리량은 약 1.50배가 되고 avg@32는 5.00점 하락합니다.',
p:['낮은 기준','높은 기준','모두 탈락'],v:[[71],[76],[77]],fields:[['최소 avg@32','점',70,78,.1]],
run([q]){let z=[['Dense',1,76.04],['K=192',1.51,76.67],['K=128',1.86,75.52],['K=64',2.26,71.67]],all=z.filter(r=>r[2]>=q),c=all.at(-1);return {steps:z.map(([n,r,w])=>[n,'점수 '+w+'로 '+(w>=q?'통과':'탈락')+'합니다. 처리율은 밀집 방식의 '+r+'배입니다.']),bars:z.map(r=>[r[0],r[1]]),unit:'×',bad:!c,out:c?c[0]+'에서 '+c[1]+'배가 관측된 최선입니다.':'네 설정 모두 기준에 미달합니다.',why:'표본 평균을 통과 기준으로 둔 계산입니다. 새 문제에서의 정답률은 보장하지 않습니다.'}}},
'Tandem':{
name:'어느 작업이 먼저 실행될까?',ref:'이 비교는 한 인스턴스의 가중 순서입니다. 강의에서는 B가 먼저 도착하고 A가 복귀하는 예로 라우터의 서버 선택도 계산합니다.',
proof:'그림 9에서 가중치를 1 대 1에서 4 대 1로 바꾸자 프리미엄 최장 시간은 13% 줄고 일반 최장 시간은 21% 늘었습니다.',
p:['일반 우선','프리미엄 우선','동점'],v:[[800,2,300],[400,2,300],[600,2,300]],fields:[['A 미캐시 길이','토큰',0,1400,10],['A 가중치','',1,5,1],['B 미캐시 길이','토큰',0,700,10]],
run([a,w,b]){return {steps:[['프리미엄','A의 점수는 '+a+' / '+w+' = '+fmt(a/w)+'입니다.'],['일반','B의 가중치는 1이고 점수는 '+b+'입니다.'],['경계','A의 미캐시 토큰이 '+w*b+'개보다 적을 때 A가 앞섭니다.']],bars:[['A',a/w],['B',b]],bad:false,out:a/w===b?'동점이므로 먼저 도착한 B부터 실행합니다.':(a/w<b?'A':'B')+'의 점수가 더 작아 먼저 실행합니다.',why:'두 작업의 실제 완료 시간에는 현재 실행 중인 배치와 GPU 부하도 영향을 줍니다.'}}}
};
const style=document.createElement('style');style.textContent=`
#exp{position:absolute;right:60px;bottom:30px;color:#8b2c39;font-size:17px;font-weight:bold;padding:5px 0 5px 16px;background:var(--paper);text-decoration:underline;text-underline-offset:4px}
#details .presets{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 20px}#details .presets button{width:auto;padding:5px 12px;background:#e5dfd2;font-size:16px}#details .presets button.active{background:#285f5b;color:white}
.labgrid{display:grid;grid-template-columns:34% 1fr;gap:34px}.labgrid label{display:block;font-size:16px;margin-bottom:12px}.labgrid input{padding:2px!important;accent-color:#8b2c39}.labgrid output{color:#8b2c39;float:right;font-weight:bold}.labgrid h4{margin:0 0 7px}.labsteps{font-size:16px;line-height:1.53}.labsteps p{margin:0 0 11px}.meter{margin:6px 0;display:flex;align-items:center;gap:6px;font-size:14px}.meter span{width:43%}.meter i{flex:1;background:#dad4c8;height:11px}.meter u{display:block;height:100%;background:#306962;transition:width .25s}.meter em{min-width:56px;text-align:right;font-style:normal}
#labout{padding-top:9px;font-size:19px;font-weight:bold;color:var(--teal)}#labwhy{margin:3px 0 8px;font-size:16px}#labproof{margin:14px 0 0;border-top:1px solid #bbb;padding-top:10px;color:#444;font-size:15px}
#details #replay{float:right;width:auto;color:#275e59;font-weight:bold;font-size:16px;text-decoration:underline}
#details .labsteps p{margin-bottom:8px}#details:has(#method){padding:11px 32px 24px}#details:has(#method) h2{margin:9px 0}#details .presets{margin:8px 0 13px}
@media(max-height:800px) and (min-width:671px){dialog:has(#method){max-height:97vh}dialog:has(#method) header{padding:6px 30px}#details:has(#method){line-height:1.46}#details .labgrid label{margin-bottom:6px}.labsteps{line-height:1.42}#labproof{margin-top:6px}}
@media(max-width:670px){.labgrid{grid-template-columns:1fr;gap:10px}}
`;document.head.append(style);
function showLabLink(d){
 if(d.key==='Relay'){
 let b=document.createElement('button');b.id='exp';b.textContent='R14 후속 실험';b.onclick=e=>{e.stopPropagation();panel('limits','Relay R14')};$('slide').append(b);let n=document.querySelector('.ref');n.style.width='970px';n.style.fontSize=fit(d.cite,958,16)+'px';return}
 if(L[d.key]){
 let b=document.createElement('button');b.id='exp';b.textContent='조건 바꾸기  (X)';b.onclick=e=>{e.stopPropagation();openLab(d.key)};$('slide').append(b);let n=document.querySelector('.ref');n.style.width='970px';n.style.fontSize=fit(d.cite,958,16)+'px';
 }}
let sequence=null;
function stopSequence(){
 clearTimeout(sequence);sequence=null;
 if($('replay'))$('replay').textContent='과정 재생';
 for(let el of document.querySelectorAll('#explain p,#labout,#labwhy'))el.style.visibility='visible'
}
$('pop').addEventListener('close',stopSequence);
function openLab(key=D[i].key){
 stop();stopSequence();if(!L[key]){
 $('pt').textContent='조건별 모의실험';$('details').innerHTML='<p>사례를 고른 다음 입력값을 바꿔 보세요. 논문에서 관측한 결과는 예제의 계산값과 구분해 아래에 표시합니다.</p><div class="links">'+Object.entries(L).map(([k,m])=>'<button data-lab="'+k+'"><b>'+E(k)+'</b><br>'+E(m.name)+'</button>').join('')+'</div>';
 for(let el of document.querySelectorAll('[data-lab]'))el.onclick=()=>openLab(el.dataset.lab);if(!$('pop').open)$('pop').showModal();$('pop').scrollTop=0;return}let m=L[key],f=m.fields;
 $('pt').textContent='조건별 모의실험';$('details').innerHTML='<select id="method" style="background:transparent;padding:5px;font:inherit">'+Object.keys(L).map(k=>'<option '+(k===key?'selected':'')+'>'+k+'</option>').join('')+'</select><button id="replay" type="button">과정 재생</button><h2 style="font:700 25px Arial">'+m.name+'</h2><div class="presets">'+m.p.map((z,i)=>'<button data-case="'+i+'">'+z+'</button>').join('')+'</div><div class="labgrid"><div>'+f.map(([n,u,min,max,step],q)=>'<label for="f'+q+'">'+n+'<output id="o'+q+'"></output><input id="f'+q+'" min="'+min+'" max="'+max+'" step="'+step+'" type="range"></label>').join('')+'<div id="meters"></div></div><div class="labsteps" id="explain"></div></div><div id="labout" aria-live="polite"></div><p id="labwhy"></p><small>'+m.ref+'</small><p id="labproof"><b>논문에서 관측한 결과</b> &nbsp;'+m.proof+'</p>';
 function run(preset=-1){stopSequence();for(let z of document.querySelectorAll('[data-case]'))z.classList.toggle('active',+z.dataset.case===preset);
 let params=f.map((entry,q)=>{let el=$('f'+q);if(preset>=0)el.value=m.v[preset][q];let v=Number(el.value);$('o'+q).textContent=entry[5]?entry[5][v]:v+' '+entry[1];return v}),r=m.run(params),mx=Math.max(1,...r.bars.map(row=>row[1]));
 $('explain').innerHTML=r.steps.map(([l,v],q)=>'<p><b>'+(q+1)+' &nbsp;'+E(l)+'</b><br>'+E(v)+'</p>').join('');
 $('meters').innerHTML=r.bars.map(([l,v])=>'<div class="meter"><span>'+E(l)+'</span><i><u class="grow" style="width:'+100*v/mx+'%"></u></i><em>'+fmt(v)+(r.unit||'')+'</em></div>').join('');
 $('labout').style.color=r.bad?red:teal;$('labout').textContent=r.out;$('labwhy').textContent=r.why}
 for(let z of document.querySelectorAll('[data-case]'))z.onclick=()=>run(+z.dataset.case);for(let q=0;q<f.length;q++)$('f'+q).oninput=()=>run();
 $('method').onchange=()=>openLab($('method').value);run(0);
 $('replay').onclick=()=>{
 if(sequence){stopSequence();return}
 let steps=[...document.querySelectorAll('#explain p'),$('labout')],p=0;
 $('replay').textContent='전체 보기';$('labwhy').style.visibility='hidden';
 steps.forEach(el=>{el.style.visibility='hidden';el.classList.remove('appear')});
 function progress(){let el=steps[p++];el.style.visibility='visible';el.classList.add('appear');if(p===steps.length){stopSequence();return}
 sequence=setTimeout(progress,2200)}
 progress()};if(!$('pop').open)$('pop').showModal();$('pop').scrollTop=0
}
$('lab').onclick=()=>openLab();
