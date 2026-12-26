// Each lab separates its worked example from measurements in the cited paper.
const fmt=(x,n=2)=>Number(x.toFixed(n)).toLocaleString('en-US',{maximumFractionDigits:n});
const L={
'CARTA':{
name:'When does hiding a tool result cost more than it saves?',
ref:'This example simplifies Equation 1 and the prefix check. Costs are measured in equivalent input tokens. The calculation does not predict accuracy.',
proof:'Table 12 reports 4.7 more repeat calls per 100 tool calls for the 27-billion-parameter model compared with keeping all results.',
p:['Rare lookup','Frequent lookup','Cached prefix','Only evidence lost'],v:[[10,4,2,0],[30,4,2,0],[10,4,3,0],[5,4,2,1]],
fields:[['Repeat lookup','%',0,100,1],['Calls left','calls',2,10,1],['Cached prefix','units',0,4,1],['Only evidence','',0,1,1,['No','Yes']]],
run([p,n,k,essential]){let sav=200*n,cost=(3000+212*(n-2))*p/100,plan=cost<sav,apply=plan&&k<3;return {steps:[
['Shorten the log','A 12-token marker replaces 212 tokens. Across '+n+' calls this saves '+fmt(sav)+' tokens.'],
['Price a lookup','A lookup costs 3,000 + 212 × '+(n-2)+' tokens. Multiplying by its probability gives '+fmt(cost)+' expected tokens.'],
['Plan the edit',plan?'The expected gain is '+fmt(sav-cost)+' tokens. Schedule the edit.':'Expected costs reach or exceed the savings. Keep the full log.'],
['Check the cache',!plan?'No edit is pending.':k<3?'Unit 3 is missing. Apply the edit and compute the uncached suffix.':'Unit 3 still matches the original input. Reuse that prefix and skip the edit.']],
bars:[['Possible saving',sav],['Lookup cost',cost]],bad:!!(apply&&essential),out:apply?(essential?'The edit removes the only evidence.':'Apply the edit for an expected net saving of '+fmt(sav-cost)+' tokens.'):plan?'The prefix survives, so this call saves zero tokens.':'Keep the original result to avoid the cost of a repeat lookup.',why:essential&&apply?'An agent may fail to notice the loss and produce a wrong answer without ever repeating the lookup.':'Edit only when the lookup probability is below about '+fmt(100*sav/(3000+212*(n-2)),1)+'% and unit 3 is absent from the cache.'}}},
'Murakkab':{
name:'Can moving a tool to the CPU save a GPU?',
ref:'This small version of Figure 12 uses assumed times. Code generation runs alongside video analysis. Detection and transcription run in sequence on the video path.',
proof:'In Figure 12, plans with six and five graphics processing units (GPUs) met the 30 s deadline. Moving both tools to the CPU left four GPUs in use and missed it.',
p:['30 s deadline','Slower speech','More time','GPU shortage'],v:[[30,14,32,6],[30,26,32,6],[50,14,32,6],[30,14,32,4]],
fields:[['Deadline','s',15,65,1],['CPU speech','s',5,35,1],['CPU detection','s',10,40,1],['GPU limit','GPUs',4,6,1]],
run([d,w,o,g]){let t=(a,b)=>Math.max(20,a+b)+3,choices=[[6,t(5,4)],[5,t(5,w)],[5,t(o,4)],[4,t(o,w)]],names=['Both on GPU','Speech on CPU','Detect on CPU','Both on CPU'],good=choices.map(([gpu,time],j)=>({gpu,time,j})).filter(x=>x.gpu<=g&&x.time<=d).sort((u,v)=>u.gpu-v.gpu||u.time-v.time),best=good[0];return {steps:[
['Assumptions','Four GPUs generate code in 20 s. On a GPU, detection takes 5 s and speech takes 4 s. Verification takes 3 s.'],
['Parallel paths','Take the larger of 20 s and the sum of the two video tool times. Add 3 s for verification.'],
['Check limits','Of the four plans, '+good.length+' meet both limits of '+g+' GPUs and '+d+' s.'],
['Compare cost',best?'Choose the plan with the fewest GPUs. Break ties by finish time.':'Increase capacity, revise the workflow or relax the deadline.']],
bars:choices.map(([gpu,t],j)=>[names[j]+' ('+gpu+')',t]),unit:' s',bad:!best||best.gpu>5,out:best?names[best.j]+' uses '+best.gpu+' GPUs and finishes in '+best.time+' s.':'No plan meets both limits.',why:'For four GPUs to suffice, both the code path and the combined video tools must finish within '+(d-3)+' s. This example checks four plans.'}}},
'SymbioSys':{
name:'Does a good plan survive a change in load?',
ref:'Compare three offline plans from Figure 8 after the fact. The real system generates one plan with a language model. The waiting time and score loss are hypothetical.',
proof:'Under medium load, adjusting model choice and reasoning effort yielded 63% in 33 s on average. Adapting the full workflow yielded 66% in 34 s.',
p:['Original load','Missing evidence','Busy mid-size model','Both changes'],v:[[39,0,0],[39,5,0],[39,0,100],[39,6,100]],
fields:[['Required score','/100',35,42,1],['Early exit loss','points',0,15,1],['Mid-size wait','s',0,150,5]],
run([q,loss,delay]){let names=['Large only','Mid-size answer','Early exit'],t=[109,22.8+delay,16+delay],a=[39,40,42-loss],j=[0,1,2].filter(j=>a[j]>=q).sort((x,y)=>t[x]-t[y])[0],bad=j!==2;return {steps:[
['Past evidence','The plans scored 39, 40 and 42. The third met the threshold and finished fastest at 16 s.'],
['Change the task','Subtract '+loss+' points for missing evidence. The early exit plan now scores '+a[2]+'.'],
['Change the load','Both plans using the mid-size model wait '+delay+' s longer. The large model alone still takes 109 s.'],
['Look back',j===undefined?'All three plans miss the quality threshold.':names[j]+' scores '+a[j]+' and takes '+fmt(t[j])+' s.']],
bars:t.map((x,h)=>[names[h]+' ('+a[h]+')',x]),unit:' s',bad,out:bad?'The original plan misses the threshold or loses on time.':'The original plan is still the fastest qualifying choice.',why:'The planner cannot see final scores at dispatch. Updated estimates of quality and load can reveal when the ranking changes.'}}},
'AgentServeSim':{
name:'Does a cached prefix disappear when protection expires?',
ref:'Equations 2 and 7. The first call ends at 4 s. We assume one possible demand for space, another protected entry and a 0.3 s penalty for rebuilding the saved keys and values (KV).',
proof:'In Table 1, pressure-aware protection increased time under first-come, first-served scheduling. Paired with least attained service first, it reduced mean job time 5.0% against the common baseline.',
p:['No pressure','Evict at 5.5 s','Early return','Longer protection'],v:[[80,2,2,0],[80,2,2,1],[80,2,1,1],[45,2,2,1]],
fields:[['KV occupancy','%',10,100,5],['Tool estimate','s',.5,5,.1],['Tool duration','s',.5,5,.1],['Pressure at 5.5 s','',0,1,1,['No','Yes']]],
run([u,g,a,p]){let life=g*2*Math.max(.3,1-u/100),end=4+life,ret=4+a,ev=!!p&&end<=5.5&&ret>5.5;return {steps:[
['Protect the prefix','40,000 tokens give a length factor of 2. The duration is '+g+' × 2 × '+fmt(Math.max(.3,1-u/100))+' = '+fmt(life)+' s.'],
['Set the deadline','Prefer to keep the entry until '+fmt(end)+' s. Expiry alone does not remove it.'],
['Reclaim space',!p?'No pressure. Keep the entry.':ret<=5.5?'The agent has already returned and uses the entry.':ev?'At 5.5 s the entry has lost protection. Evict it.':'The entry is still protected. Assume another protected entry loses the tie.'],
['Resume','The agent returns at '+fmt(ret)+' s. '+(ev?'Rebuild the prefix by '+fmt(ret+.3)+' s.':'Reuse the prefix immediately.')]],
bars:[['Protection',life],['Tool duration',a],['Pressure test',1.5]],unit:' s',bad:ev,out:ev?'Eviction adds 300 ms.':'The agent can reuse its prefix.',why:'Here eviction requires a demand for space between expiry and return. If pressure coincides with the return, process the return first.'}}},
'ShadowSched':{
name:'Can an accurate baseline still lead to a bad choice?',
ref:'Assume a current mean time to first token (TTFT) of 100 ms and a simulated candidate of 95 ms. Apply the 8% threshold in Section 4 with identical errors in every five-minute interval over six hours.',
proof:'In the live test in Figure 17, mean TTFT fell 13% and the 90th percentile fell 27%. A separate model still showed 48% error during a burst after calibration.',
p:['Accurate estimate','Ranking reversal','Recalibrate'],v:[[0,0],[0,10],[12,10]],
fields:[['Current bias','ms',-15,15,1],['Candidate error','ms',-10,30,1]],
run([bias,extra]){let cur=100+bias,real=95+extra,pass=Math.abs(bias)<=8,sel=pass&&cur>95,regret=sel?Math.max(0,real-100):Math.max(0,100-real);
return {steps:[['Check accuracy','Current latency is 100 ms in the example and '+cur+' ms in simulation. Absolute percentage error is '+Math.abs(bias)+'%.'],['Compare estimates',!pass?'Error exceeds 8%. Pause recommendations and recalibrate.':sel?'The candidate is faster at 95 ms. Recommend a live test.':'The current estimate is equal or better. Keep it.'],['Reveal the outcome','Assume the candidate really takes '+real+' ms. The simulated comparison cannot see this number.'],['Evaluate',!pass?'Compare again after calibration.':'Following the recommendation costs '+regret+' ms relative to the best option.']],
bars:[['Current value',100],['Current model',cur],['Candidate model',95],['Candidate value',real]],unit:' ms',bad:!pass||regret>0,out:!pass?'The current policy fails the accuracy check.':regret?'The accuracy check passes but the chosen policy is slower.':'The recommendation reaches the best time in this example.',why:'Even with a perfect baseline, an omitted cost above 5 ms can reverse the ranking. Check the candidate in a limited live trial.'}}},
'RSI-Scale':{
name:'Does higher throughput solve more tasks?',
ref:'Apply Equation 1 to two arrival orders. Assume the same ratios on fresh validation orders and an initial score of 1. Correct answer counts are hypothetical.',
proof:'On the same gateway with 64 nodes, output rose from 12,437 to 18,170 tokens per second. Correct answers require a separate count.',
p:['Both improve','One order slows','Fewer correct answers'],v:[[104,109,81],[132,98,86],[115,110,68]],
fields:[['Order A rate','%',80,150,1],['Order B rate','%',80,150,1],['Timely correct','/100',40,100,1]],
run([a,b,q]){let m=Math.min(a,b),score=(m<100?m:Math.sqrt(a*b))/100,pass=m>=100&&score>1;return {steps:[['Replay orders','Assume enough runnable requests. The candidate reaches '+a+'% and '+b+'% of baseline token throughput.'],['Score',(m<100?'At least one order slows. Use the minimum.':'Neither order slows. Use the geometric mean.')+' The score is '+fmt(score,3)+'.'],['Promotion',pass?'The throughput test passes. The system still has to restore placement history and check behavior.':'An order regressed or the candidate failed to beat the initial score. Keep the current policy.'],['Quality check','Assume 80 timely correct answers for the current policy and '+q+' for the candidate. These counts do not affect the throughput score.']],
bars:[['Order A',a],['Order B',b],['Baseline',100]],unit:'%',bad:!pass||q<80,out:pass?(q<80?'Throughput rises, yet '+(80-q)+' fewer correct answers arrive on time.':'The candidate passes the throughput check on both orders.'):'The candidate fails the throughput test.',why:'To test whether more output solves more tasks, grade the same set of arrivals through completion, including rejected and late work.'}}},
'OasisKV':{
name:'Which setting is fastest above a minimum score?',
ref:'Use only the Qwen3-8B results on AIME24 in Figure 11 and Table 2. K counts past blocks kept per key-value head. The score averages 32 attempts. We do not interpolate between settings.',
proof:'Reducing K from 192 to 64 raises throughput by a factor of about 1.50 and lowers the average score by 5.00 points.',
p:['Low threshold','High threshold','None qualify'],v:[[71],[76],[77]],fields:[['Minimum avg@32','points',70,78,.1]],
run([q]){let z=[['Dense',1,76.04],['K=192',1.51,76.67],['K=128',1.86,75.52],['K=64',2.26,71.67]],all=z.filter(r=>r[2]>=q),c=all.at(-1);return {steps:z.map(([n,r,w])=>[n,'A score of '+w+(w>=q?' meets':' misses')+' the threshold. Throughput is '+r+'× the dense baseline.']),bars:z.map(r=>[r[0],r[1]]),unit:'×',bad:!c,out:c?c[0]+' is the fastest qualifying setting at '+c[1]+'× baseline throughput.':'All four settings miss the threshold.',why:'The threshold applies to a sample mean. It cannot guarantee accuracy on new problems.'}}},
'Tandem':{
name:'Which job runs first?',
ref:'This lab ranks two jobs on one server. The lecture also explains how the router selects a server when B is already waiting and A returns.',
proof:'In Figure 9, raising the premium weight from 1 to 4 while keeping the standard weight at 1 cut the longest premium job time by 13% and increased the longest standard job time by 21%.',
p:['Standard first','Premium first','Tie'],v:[[800,2,300],[400,2,300],[600,2,300]],fields:[['A uncached','tokens',0,1400,10],['A weight','',1,5,1],['B uncached','tokens',0,700,10]],
run([a,w,b]){return {steps:[['Premium A','The score is '+a+' ÷ '+w+' = '+fmt(a/w)+'.'],['Standard B','With weight 1, the score is '+b+'.'],['Threshold','A goes first when its uncached length is below '+w*b+' tokens.']],bars:[['A',a/w],['B',b]],bad:false,out:a/w===b?'The scores tie. B arrived first, so it runs first.':(a/w<b?'A':'B')+' has the lower score and runs first.',why:'The current batch and GPU load also affect when each job finishes.'}}}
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
 let b=document.createElement('button');b.id='exp';b.textContent='R14 follow-up';b.onclick=e=>{e.stopPropagation();panel('limits','Relay R14')};$('slide').append(b);let n=document.querySelector('.ref');n.style.width='970px';n.style.fontSize=fit(d.cite,958,16)+'px';return}
 if(L[d.key]){
 let b=document.createElement('button');b.id='exp';b.textContent='Change inputs';b.title='Press the X key to change inputs';b.onclick=e=>{e.stopPropagation();openLab(d.key)};$('slide').append(b);let n=document.querySelector('.ref');n.style.width='970px';n.style.fontSize=fit(d.cite,958,16)+'px';
 }}
let sequence=null;
function stopSequence(){
 clearTimeout(sequence);sequence=null;
 if($('replay'))$('replay').textContent='Replay steps';
 for(let el of document.querySelectorAll('#explain p,#labout,#labwhy'))el.style.visibility='visible'
}
$('pop').addEventListener('close',stopSequence);
function openLab(key=D[i].key){
 stop();stopSequence();if(!L[key]){
 $('pt').textContent='Change inputs · X key';$('details').innerHTML='<p>Choose a method, then adjust the inputs. Press X on a slide to open this panel. Findings from the paper appear below the worked example.</p><div class="links">'+Object.entries(L).map(([k,m])=>'<button data-lab="'+k+'"><b>'+E(k)+'</b><br>'+E(m.name)+'</button>').join('')+'</div>';
 for(let el of document.querySelectorAll('[data-lab]'))el.onclick=()=>openLab(el.dataset.lab);if(!$('pop').open)$('pop').showModal();$('pop').scrollTop=0;return}let m=L[key],f=m.fields;
 $('pt').textContent='Change inputs · X key';$('details').innerHTML='<small style="display:block;margin:0 0 8px">On any slide, press X to change inputs. Pick a case or move a slider to recalculate. Replay steps reveals the reasoning. Press Esc to return.</small><select aria-label="Method" id="method" style="background:transparent;padding:5px;font:inherit">'+Object.keys(L).map(k=>'<option '+(k===key?'selected':'')+'>'+k+'</option>').join('')+'</select><button id="replay" type="button">Replay steps</button><h2 style="font:700 25px Arial">'+m.name+'</h2><div class="presets">'+m.p.map((z,i)=>'<button data-case="'+i+'">'+z+'</button>').join('')+'</div><div class="labgrid"><div>'+f.map(([n,u,min,max,step],q)=>'<label for="f'+q+'">'+n+'<output id="o'+q+'"></output><input id="f'+q+'" min="'+min+'" max="'+max+'" step="'+step+'" type="range"></label>').join('')+'<div id="meters"></div></div><div class="labsteps" id="explain"></div></div><div id="labout" aria-live="polite"></div><p id="labwhy"></p><small>'+m.ref+'</small><p id="labproof"><b>Reported in the paper</b> &nbsp;'+m.proof+'</p>';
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
 $('replay').textContent='Show all steps';$('labwhy').style.visibility='hidden';
 steps.forEach(el=>{el.style.visibility='hidden';el.classList.remove('appear')});
 function progress(){let el=steps[p++];el.style.visibility='visible';el.classList.add('appear');if(p===steps.length){stopSequence();return}
 sequence=setTimeout(progress,Math.max(2800,el.innerText.length*48))}
 progress()};if(!$('pop').open)$('pop').showModal();$('pop').scrollTop=0
}
$('lab').onclick=()=>openLab();

