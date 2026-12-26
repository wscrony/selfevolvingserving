// All values come from the same input vector as the written trace.
function motion(key,j,v,r,steps){
 const dark='#262527',muted='#68645e',faint='#ddd8cb',blue='#2b625d',wine='#8b2c39';
 let a='',svg=(w=828,h=153)=>'<svg role="img" aria-label="'+E(steps[j][0])+'" viewBox="0 0 '+w+' '+h+'">'+a+'</svg>';
 function tx(x,y,label,col=dark,size=19,b=false,anchor='middle'){
 a+='<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+col+'" font-weight="'+(b?700:400)+'" font-size="'+size+'">'+E(label)+'</text>'}
 function line(x,y,u,t,c=muted,w=1.5,d=''){a+='<path d="M'+x+' '+y+'L'+u+' '+t+'" stroke-width="'+w+'" stroke="'+c+'" stroke-dasharray="'+d+'"/>'}
 function arrow(x,y,u,t,c=muted){line(x,y,u-6,t,c,2);a+='<path d="M'+(u-9)+' '+(t-5)+'l9 5 -9 5Z" fill="'+c+'"/>'}
 function block(x,y,w,h,c,txt='',size=17,animate=false){
 a+='<rect '+(animate?'class="grow" ':'')+'x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" fill="'+c+'"/>';if(txt)tx(x+w/2,y+h/2+size*.34,txt,c===faint||c===paper?dark:'#fff',size,true)}
 function chain(names,active,descs=[],y=35){
 let pitch=827/names.length,w=pitch-25;
 names.forEach((name,n)=>{let x=n*pitch+9;
 if(n)arrow(x-23,y+22,x-2,y+22,n<=active?blue:muted);
 block(x,y,w,46,n===active?wine:n<active?blue:faint,name,Math.min(19,fit(name,w-12,19,'Arial',true)),n===active);
 if(descs[n])tx(x+w/2,y+80,descs[n],n===active?wine:muted,Math.min(18,fit(descs[n],w+5,18)),n===active);
 })}
 function plots(rows,unit,selected,limit=null,cap=''){
 let mx=Math.max(1,...rows.map(q=>q[1]),limit||0),h=(cap?112:131)/rows.length,w=480;
 for(let [n,[label,val]] of rows.entries()){
 let y=10+h*n;tx(3,y+h*.67,label,dark,Math.min(17,fit(label,207,17)),false,'start');
 block(219,y+4,w,h-9,faint);block(219,y+4,w*val/mx,h-9,n===selected?wine:blue,'',16,n===selected);
 tx(817,y+h*.67,fmt(val)+unit,n===selected?wine:dark,18,true,'end')}
 if(limit!==null){let x=219+limit*w/mx;line(x,3,x,12+h*rows.length,dark,2,'5 3')}
 if(cap)tx(412,144,cap,muted,16)
 }
 if(steps[j][3]==='compare'){
 const [,a1,b1,x,y]=PAIRS[key];
 [a1,b1].forEach((lab,n)=>{let c=n?wine:blue,x0=4+420*n;
 tx(x0+24,39,n?'변경':'기준',c,18,true);
 block(x0+62,8,336,49,c,lab,19,true);
 line(x0+227,59,x0+227,84,c,2);
 a+='<path d="M'+(x0+221)+' 80l6 9 6 -9Z" fill="'+c+'"/>';
 block(x0+62,91,336,47,dark,n?y:x,19,true)});
 return svg()}
 if(key===OVER&&j===0){
 let [t,d,p,l,b]=v;
 tx(2,36,'코드 수정 예제',wine,17,true,'start');tx(160,36,'“빈 목록을 넣으면 오류가 납니다. 0을 반환하도록 고쳐 주세요.”',dark,23,true,'start');
 tx(1184,35,'마감  '+fmt(b)+'초',blue,19,true,'end');
 let labels=['요청 입력','모델 호출','도구 실행','캐시 확인','모델 복귀','응답 검증'],sub=['오류 코드와 테스트','패치 생성','테스트 2개',r.lost?'재계산 0.3초':'접두부 재사용','테스트 결과 반영',r.bad?'정답 · 마감 초과':'정답 · 마감 충족'];
 let times=['0초',fmt(t)+'초',fmt(d)+'초 소요',p?'5.5초에 압박':'공간 여유',fmt(r.ready)+'초',fmt(r.finish)+'초'];
 for(let n=0;n<6;n++){
 let x=85+n*203;
 a+='<g class="pointer" data-step="'+(n+1)+'"><rect x="'+(x-84)+'" y="56" width="170" height="162" fill="transparent"/>';
 if(n)arrow(x-121,104,x-82,104);
 block(x-79,76,158,56,(n===5&&r.bad)||(n===3&&r.lost)?wine:(n%2?dark:blue),labels[n],20,true);
 tx(x,166,sub[n],dark,18,true);tx(x,196,times[n],muted,17);
 a+='</g>'}
 a+='<path d="M897 209 V242 H288 V218" stroke="'+wine+'" stroke-dasharray="5 4" fill="none" stroke-width="1.6"/><path d="M282 220l6 -10 6 10Z" fill="'+wine+'"/>';
 block(435,225,310,32,paper,'테스트가 실패하면 다시 수정',17);
 tx(2,278,'각 단계를 눌러 해당 장면으로 이동할 수 있습니다.',muted,16,false,'start');tx(1184,278,'설명용 계산  ·  도구 1회  ·  최종 응답 1초',muted,16,false,'end');
 return svg(1188,300)}
 if(key===OVER||key==='AgentServeSim'){
 const demo=key===OVER,t=demo?v[0]:4,d=demo?v[1]:v[2],p=demo?v[2]:v[3],end=demo?r.end:4+v[1]*2*Math.max(.3,1-v[0]/100),back=t+d,lost=demo?r.lost:r.bad;
 let ready=back+(lost?.3:0);
 if(j<3||j===steps.length-2){
 if(j===steps.length-2)chain(demo?['실행 계획','상태 관리','정책 갱신']:['기존 로그','새 모델','새 패치','새 경로'],demo?2:3,demo?['Murakkab · SymbioSys','CARTA · AgentServeSim','ShadowSched · RSI-Scale']:['실패 기록','행동 변화','다른 테스트','다시 실행']);
 else chain(demo?['mean([])','0으로 나눔','예외 처리 추가','테스트 요청']:['호출 기록','대기열','첫 모델 호출','도구 복귀'],j===2?2:j,demo?['입력','오류 발견','return 0','2건']:['일감 복원','순서 결정','4초에 종료','시각 재계산']);return svg()}
 let X=q=>139+(q-t)*642/(Math.max(end,ready,p?5.5:0,t+2)-t+.04),ev=j>=(demo?4:7),final=j>=(demo?5:8);
 tx(1,46,'도구 대기',dark,17,true,'start');tx(1,90,'캐시 상태',dark,17,true,'start');
 block(139,24,X(back)-139,28,dark,'',17,true);block(139,68,X(Math.min(back,end))-139,28,blue,'',17,true);
 if(back>end)block(X(end),68,X(lost&&ev?5.5:back)-X(end),28,faint);
 if(ev&&lost)block(X(5.5),68,X(back)-X(5.5),28,wine,'',17,true);
 if(p&&ev&&5.5>=t)line(X(5.5),15,X(5.5),104,wine,2,'4 3');
 if(final&&lost)block(X(back),24,X(ready)-X(back),28,wine,'',17,true);
 tx(139,18,fmt(t)+'초 시작',dark,15,true,'start');tx(808,18,'복귀 '+fmt(back)+'초',dark,16,true,'end');
 tx(139,122,'보호 기한 '+fmt(end)+'초',blue,17,true,'start');
 tx(465,122,ev?(p?'5.5초 공간 압박':'공간 압박 없음'):'도구 시간 '+fmt(d)+'초',muted,16);
 tx(810,122,ev?(lost?'축출 · 복구 0.3초':'재사용 가능'):'보호 중인 KV',ev&&lost?wine:blue,17,true,'end');
 return svg()}


 if(key==='Murakkab'){
 if(j<3){
 block(3,55,116,40,dark,'풀이 영상');line(119,75,158,75);line(158,35,158,116);
 arrow(158,35,197,35);arrow(158,116,197,116);
 block(199,16,332,39,j===1?wine:blue,'코드 생성   ·   GPU 4장   ·   20초');
 block(199,97,137,39,j===2?wine:blue,'객체 검출');arrow(336,116,395,116);block(395,97,136,39,j===2?wine:blue,'음성 인식');
 line(531,35,610,35);line(531,116,610,116);line(610,35,610,116);arrow(610,75,662,75);block(663,55,160,40,dark,'검증   +3초');return svg()}
 const [d,w,o,g]=v,nums=[6,5,5,4],ok=r.bars.map((q,h)=>[h,q[1]]).filter(([h,t])=>g>=nums[h]&&d>=t).sort(([a,x],[b,y])=>nums[a]-nums[b]||x-y);
 if(j<7){const ix=j-3,det=ix>1?o:5,speech=ix%2?w:4,max=Math.max(d,23,det+speech+3),u=530/max;
 tx(4,41,'코드 생성',dark,17,true,'start');tx(4,87,'영상 분석',dark,17,true,'start');
 block(105,20,20*u,29,blue,'',14,true);block(105,67,det*u,29,ix>1?wine:blue,'',14,true);block(105+det*u+2,67,speech*u-2,29,ix%2?wine:blue,'',14,true);
 let join=Math.max(20,det+speech);block(105+join*u,20,3*u,76,dark);
 line(105+d*u,6,105+d*u,105,wine,2,'4 3');
 tx(810,41,'20초',dark,18,true,'end');tx(810,87,det+' + '+speech+'초',dark,18,true,'end');
 tx(414,135,'GPU 연산은 청록색, CPU 연산은 적색   ·   검증 3초   ·   점선은 '+d+'초 마감',muted,17)}
 else plots(r.bars,'초',ok[0]?.[0]??-1,d,'점선은 '+d+'초 마감   ·   GPU '+g+'장 이내에서 '+(ok.length?'붉은 막대가 선택한 배치':'가능한 배치 없음'));
 return svg()}
 if(key==='SymbioSys'){
 if(j<4||j===5||j===6||j===7){
 let ph=j<4?j:j===5?2:j===6?1:3;
 chain(j<4?['학습 과제','후보 생성','부하 재현','결과 저장']:['새 질문','계획 생성','근거 검색','최종 답변'],ph,j<4?['질문과 정답','모델과 종료 규칙','서버 대기 포함','시간과 점수']:['두 연구소 비교','JSON','개관일 확인','순서 비교'])}
 else{let [q,l,d]=v;if(j===4)l=d=0;
 let u=[39,40,42-l],t=[109,22.8+d,16+d];if(j===8)t=[109,22.8,16];
 let pick=[0,1,2].filter(x=>u[x]>=q).sort((x,y)=>t[x]-t[y])[0];
 plots(t.map((x,h)=>[['대형','중형','조기 종료'][h]+'  '+u[h]+'점',x]),'초',pick,null,pick===undefined?'모든 후보가 '+q+'점 미만':'붉은 막대가 '+q+'점 이상인 후보 중 가장 짧은 시간')}
 return svg()}
 if(key==='CARTA'){
 let [p,n,k,b]=v,dis=r.bars[0][1],cost=r.bars[1][1],plan=dis>cost,cut=plan&&k<3;
 if(j<3||j>=8){
 let lab=['지시문','대화 이력','오류 위치','다음 입력'];
 for(let h=0;h<4;h++){let x=h*205+9;
 block(x,19,198,39,h===2?wine:dark,lab[h]+(h===2?' 212토큰':''));
 block(x,87,198,39,h===2&&(j<3||cut)?wine:h<k?blue:faint,h===2&&(j<3||cut)?(j<3?'후보 · 12토큰':'표식 · 12토큰'):h<k?'캐시 적중':'다시 계산',17,h===2)}
 tx(414,79,j<3?'편집 가능한 구간':(cut?(b?'유일한 근거가 사라짐':'세 번째 단위 편집'):'기존 기록을 유지'),muted,16,true)}
 else if(j<6)plots(r.bars,'',cost>=dis?1:0,null,'토큰 상당량   ·   재조회 확률 '+p+'%   ·   '+(plan?'편집 예약':'원문 보존'));
 else chain(['가용 용량','유휴 두 세션','정수 한도','새 요청'],j===6?2:3,['8,800토큰',plan?'5,800토큰':'6,000토큰',plan?'5개':'4개',plan?'입장':'대기']);return svg()}
 if(key==='OasisKV'){
 if(j<=2||j>=8){let q=[76.04,76.67,75.52,71.67],n=q.findLastIndex(x=>x>=v[0]);plots(r.bars,'×',n,null,'밀집 방식 대비 처리율   ·   '+v[0]+'점 이상인 후보 중 '+(n<0?'선택 불가':'붉은 막대 선택'))}
 else if(j<6)chain(['원본 KV','키 요약','근사 질의','헤드별 예측'],j-2,['원격 노드','최소·최대','초안 토큰','AB와 GH']);
 else {for(let n=0;n<2;n++){let y=16+n*65;
 block(5,y,162,44,n?wine:faint,n?'원격 GH':'AB 전송 생략');if(n)arrow(167,y+22,314,y+22);
 block(315,y,174,44,blue,n?'호스트 GH':'호스트 AB');
 if(j>=7){arrow(490,y+22,635,y+22);block(638,y,181,44,dark,n?'GPU · H1 조각':'GPU · H0 조각',17,true)}}}return svg()}
 if(key==='Tandem'){
 let [n,w,b]=v;
 if(j<3)chain(['복귀 A','서버 X','서버 Y','비교'],j,['4,096토큰',n+' 미캐시',n+2000+' 미캐시','앞선 일감 포함']);
 else if(j===4||j===5){let t=n+(n<w*b?Math.min(256,b):b);plots([['X의 예상량',t],['Y의 예상량',n+2000]],'토큰',0,null,'두 서버의 단순화한 대기량 비교')}
 else plots(r.bars,'',n<w*b?0:1,null,n===w*b?'동점이므로 먼저 온 B부터 실행':'미캐시 길이 ÷ 가중치   ·   작은 값 우선');return svg()}
 if(key==='ShadowSched'){
 if(j<4)chain(['실제 요청','기록 수집','후보 선별','병렬 모의'],j,['현행 정책','부하·캐시','212개 구성','같은 요청 사용']);
 else if(j>=9)plots(j===9?[['평균 TTFT 감소',13],['p90 TTFT 감소',27]]:[['급증 구간 오차',48]],'%',-1,null,'논문의 별도 관측값');
 else plots(r.bars.slice(0,j<6?2:j<7?3:4),' ms',j<6?1:j===6?2:3,100,'점선은 현행 100 ms   ·   '+(j<7?'후보의 실제 지연은 아직 모름':'후보의 가상 실측값 공개'));return svg()}
 if(key==='RSI-Scale'){
 if(j<3)chain(['실제 요청','배치 기록','새 규칙','격리 재생'],j,['입장과 배정','상태 저장','코드 변경','순서 비교']);
 else if(j<8)plots(r.bars,'%',v[0]<v[1]?0:1,100,'기준 100%   ·   한 순서라도 느려지면 최솟값 사용');
 else if(j<10)chain(['과거 배정','상태 복원','병렬 검증','정책 교체'],j===8?1:3,['이력 재생','세션 유지','결정 검사','실행 전 통과 필요']);
 else if(j===10)plots([['현행',80],['후보',v[2]]],'건',1,80,'가상 정답 수   ·   같은 100건을 채점');
 else plots([['고정 정책',12437],['운영 중 갱신',18170]],' tok/s',1,null,'같은 게이트웨이의 64노드 실험');return svg()}


 const pipelines={
 'SKILL-DISCO':['게시물 등록','행동 추출','코드 생성','실패 복구','묶어서 실행','총비용'],
 'Agent workloads':['CPU 2개','도구 3개','계산 위주','외부 대기','완료 시간','부하 변화'],
 'EvoRoute':['새 과제','유사 이력','후보 선별','확률 표집','결과 저장','분포 변화'],
 'Mosaic':['긴 문맥','상주 KV','헤드 구분','장치 배정','결과 병합','CPU 경합'],
 'SHADOWPREFILL':['모델 A','B에 등록','여유 시간','남은 KV','전환 지연','전체 시간'],
 'Unified AI Gateway':['사용자 이동','모델 선택','비용 계산','경로 비교','실행','대역폭 하락'],
 [ENDING]:['이전 기록','시간 재생','경로 변화','이웃 작업','순위 오차','성공 판정','다음 실험']
 };
 let seq=pipelines[key]||steps.map((x,n)=>x[1][0][0]);
 if(key===ENDING&&j===4)plots([['현행',100],['후보 예측',95],['후보 실제',105]],' ms',2,100,'후보를 그대로 쓰면 5 ms 손해');
 else if(key==='SHADOWPREFILL'&&j===3)chain(['준비한 KV','남은 접두부','나머지 계산','생성 시작'],2,['모델 B','적중한 만큼','누락분만','첫 토큰']);
 else if(key==='Agent workloads'&&j>=2&&j<=3){
 for(let q=0;q<2;q++){let y=23+q*63;tx(0,y+26,'코어 '+(q+1),dark,18,true,'start');block(110,y,147,39,blue,'도구 '+(q?'B':'A'));block(262,y,284,39,j===2?blue:faint,j===2?'CPU 연산':'외부 응답 대기',17,true)}
 block(585,52,236,45,wine,'도구 C는 대기 중')}
 else chain(seq,j,steps.map((x,h)=>h===j?({input:'입력',compute:'처리',decision:'선택',output:'출력',limit:'한계'}[x[3]]||'현재'):''));
 return svg();
}
