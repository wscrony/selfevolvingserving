// One deterministic clock drives the diagram, values, narration, transcript and seek bar.
const lesson=(()=>{
const mainLength=COURSE.length,sectionNames=SECTIONS.concat('Appendix');
const bonusTitles=['How does one admission affect other users?','How should a video call respond to congestion?','How can we compare GPU designs?','When should each GPU send data?','What if one expert gets more work?','How much testing is enough?','How does a packet filter run?','Where should a lookup execute?','Can gateways share processor cores?','Which actions can a policy change?','When is a previous result reusable?','Which training data improves code?'];
for(const item of COURSE)if(item[2]>=6)item[2]+=3;
[48,...Array.from({length:11},(_,n)=>52+n)].forEach((n,h)=>{
 let d=D[n];COURSE.push([d.key,6,n+1,bonusTitles[h],bonusTitles[h]])});
const $f=$('film'),label={context:'Setup',map:'Layers',compare:'Comparison',input:'Input',compute:'Calculation',decision:'Decision',output:'Output',limit:'Limits'},model=k=>k===OVER?DEMO:L[k];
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
 let start=t,cues=sentenceSplit(script).map(line=>{let from=t;t+=Math.round(1000*Math.max(2.15,0.75+line.length/14.7))/1000;return{line,from,to:t}});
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
 $('srcBtn').textContent='Slide '+pad(referencePage(c,scene));
 $('chapterName').textContent=evidenceTag(c,scene);$('chapterName').className=c.key==='Relay'?'ours':'';
 $('previousChap').disabled=chapter===0;
 $('nextChap').disabled=chapter===COURSE.length-1;
 $('stepBack').disabled=!chapter&&!step;
 $('stepForward').disabled=chapter===COURSE.length-1&&step===c.scenes.length-1;
}
function render(){
 const c=chapters[chapter],{key,title,m,v,r,stages,scenes}=c,z=scenes[step];scene=z;head();
 if(c.key==='Relay'&&step>=5)$('srcBtn').textContent='R14 details';
 const hero=chapter===0&&step===0;$('startInputs').hidden=!hero;
 let choices=z.kind==='compare'?'<label>Fixed comparison</label><span>Only one input changes here. Your settings are saved separately.</span><button class="edit" data-step="'+resultStep(c)+'">My result</button><button class="tog" data-cmd="compare">Compare cases</button>':m?'<label>Scenario</label>'+m.p.map((p,n)=>'<button data-preset="'+n+'" class="'+(presets[chapter]===n?'selected':'')+'">'+p+'</button>').join('')+'<button class="edit" data-cmd="params" title="Keyboard shortcut X opens the input sliders">Change inputs <kbd>X</kbd>'+(presets[chapter]<0?' · edited':'')+'</button><button class="tog" data-cmd="compare">Compare cases</button>':
 '<label>'+(chapter===mainLength?'Our unpublished study':key===ENDING?'Proposed tests':'Guided walkthrough')+'</label><span>'+E(key==='Relay'&&step>=5?'Relay R14 · Follow-up study':D[referencePage(c,z)-1].cite.split('. ')[0].slice(0,75))+'</span><button class="edit" data-cmd="source">Sources</button>';
 let html='<h2><span>'+(hero?'Agentic AI Serving':E(key))+'</span>'+E(title)+'</h2>';
 if(z.kind==='map'){html='<h2>'+E(STACK[step-9].title)+'</h2>'+mapView(step-9)}else if(hero){
 html+='<div class="hero">'+motion(key,step,v,r,stages)+'</div><div id="heroTrack">'+
 [[1,'Plan the work','Murakkab · SymbioSys'],[3,'Manage memory and queues','CARTA · AgentServeSim · OasisKV · Tandem'],[7,'Test and revise the policy','ShadowSched · RSI-Scale']].map(([h,a,b],n)=>'<button data-chapter="'+h+'"><i>'+pad(n+1)+'</i><strong>'+a+'</strong><small>'+b+'</small></button>').join('')+'</div>';
 }else{
 html+='<div class="choices">'+choices+'</div><div id="workbench"><div id="trail" style="--count:'+scenes.length+'">'+scenes.map((u,h)=>'<button data-step="'+h+'" class="'+(step===h?'now':step>h?'done':'')+'"><i>'+pad(h+1)+'</i><em>'+E(u.name)+'</em></button>').join('')+'</div>'+
 '<div id="newstate"><h3><i class="'+(z.kind==='limit'?'warn':'')+'">'+label[z.kind]+'</i>'+E(z.name)+'<small>'+pad(step+1)+' / '+pad(scenes.length)+'</small></h3>'+
 '<div id="motion">'+motion(key,step,v,r,stages)+'</div><div id="ledger" class="appear '+(z.vars.length===2?'pair':'')+'">'+z.vars.map(([k,a])=>'<div class="item"><small>'+E(k)+'</small><b>'+E(a)+'</b></div>').join('')+'</div></div></div>'}
 $('story').innerHTML=html;
 for(const em of document.querySelectorAll('#trail em'))fitLine(em,278,13);
 for(const el of document.querySelectorAll('#ledger .item')){
 let a=el.querySelector('small'),b=el.querySelector('b');fitLine(a,142,13);fitLine(b,el.clientWidth-a.offsetWidth-13,13)}
 $('ccband').innerHTML='<div class="cclabel"><span>'+pad(chapter+1)+'  /  '+pad(step+1)+'</span>Captions</div><p>'+z.cues.map(o=>'<span>'+E(o.line)+'</span>').join(' ')+'</p>';
 let p=$('ccband').querySelector('p');for(let fs=22;fs>=16;fs--){p.style.fontSize=fs+'px';p.style.fontWeight='600';if(p.offsetHeight<=103)break}p.style.fontWeight='';
 $('currentMark').textContent=(aux?'Appendix ':'Lecture ')+pad(aux?chapter-mainLength+1:chapter+1)+' / '+pad(aux?chapters.length-mainLength:mainLength);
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
 $('movieClock').textContent=clock(time)+' / '+clock(m);$('moviePlay').textContent=playing?'Ⅱ  Pause':time>=m?'↻  Replay':time===0?'▶  Play':'▶  Resume';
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
 showDialog('Contents',sectionNames.map((name,n)=>group===-1||group===n?'<h3>'+pad(n+1)+'　'+name+'</h3><div class="courseButtons">'+chapters.filter(c=>c.group===n).map(c=>'<button data-chapter="'+c.id+'"><small>'+clock(c.begin)+'　'+E(c.key)+'　·　'+c.scenes.length+' steps</small>'+E(c.title)+'</button>').join('')+'</div>':'').join('')+'<p>Playback stops at the end of the lecture. The appendix has its own clock.</p>');
}
function transcript(){
 const c=chapters[chapter];
 showDialog(c.key+'　/　Transcript','<button class="inlineAction" data-cmd="sub">Save '+(aux?'Appendix':'Lecture')+' captions (.srt)</button><button class="inlineAction" data-cmd="notes">Slide notes</button>'+
 c.scenes.map(z=>'<button data-step="'+z.n+'" class="cue '+(step===z.n?'active':'')+'"><small>'+clock(z.start)+'　'+E(z.name)+' · '+E(evidenceTag(c,z))+'</small>'+E(z.script)+'</button>').join(''));
 if(step>1)$('pop').scrollTop=Math.max(0,document.querySelector('.cue.active').offsetTop-150)
}
function subtitles(list){
 let res=[],stamp=t=>new Date(Math.round(t*1000)).toISOString().slice(11,23).replace('.',',');
 for(const c of list)for(let z of c.scenes)for(let line of z.cues)
 res.push((res.length+1)+'\n'+stamp(line.from)+' --> '+stamp(line.to)+'\n'+line.line+'\n');
 return res.join('\n')
}
function saveSub(){
 let a=document.createElement('a'),url=URL.createObjectURL(new Blob(['\uFEFF',subtitles(range())],{type:'text/plain;charset=utf-8'}));a.href=url;a.download=aux?'appendix.en.srt':'lecture.en.srt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}


function changeInputs(vals,idx,goTo){
 inputs[chapter]=vals.slice();presets[chapter]=idx;prepare();jump(chapter,goTo);
}
function parameters(){
 const c=chapters[chapter],m=c.m;if(!m)return showDialog('Change inputs','<p>This topic is a guided walkthrough. Choose an interactive example below, then press X to change its assumptions.</p><div class="courseButtons">'+chapters.filter(q=>q.m).map(q=>'<button data-chapter="'+q.id+'">'+E(q.key)+'</button>').join('')+'</div>');
 let v=c.v.slice();
 showDialog(c.key+'　/　Change inputs','<p><b>X is the keyboard shortcut for this panel.</b> Move a slider to see a new prediction. Apply it to this step, replay the topic or jump to the result. These changes run a teaching calculation. They do not start a new hardware experiment.</p><p>'+E(m.ref)+'</p><div class="params">'+m.fields.map(([name,unit,l,h,inc],n)=>'<label>'+E(name)+'<output id="val'+n+'"></output><input type="range" data-range="'+n+'" min="'+l+'" max="'+h+'" step="'+inc+'" value="'+v[n]+'"></label>').join('')+'</div><div id="trialOut"></div><p id="trialWhy"></p><button class="primaryAction" id="seeInput">Apply here</button><button class="inlineAction" id="seeAll">Replay this topic</button><button class="inlineAction" id="seeResult">Show result</button>');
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
 let list=m.v.map((v,h)=>[v,m.p[h],h]);if(presets[chapter]<0)list.push([c.v,'My inputs',-1]);
 showDialog('How do inputs change the result?　/　'+c.key,'<p>'+E(m.ref)+'</p>'+list.map(([v,n,h])=>{
 let r=m.run(v);let input=m.fields.map(([k,unit,,,,options],q)=>'<span style="color:'+(v[q]!==m.v[0][q]?wineColor:ink)+'">'+E(k)+' '+(options?options[v[q]]:v[q]+unit)+'</span>').join('　');
 return '<button class="cue" data-result="'+h+'"><small>'+E(n)+'　·　Show result ↗</small>'+input+'<br><b>'+E(r.out)+'</b><br>'+E(r.why)+'</button>'
 }).join('')+(m.proof?'<p><b>Evidence from the paper</b>　'+E(m.proof)+'</p>':''));
}
const wineColor='#8b2c39';
function appendix(which){
 pause();if($('pop').open)$('pop').close();
 const c=chapters[chapter];draw(referencePage(c,scene)-1,0);
 if(c.key==='Relay'&&step>=5)return panel('limits','Relay R14');
 if(which==='slides'){document.body.classList.remove('lecture');reveal();return}
 if(which==='limits')panel(which,c.key===OVER||c.key===ENDING?'Open questions':c.key==='Relay'&&step>=5?'Relay R14':c.key);
 else panel(which);
}
function mainMode(id,n=0){stop();document.body.classList.add('lecture');jump(id,n)}
function openMap(n=0){
 showDialog('Layer map · Our classification',mapView(n)+'<p>'+E(STACK[n].note)+'</p>');$('pop').classList.add('wideMap')
}
$('pop').addEventListener('close',()=>$('pop').classList.remove('wideMap'));
function showHelp(){
 showDialog('How to follow the lecture',
 '<h3>Start with one user</h3><p>Alice wants to check an invoice. Her agent is a program that asks a language model what to do, calls a tool such as a database, then gives the result back to the model. This lecture covers Microsoft Research Asia (MSRA) Topic 26. The server shares its processors and memory across users. A scheduler decides which work can run next.</p>'+
 '<h3>Try a different outcome</h3><p>Press Space to play or pause. Use ← and → for steps and ↑ and ↓ for topics. Choose <b>Change inputs</b> or press the <b>X key</b>. In One request, change “Bob needs space at 5.5 s” to Yes and choose Show result. Watch what happens to the reply time. Compare cases uses fixed examples. Your edits affect only the teaching simulation.</p>'+
 '<h3>Read the evidence label at the top</h3><p><b>Paper</b> identifies a result or method the authors report. <b>Our example</b> uses assumed inputs or simplified decisions. <b>Our analysis</b> marks our interpretation or a proposed test. <strong class="ours">Our experiment</strong> identifies an unpublished study in the appendix. GPU measurements and simulations have separate labels. Sources, Limits and the numbered reference slide give the details.</p>'+
 '<h3>Terms used in the diagrams</h3><p>A token is a piece of text. Prefill processes input tokens before the first output. Decoding produces new tokens one at a time. A key–value (KV) cache keeps attention data from earlier tokens. Eviction releases that memory. Reuse requires a matching prefix, the same starting sequence of tokens.</p>'+
 '<p>TTFT is time to the first output token. A service-level objective (SLO) sets a target, such as a deadline. A p99 delay is the time at or below which 99% of observed delays fall. A fixed rule can use live measurements. Offline search selects a rule before deployment. Online search can replace it during service.</p>')
}

function menu(ev){
 const el=ev.target.closest('[data-step],[data-chapter],[data-section],[data-preset],[data-result],[data-map],[data-cmd]');
 if(!el)return;
 let d=el.dataset,c=chapters[chapter];
 if(d.map!==undefined)openMap(+d.map);
 if(d.chapter!==undefined)jump(+d.chapter);
 if(d.section!==undefined){let ix=+d.section;let pool=chapters.filter(c=>c.group===ix);pool.length===1?jump(pool[0].id):listChapters(ix)}
 if(d.step!==undefined)jump(chapter,+d.step);
 if(d.preset!==undefined)changeInputs(c.m.v[+d.preset],+d.preset,step);
 if(d.result!==undefined)changeInputs(+d.result===-1?c.v:c.m.v[+d.result],+d.result,resultStep(c));
 if(d.cmd)({map:()=>openMap(),guide:showHelp,play:toggle,prev:()=>change(-1),next:()=>change(1),prior:()=>jump(chapter-1),after:()=>jump(chapter+1),list:()=>listChapters(),sub:saveSub,script:transcript,compare,params:parameters,startParams:parameters,reset:()=>jump(chapter),slides:()=>appendix('slides'),source:()=>appendix('sources'),notes:()=>appendix('notes'),limits:()=>appendix('limits'),full})[d.cmd]?.();
 if(ev.target.tagName==='BUTTON')ev.target.blur()
}
$f.tabIndex=-1;
$f.innerHTML='<div class="mast"><strong data-chapter="0" title="Back to the opening example">MSRA 26</strong><span id="chapterName"></span><button id="startInputs" data-cmd="startParams" title="Press the X key to open sliders">Change inputs <kbd>X</kbd></button><button data-cmd="map">Layer map</button><button data-cmd="guide">Help</button><button data-cmd="list">Contents</button><button data-cmd="script">Transcript</button><button data-cmd="limits">Limits</button><button data-cmd="source">Sources</button><button id="srcBtn" data-cmd="slides">Slides</button><button data-cmd="full">Full screen</button></div><div id="chapters"></div><div id="story"></div><div id="ccband" lang="en"></div><input id="seek" aria-label="Seek" type="range" step="0.1" min="0"><div id="belt"><button id="moviePlay" data-cmd="play"></button><time id="movieClock"></time><button data-cmd="prev" id="stepBack">‹ Back</button><button data-cmd="next" id="stepForward">Next ›</button><button data-cmd="prior" id="previousChap">Prev topic</button><button data-cmd="after" id="nextChap">Next topic</button><select id="rate" aria-label="Speed">'+[.5,.75,1,1.25,1.5,2,3].map(x=>'<option value="'+x+'" '+(x===1?'selected':'')+'>'+x+'×</option>').join('')+'</select><button data-cmd="reset">↺ Restart</button><span id="currentMark"></span></div>';
$f.addEventListener('click',menu);$('details').addEventListener('click',menu);
$('seek').oninput=e=>{seek(+e.target.value);last=performance.now()};$('seek').onchange=e=>e.target.blur();$('rate').onchange=e=>{rate=+e.target.value;e.target.blur()};
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause()});
$('watch').onclick=()=>{if(D[i].key==='Layer map')return mainMode(0,i===5?9:10);if(i===referencePage(chapters[chapter],scene)-1)return mainMode(chapter,step);let n=COURSE.findIndex(q=>q[0]===D[i].key);if(n<0)n=i>=43?mainLength-1:0;mainMode(n,n===chapter?step:0)};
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

