// Use the lesson’s original states and diagrams on a canvas without playback controls.
(()=>{
const area=document.createElement('div');area.id='walk';document.body.append(area);
const labels={context:'Setup',input:'Input',decision:'Decision',compute:'Calculation',limit:'Limitation',output:'Output',compare:'Comparison',map:'Layer map'};
const descriptions=[
'Follow the order lookup, the cache and the reply on one clock.',
'Minimize the GPU count while meeting the deadline for the entire job.',
'Compare two opening dates. Both sources must support the answer.',
'Reduce the input to later model calls without losing the information needed to fix the bug.',
'Replay a code repair. Determine when the next model call can use the test result.',
'Use a small part of a long computation to predict the next token.',
'Two programs share a queue. Both the service class and the remaining work matter.',
'Use copies of live requests to decide which router deserves a live trial.',
'Test new scheduling code before it can route a live request.',
'Publish a seminar notice on a website. The title and message change each week.',
'Three tools compete for two processor cores. Some of the time they wait for data.',
'Retrieve a number from a long report while limiting work on the GPU.',
'Choose a model for this step from the results of earlier attempts.',
'Model A reviews code. Model B may have to check the same code next.',
'Resume a conversation after the user moves. Choose both a model and a location.',
'Which outcomes can we infer from one log, and which alternatives must we actually run?',
'Count the effects of one routing choice on every user sharing the device.'
];
const paths={
16:['Capacity','Shortfall','Eviction','Group result','More space'],
17:['Call','Rate policy','Signals','Quality','Transfer'],
18:['Layer','Bottleneck','New design','Simulation','Transfer'],
19:['GPU data','Route','Schedule','Timing','Transfer'],
20:['Expert load','Execution plan','Throughput','Transfer'],
21:['Fault risk','Test selection','Incidents','Transfer'],
22:['Read','Pipeline','Line rate','Transfer'],
23:['Request','Card lookup','Reply rate','Transfer'],
24:['Gateways','Shared cores','Peak demand','Transfer'],
25:['Policy','Pipeline','Line rate','Transfer'],
26:['Speculate','Validate','Reuse','Transfer'],
27:['Features','New tasks','Test results','Transfer']
};
const table=(heads,rows,j)=>'<table><thead><tr>'+heads.map(x=>'<th>'+E(x)+'</th>').join('')+'</tr></thead><tbody>'+rows.map((row,k)=>'<tr class="'+(k===j?'now':k>j?'future':'')+'">'+row.map(x=>'<td>'+E(String(x))+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
function presets(c,n){
 const id=c.id,m=c.m;
 const build=(v,j)=>{
  const r=m.run(v),[a,b,d,e]=v;
  switch(id){
  case 0:return [[b+' s',d?'Yes':'No',e+' s',r.lost?'0.3 s':'0 s',fmt(r.finish)+' s',r.bad?'Late':'On time'],[fmt(r.ready)+' s ready + 1 s to reply = '+fmt(r.finish)+' s.','The amount is always $20 too high. The deadline stays at 7.1 seconds.']];
  case 1:{
   const valid=r.bars.map(([_,t],k)=>[t,[6,5,5,4][k],k]).filter(([t,g])=>t<=a&&g<=e).sort((x,y)=>x[1]-y[1]||x[0]-y[0]);
   const pick=valid[0],plans=['Both on GPU','CPU speech','CPU detection','Both on CPU'];
   return [[a+' s',b+' s',e,pick?plans[pick[2]]:'None',pick?pick[1]+' GPUs · '+pick[0]+' s':'Infeasible'],[r.out,j===1?'Speech on CPU takes 5 + 26 + 3 = 34 s overall. The all-GPU plan takes 20 + 3 = 23 s.':'Finish = max(20, detection + speech) + 3 seconds. CPU detection takes '+d+' s.']]}
  case 2:{
   const sc=[39,40,42-b],t=r.bars.map(z=>z[1]),h=[0,1,2].filter(k=>sc[k]>=a).sort((u,v)=>t[u]-t[v])[0];
   return [[42-b,d+' s',fmt(t[2])+' s',fmt(t[1])+' s',['Large · 109 s','Medium · 22.8 s','Early exit · 16 s'][h]],[r.steps[3][1],'Minimum score = '+a+'. The large model takes 109 s. Only the other two plans wait in the mid-size queue.']]}
  case 3:{
   const cost=r.bars[1][1],gain=r.bars[0][1]-cost;
   return [[a+'%',d,e?'Yes':'No',fmt(cost),gain<=0?'Keep log':d>=3?'Reuse original':e?'Hide only clue':'Use marker'],[r.out,'Possible saving = 4 × 200 = 800 tokens. Expected recovery cost = '+a+'% × 3,424 = '+fmt(cost)+' tokens.']]}
  case 4:{
   const end=4+r.bars[0][1],ret=4+d;
   return [[a+'%',fmt(ret)+' s',e?'Yes':'No',fmt(end)+' s',r.bad?'Evict A':'Keep A',fmt(ret+(r.bad?.3:0))+' s'],[r.steps[2][1],'Protection ends at 4 + 2 × 2 × max(0.3, '+fmt(1-a/100)+') = '+fmt(end)+' seconds.']]}
  case 5:{
   const values=[76.04,76.67,75.52,71.67],idx=values.findLastIndex(x=>x>=a);
   return [[a,values.filter(x=>x>=a).length,idx<0?'None':r.bars[idx][0],idx<0?'—':values[idx],idx<0?'—':r.bars[idx][1]+'×'],[r.out,'AIME24 · Qwen3-8B · Scores average 32 attempts. Speed is relative to dense attention.']]}
  case 6:return [[a,b,a/b,d,a/b===d?'B · earlier arrival':a/b<d?'A · premium':'B · standard'],[a/b===d?'With equal scores, B wins because it arrived first.':'Lower scores go first. '+(a/b<d?'A resumes ahead of B.':'B runs before A.'),'A score = '+a+' ÷ '+b+' = '+a/b+'. B score = '+d+' ÷ 1 = '+d+'.']]
  case 7:return [[100+a+' ms',Math.abs(a)+'%',95+b+' ms',Math.abs(a)>8?'Pause':b>5?'Reversal':'Correct choice'],[r.out,'The current router takes 100 ms. The new estimate is 95 ms. Its actual time is 95 + '+b+' = '+(95+b)+' ms.']]
  case 8:{
   const ok=Math.min(a,b)>=100,score=ok?Math.sqrt(a*b)/100:Math.min(a,b)/100;
   return [[a+'%',b+'%',fmt(score,3),ok?'Pass':'Fail',d+' / 100',d>80?'+'+(d-80):d-80],[r.out,(ok?'Score = √('+a/100+' × '+b/100+')':'Score = min('+a/100+', '+b/100+')')+' = '+fmt(score,3)+'. The current policy delivers 80 timely correct answers.']]}
  }
 };
 const heads=[['Lookup','Bob needs space','Protection','Rebuild','Finish','Result'],['Deadline','CPU speech','GPU limit','Plan','Outcome'],['Early score','Added wait','Early exit','Medium','Best valid plan'],['Re-fetch','Cached units','Only clue','Expected cost','Decision'],['KV used','Return','Pressure','Expiry','Action','Ready'],['Min. score','Eligible','Fastest','Score','Throughput'],['A missing','A weight','A score','B score','First'],['Current estimate','Error','New router, actual','Decision'],['Order A','Order B','Score','Rate test','Timely correct','Change']][id];
 const runs=m.v.map(build),[result,calc]=runs[n][1];
 return table(['Case',...heads],runs.map(([row],j)=>[m.p[j],...row]),n)+'<div class="decision">'+E(result)+'</div><div class="arithmetic">'+E(calc)+'</div>';
}

const route=(nodes,hot)=>'<div class="track">'+nodes.map((x,h)=>'<b class="'+(hot===h?'hot':'')+'">'+E(x)+'</b>').join('<i>→</i>')+'</div>';
const details={
 '0:9':'Read down a column to see which layers one method changes.',
 '0:10':'Read across a row to compare methods that use the same resource.',
 '2:6':'The paper uses a 0–1 scale. A loss of 0.05 equals 5 points on a 100-point scale.',
 '2:7':'Illustrative plan · Stop once both opening dates are known.',
 '2:9':'In the reference run the score penalty is zero. We will vary it in the next comparison.',
 '2:11':'Our teaching example requires a score of at least 39 out of 100.',
 '3:7':'The engine anticipates savings when it plans capacity. The cache is still physically unchanged.',
 '3:8':'A higher score favors eviction. Shared blocks still in use by another session stay in memory.',
 '4:11':'Prefix readiness is only one part of job time. The last row gives separate paper results.',
 '7:11':'A different model under bursty load · Skipped KV writes forced extra work.',
 '8:13':'Fixed comparison · Both runs reach 115% and 110% of baseline throughput on the two arrival orders.',
 '13:3':'Latency-aware scheduling · These times illustrate the decision.',
 '13:5':'The reported switch latency is from the Harvest experiment with fixed credits.',
 '16:5':'Our separate GPU measurement · Reading a block can slow down while the full task speeds up.',
 '16:6':'Our TraceBench simulation · Include every arrival when counting completions by the deadline.'
};
const references={'11:6':'Paper result + our proposed test','12:6':'Paper result + our proposed test','20:3':'Paper result + our proposed test','21:3':'Paper result + our proposed test','4:11':'Teaching example + paper simulation','2:12':'Paper result + our analysis','9:5':'Example + paper result','10:5':'Paper result','14:6':'Our example + paper scope'};
window.walkFrame=([page,id,key,h,len])=>{
 if(id===null){area.style.display='none';return}
 const c=lesson.chapters[id],isPreset=key.startsWith('p'),idx=+(isPreset?key.slice(1):key),tag=id+':'+idx;
 const s=c.scenes[idx],position=idx+1,total=isPreset?c.m.p.length:c.scenes.length;
 let name=isPreset?c.m.p[idx]:s.name,lead=isPreset?(id===8?'New cases · Compare the throughput test with the number of timely correct answers.':id===0?'The same $120 invoice and $100 purchase order, with a 7.1-second deadline.':c.m.name):details[tag]||descriptions[id]||c.title;
 const origin=isPreset?(id===5?'Our comparison · Paper data':'Our worked examples'):references[tag]||evidenceTag(c,s);
 const kind=isPreset?'Case comparison':labels[s.kind]||'Walkthrough';
 const indicator=(isPreset?'Case ':'Step ')+pad(position)+' / '+pad(total);
 const html='<div class="rim"><span class="wk">'+E(c.key)+'</span><span>'+E(origin)+'</span><span class="num">Slide '+pad(page)+' / 63</span></div><h2>'+E(name)+'</h2><div class="lead">'+E(lead)+'</div>';
 let center='';
 if(isPreset)center=presets(c,idx);
 else if(s.kind==='map')center=mapView(idx-9);
 else if(id===0&&idx===0)center='<div class="heroW">'+motion(c.key,0,c.v,c.r,c.stages)+'<div class="tip">Can the server keep Alice’s work while someone else uses the GPU?</div></div>';
 else{
  const vals=structuredClone(s.vars);
  if(tag==='4:0')vals[2][1]='When the cached prefix is ready';
  if(tag==='2:6')vals[0][1]='At most 0.05 on the 0–1 scale';
  if(tag==='8:11')vals[3][1]='+1 task';
  if(tag==='3:8')vals[1][1]='(1,944 × 1 + 200 × 8) ÷ 2,800 ≈ 1.266';
  const focus=len>1&&h===0?0:(len>1&&h<len-1?Math.floor(vals.length/2):vals.length-1);
  if(s.kind==='context'){
   center='<div class="face">'+vals.map(([label,x],k)=>'<div class="'+(k===focus?'focus':'')+'"><i>'+pad(k+1)+'</i><b>'+E(label)+'</b><span>'+E(x)+'</span></div>').join('')+'</div>'
  }else{
   let graph;
   if(tag==='3:8')graph=route(['Ignore shared KV','Count private KV','Score A and B','Evict A'],3);
   else if(tag==='2:9')graph=route(['Read A','Stop early','Miss B','Check the score'],2);
   else if(tag==='2:12')graph=route(['Model only','Full plan','Compare the means','Inspect each task'],3);
   else if(tag==='4:9')graph=route(['Past estimate','Observed duration','Weighted mean','New estimate'],2);
   else if(tag==='4:11')graph=route(['Prefix ready','Queue delay','Generate answer','Job finishes'],3);
   else if(tag==='5:10')graph=route(['Need 20%','Replace up to 5%','Short by at least 15 points'],2);
   else if(tag==='6:10')graph=route(['Raise weight','Serve premium first','Measure both groups'],2);
   else if(tag==='16:5')graph=route(['336 MiB read','Competing write','Overlap computation','Total elapsed'],h?3:1);
   else if(tag==='16:6')graph=route(['5,000 arrivals','Admission','Wait on return','Timely jobs'],h?3:0);
   else if(paths[id])graph=route(paths[id],idx);
   else graph=motion(c.key,idx,c.v,c.r,c.stages);
   center='<div class="plot">'+graph+'</div><div class="ledger">'+vals.map(([label,x],k)=>'<div class="'+(k===focus?'focus'+(s.kind==='limit'?' alert':''):'')+'"><b>'+E(label)+'</b><span>'+E(x)+'</span></div>').join('')+'</div>'
  }
 }
 const note=id===16?'Our unpublished work':id===0||id===15?'Seminar analysis':isPreset?'Calculated from the displayed inputs':c.key+'   ·   '+kind;
 area.style.display='block';
 area.innerHTML=html+'<div class="middle">'+center+'</div><div class="footer"><b>'+E(note)+'</b><i><span style="width:'+(position/total*100)+'%"></span></i>'+indicator+'</div>';
 if(s.kind==='map'&&!isPreset){
  const rows=area.querySelectorAll('tr'),col=[...rows[0].cells].findIndex(td=>td.textContent==='CARTA');
  rows.forEach(tr=>[...tr.cells].forEach((td,i)=>td.classList.toggle('noted',idx===9?i===col:/KV/.test(tr.cells[0].textContent))))
 }
 for(const t of area.querySelectorAll('.lead,h2,.ledger span,.face span,.arithmetic,.decision')){
  let fs=parseFloat(getComputedStyle(t).fontSize);
  while(fs>17&&t.scrollWidth>t.clientWidth+1)t.style.fontSize=(fs-=.5)+'px'
 }
 if(area.querySelector('table')?.offsetWidth>1161)area.querySelectorAll('td,th').forEach(t=>t.style.fontSize='18px');
 const issues=[...area.querySelectorAll('.ledger span,.lead,h2,.face span,td,th,table,.track,.middle,.heroW,.plot svg')].filter(t=>t.getBoundingClientRect().right>1238||t.getBoundingClientRect().bottom>603||t.scrollWidth>t.clientWidth+3);
 if(issues.length)throw Error(id+'/'+key+' geometry '+issues.map(t=>t.tagName+' '+t.className+' '+[t.clientWidth,t.scrollWidth,t.getBoundingClientRect().bottom]));
};
})();
