// One deterministic clock drives the diagram, values, narration, transcript and seek bar.
const lesson=(()=>{
const mainLength=COURSE.length,sectionNames=SECTIONS.concat('부록');
let bonusTitles=['캐시 용량과 사용자별 마감','혼잡 제어','GPU 설계 탐색','통신 스케줄','전문가 병렬화','노드 검사','패킷 처리','키와 값 처리','코어 공유','네트워크 서비스','사전 실행','코드 합성'];
[45,...Array.from({length:11},(_,n)=>49+n)].forEach((n,h)=>{
 let d=D[n];COURSE.push([d.key,6,n+1,bonusTitles[h],bonusTitles[h]])});
const $f=$('film'),label={compare:'대조 예제',input:'입력',compute:'중간 과정',decision:'결정',output:'출력',limit:'한계'},model=k=>k===OVER?DEMO:L[k];
const inputs=COURSE.map(([k])=>model(k)?.v[0].slice()),presets=inputs.map(x=>x?0:-1);
let chapters=[],time=0,chapter=0,step=0,scene=null,tot=0,aux=false,playing=false,last=0,rate=1,raf;
const clock=v=>pad(Math.floor(v/60))+':'+pad(Math.floor(v%60));
const sentenceSplit=s=>s.split(/(?<=[.!?。])\s+/u).filter(Boolean);
function prepare(){
 let t=0;
 chapters=COURSE.map(([key,group,slide,title,topic],id)=>{
 if(id===mainLength){tot=t;t=0}
 const v=inputs[id],m=model(key),r=m?.run(v),begin=t,stages=TRACES[key](v,r);
 const scenes=stages.map(([name,vars,script,kind],n)=>{
 let start=t,cues=sentenceSplit(script).map(line=>{let from=t;t+=Math.round(1000*Math.max(2.15,0.75+line.length/6.8))/1000;return{line,from,to:t}});
 return {name,vars,script,kind,cues,start,end:t,n,id}});
 return {id,key,group,title,topic,v,m,r,slide,begin,end:t,stages,scenes}
 })
}
function duration(){return aux?chapters.at(-1).end:tot}
function range(){return aux?chapters.slice(mainLength):chapters.slice(0,mainLength)}
function fitLine(el,limit,low=13){
 let f=parseFloat(getComputedStyle(el).fontSize);
 while(f>low&&el.getBoundingClientRect().width/Math.min(innerWidth/1280,innerHeight/720)>limit){f-=.5;el.style.fontSize=f+'px'}
}
function head(){
 const c=chapters[chapter];
 $('chapters').innerHTML=sectionNames.map((n,h)=>'<button data-section="'+h+'" class="'+(h===c.group?'sel':'')+'"><b>'+pad(h+1)+'</b>'+n+'</button>').join('');
 $('srcBtn').textContent='근거 '+pad(c.slide)+'쪽';
 $('chapterName').textContent=(aux?'Appendix':'Agentic AI Serving')+'   /   '+c.key;
 $('previousChap').disabled=chapter===0;
 $('nextChap').disabled=chapter===COURSE.length-1;
 $('stepBack').disabled=!chapter&&!step;
 $('stepForward').disabled=chapter===COURSE.length-1&&step===c.scenes.length-1;
}
function render(){
 const c=chapters[chapter],{key,title,m,v,r,stages,scenes}=c,z=scenes[step];scene=z;head();
 const hero=chapter===0&&step===0;
 let choices=z.kind==='compare'?'<label>고정 대조 예제</label><span>입력 하나만 바꿔 두 결과를 비교합니다. 직접 조절한 값과 구분합니다.</span><button class="edit" data-step="'+resultStep(c)+'">내 설정의 출력</button><button class="tog" data-cmd="compare">조건 비교</button>':m?'<label>예제 조건</label>'+m.p.map((p,n)=>'<button data-preset="'+n+'" class="'+(presets[chapter]===n?'selected':'')+'">'+p+'</button>').join('')+'<button class="edit" data-cmd="params">입력 조절'+(presets[chapter]<0?' · 수정됨':'')+'</button><button class="tog" data-cmd="compare">조건 비교</button>':
 '<label>'+(chapter===mainLength?'미공개 연구 요약':key===ENDING?'검증할 연구 질문':'논문 동작 예제')+'</label><span>'+E(D[c.slide-1].cite.split('. ')[0])+'</span><button class="edit" data-cmd="source">실험 출처</button>';
 let html='<h2><span>'+(hero?'Agentic AI Serving':E(key))+'</span>'+E(title)+'</h2>';
 if(hero){
 html+='<div class="hero">'+motion(key,step,v,r,stages)+'</div><div id="heroTrack">'+
 [[1,'계획을 고른다','Murakkab · SymbioSys'],[3,'기억과 순서를 정한다','CARTA · AgentServeSim · OasisKV · Tandem'],[7,'정책을 검증하고 바꾼다','ShadowSched · RSI-Scale']].map(([h,a,b],n)=>'<button data-chapter="'+h+'"><i>'+pad(n+1)+'</i><strong>'+a+'</strong><small>'+b+'</small></button>').join('')+'</div>';
 }else{
 html+='<div class="choices">'+choices+'</div><div id="workbench"><div id="trail" style="--count:'+scenes.length+'">'+scenes.map((u,h)=>'<button data-step="'+h+'" class="'+(step===h?'now':step>h?'done':'')+'"><i>'+pad(h+1)+'</i><em>'+E(u.name)+'</em></button>').join('')+'</div>'+
 '<div id="newstate"><h3><i class="'+(z.kind==='limit'?'warn':'')+'">'+label[z.kind]+'</i>'+E(z.name)+'<small>'+pad(step+1)+' / '+pad(scenes.length)+'</small></h3>'+
 '<div id="motion">'+motion(key,step,v,r,stages)+'</div><div id="ledger" class="appear '+(z.vars.length===2?'pair':'')+'">'+z.vars.map(([k,a])=>'<div class="item"><small>'+E(k)+'</small><b>'+E(a)+'</b></div>').join('')+'</div></div></div>'}
 $('story').innerHTML=html;
 for(const em of document.querySelectorAll('#trail em'))fitLine(em,278,13);
 for(const el of document.querySelectorAll('#ledger .item')){
 let a=el.querySelector('small'),b=el.querySelector('b');fitLine(a,142,13);fitLine(b,el.clientWidth-a.offsetWidth-13,13)}
 $('ccband').innerHTML='<div class="cclabel"><span>'+pad(chapter+1)+'  /  '+pad(step+1)+'</span>한국어 자막</div><p>'+z.cues.map(o=>'<span>'+E(o.line)+'</span>').join(' ')+'</p>';
 let p=$('ccband').querySelector('p');for(let fs=22;fs>=16;fs--){p.style.fontSize=fs+'px';p.style.fontWeight='600';if(p.offsetHeight<=103)break}p.style.fontWeight='';
 $('currentMark').textContent=(aux?'부록 ':'본문 ')+pad(aux?chapter-mainLength+1:chapter+1)+' / '+pad(aux?chapters.length-mainLength:mainLength);
 try{history.replaceState(null,'','#lecture-'+(chapter+1)+'-'+(step+1))}catch{}
 tick()
}
function tick(){
 let s=$('seek'),m=duration();
 let fraction=(time-scene.start)/(scene.end-scene.start);
 let items=document.querySelectorAll('#ledger .item');
 let focus=Math.min(items.length-1,Math.floor(fraction*items.length));
 items.forEach((el,n)=>el.classList.toggle('highlight',playing&&focus===n));
 $f.style.setProperty('--sceneProgress',(100*fraction)+'%');s.max=m;s.value=time;s.style.setProperty('--pos',100*time/m+'%');
 $('movieClock').textContent=clock(time)+' / '+clock(m);$('moviePlay').textContent=playing?'Ⅱ  일시정지':time>=m?'↻  다시 보기':time===0?'▶  강의 재생':'▶  이어보기';
 $('ccband').classList.toggle('reading',playing);
 [...$('ccband').querySelectorAll('p span')].forEach((e,h)=>e.classList.toggle('speaking',time>=scene.cues[h].from&&time<scene.cues[h].to));
}
function pause(){playing=false;cancelAnimationFrame(raf);if(scene)tick()}
function jump(c,j=0){
 pause();if($('pop').open)$('pop').close();
 chapter=Math.max(0,Math.min(chapters.length-1,c));aux=chapter>=mainLength;
 step=Math.max(0,Math.min(j,chapters[chapter].scenes.length-1));time=chapters[chapter].scenes[step].start;render()
}
function seek(x){
 time=Math.min(Math.max(0,x),duration());let pool=range(),c=pool.find(y=>time<y.end)||pool.at(-1),z=c.scenes.find(a=>time<a.end)||c.scenes.at(-1);
 if(chapter!==c.id||step!==z.n){chapter=c.id;step=z.n;render()}else tick()
}
function change(d){
 let n=step+d;if(n<0){if(chapter>0)jump(chapter-1,chapters[chapter-1].scenes.length-1)}
 else if(n>=chapters[chapter].scenes.length){if(chapter<chapters.length-1)jump(chapter+1)}
 else jump(chapter,n)
}
function frame(now){
 if(!playing)return;if(now-last<65){raf=requestAnimationFrame(frame);return}let span=Math.min(1,Math.max(0,(now-last)/1000));last=now;seek(time+span*rate);
 if(time>=duration())pause();else raf=requestAnimationFrame(frame)
}
function toggle(){if(playing)return pause();if(time>=duration())seek(0);playing=true;last=performance.now();tick();raf=requestAnimationFrame(frame)}
function showDialog(title,html){
 pause();$('pt').textContent=title;$('details').innerHTML=html;if(!$('pop').open)$('pop').showModal();$('pop').scrollTop=0
}
function listChapters(group=-1){
 showDialog('강의 목차',sectionNames.map((name,n)=>group===-1||group===n?'<h3>'+pad(n+1)+'　'+name+'</h3><div class="courseButtons">'+chapters.filter(c=>c.group===n).map(c=>'<button data-chapter="'+c.id+'"><small>'+clock(c.begin)+'　'+E(c.key)+'　·　'+c.scenes.length+'단계</small>'+E(c.title)+'</button>').join('')+'</div>':'').join('')+'<p>본문을 마치면 자동 재생이 멈춥니다. 부록은 독립적으로 재생합니다.</p>');
}
function transcript(){
 const c=chapters[chapter];
 showDialog(c.key+'　/　강의 대본','<button class="inlineAction" data-cmd="sub">현재 '+(aux?'부록':'본문')+' 자막 저장 (.srt)</button><button class="inlineAction" data-cmd="notes">논문별 한국어 해설</button>'+
 c.scenes.map(z=>'<button data-step="'+z.n+'" class="cue '+(step===z.n?'active':'')+'"><small>'+clock(z.start)+'　'+E(z.name)+'</small>'+E(z.script)+'</button>').join(''));
 if(step>1)$('pop').scrollTop=Math.max(0,document.querySelector('.cue.active').offsetTop-150)
}
function subtitles(list){
 let res=[],stamp=t=>new Date(Math.round(t*1000)).toISOString().slice(11,23).replace('.',',');
 for(const c of list)for(let z of c.scenes)for(let line of z.cues)
 res.push((res.length+1)+'\n'+stamp(line.from)+' --> '+stamp(line.to)+'\n'+line.line+'\n');
 return res.join('\n')
}
function saveSub(){
 let a=document.createElement('a'),url=URL.createObjectURL(new Blob(['\uFEFF',subtitles(range())],{type:'text/plain;charset=utf-8'}));a.href=url;a.download=aux?'appendix.ko.srt':'lecture.ko.srt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}


function changeInputs(vals,idx,goTo){
 inputs[chapter]=vals.slice();presets[chapter]=idx;prepare();jump(chapter,goTo);
}
function parameters(){
 const c=chapters[chapter],m=c.m;if(!m)return listChapters(c.group);
 let v=c.v.slice();
 showDialog(c.key+'　/　입력 조절','<p>'+E(m.ref)+'</p><div class="params">'+m.fields.map(([name,unit,l,h,inc],n)=>'<label>'+E(name)+'<output id="val'+n+'"></output><input type="range" data-range="'+n+'" min="'+l+'" max="'+h+'" step="'+inc+'" value="'+v[n]+'"></label>').join('')+'</div><div id="trialOut"></div><p id="trialWhy"></p><button class="primaryAction" id="seeInput">현재 단계에 적용</button><button class="inlineAction" id="seeAll">처음부터 재생</button><button class="inlineAction" id="seeResult">출력으로 이동</button>');
 function update(){
 m.fields.forEach((f,n)=>$('val'+n).textContent=f[5]?f[5][v[n]]:v[n]+' '+f[1]);
 let r=m.run(v);$('trialOut').textContent=r.out;$('trialWhy').textContent=r.why
 }
 update();for(let el of document.querySelectorAll('[data-range]'))el.oninput=()=>{v[+el.dataset.range]=+el.value;update()};
 $('seeInput').onclick=()=>changeInputs(v,-1,scene.kind==='compare'?resultStep(c):step);$('seeAll').onclick=()=>{changeInputs(v,-1,0);toggle()};$('seeResult').onclick=()=>changeInputs(v,-1,resultStep(c))
}
function resultStep(c){let n=c.scenes.findIndex(y=>y.kind==='output');return n<0?c.scenes.length-2:n}
function compare(){
 const c=chapters[chapter],m=c.m;if(!m)return;
 let list=m.v.map((v,h)=>[v,m.p[h],h]);if(presets[chapter]<0)list.push([c.v,'직접 입력',-1]);
 showDialog('어떤 입력에서 결과가 달라질까?　/　'+c.key,'<p>'+E(m.ref)+'</p>'+list.map(([v,n,h])=>{
 let r=m.run(v);let input=m.fields.map(([k,unit,,,,options],q)=>'<span style="color:'+(v[q]!==m.v[0][q]?wineColor:ink)+'">'+E(k)+' '+(options?options[v[q]]:v[q]+unit)+'</span>').join('　');
 return '<button class="cue" data-result="'+h+'"><small>'+E(n)+'　·　출력 보기 ↗</small>'+input+'<br><b>'+E(r.out)+'</b><br>'+E(r.why)+'</button>'
 }).join('')+(m.proof?'<p><b>논문에서 확인한 범위</b>　'+E(m.proof)+'</p>':''));
}
const wineColor='#8b2c39';
function appendix(which){
 pause();if($('pop').open)$('pop').close();
 const c=chapters[chapter];draw(c.slide-1,0);
 if(which==='slides'){document.body.classList.remove('lecture');reveal();return}
 if(which==='limits')panel(which,c.key===OVER||c.key===ENDING?'Open questions':c.key==='Relay'&&step>=5?'Relay R14':c.key);
 else panel(which);
}
function mainMode(id,n=0){stop();document.body.classList.add('lecture');jump(id,n)}
function menu(ev){
 const el=ev.target.closest('[data-step],[data-chapter],[data-section],[data-preset],[data-result],[data-cmd]');
 if(!el)return;
 let d=el.dataset,c=chapters[chapter];
 if(d.chapter!==undefined)jump(+d.chapter);
 if(d.section!==undefined){let ix=+d.section;let pool=chapters.filter(c=>c.group===ix);pool.length===1?jump(pool[0].id):listChapters(ix)}
 if(d.step!==undefined)jump(chapter,+d.step);
 if(d.preset!==undefined)changeInputs(c.m.v[+d.preset],+d.preset,step);
 if(d.result!==undefined)changeInputs(+d.result===-1?c.v:c.m.v[+d.result],+d.result,resultStep(c));
 if(d.cmd)({play:toggle,prev:()=>change(-1),next:()=>change(1),prior:()=>jump(chapter-1),after:()=>jump(chapter+1),list:()=>listChapters(),sub:saveSub,script:transcript,compare,params:parameters,reset:()=>jump(chapter),slides:()=>appendix('slides'),source:()=>appendix('sources'),notes:()=>appendix('notes'),limits:()=>appendix('limits'),full})[d.cmd]?.();
 if(ev.target.tagName==='BUTTON')ev.target.blur()
}
$f.tabIndex=-1;
$f.innerHTML='<div class="mast"><strong>MSRA 26</strong><span id="chapterName"></span><button data-cmd="list">강의 목차</button><button data-cmd="script">대본</button><button data-cmd="limits">한계와 검증</button><button data-cmd="source">출처</button><button id="srcBtn" data-cmd="slides">근거 슬라이드</button><button data-cmd="full">전체 화면</button></div><div id="chapters"></div><div id="story"></div><div id="ccband" lang="ko"></div><input id="seek" aria-label="재생 시간 이동" type="range" step="0.1" min="0"><div id="belt"><button id="moviePlay" data-cmd="play"></button><time id="movieClock"></time><button data-cmd="prev" id="stepBack">‹ 이전 단계</button><button data-cmd="next" id="stepForward">다음 단계 ›</button><button data-cmd="prior" id="previousChap">이전 주제</button><button data-cmd="after" id="nextChap">다음 주제</button><select id="rate" aria-label="재생 속도">'+[.5,.75,1,1.25,1.5,2,3].map(x=>'<option value="'+x+'" '+(x===1?'selected':'')+'>'+x+'×</option>').join('')+'</select><button data-cmd="reset">↺ 처음</button><span id="currentMark"></span></div>';
$f.addEventListener('click',menu);$('details').addEventListener('click',menu);
$('seek').oninput=e=>{seek(+e.target.value);last=performance.now()};$('seek').onchange=e=>e.target.blur();$('rate').onchange=e=>{rate=+e.target.value;e.target.blur()};
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause()});
$('watch').onclick=()=>{let n=COURSE.findIndex(q=>q[0]===D[i].key);if(n<0)n=i>=40?mainLength-1:0;mainMode(n,n===chapter?step:0)};
addEventListener('keydown',e=>{
 if(!document.body.classList.contains('lecture')||e.ctrlKey||e.altKey||e.metaKey)return;
 if($('pop').open){
  if(e.key==='Escape'){e.preventDefault();$('pop').close();$f.focus({preventScroll:true})}
  return
 }
 if(e.target.matches('input,select'))return;
 if(e.code==='Space'||e.key===' '){e.preventDefault();if(!e.repeat)toggle();return}
 
 let actions={' ':toggle,p:toggle,arrowright:()=>change(1),arrowleft:()=>change(-1),arrowdown:()=>jump(chapter+1),arrowup:()=>jump(chapter-1),home:()=>jump(0),end:()=>jump(mainLength-1),r:()=>jump(chapter),o:()=>listChapters(),l:()=>appendix('limits'),n:transcript,x:parameters,f:full,s:()=>appendix('sources'),v:()=>appendix('slides')};
 let action=actions[e.key.toLowerCase()];if(action){e.preventDefault();action()}
});
prepare();
if(!startHash.match(/^#\d+/)){
 let parts=startHash.match(/^#lecture-(\d+)-(\d+)/);mainMode(parts?+parts[1]-1:0,parts?+parts[2]-1:0);
}
return {get chapters(){return chapters},get playing(){return playing},get chapter(){return chapter},get step(){return step},get time(){return time},get total(){return tot},mainLength,jump,seek,mainMode,subtitles,toggle,pause,changeInputs}
})();

