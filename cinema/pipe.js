// One visual state for the MP4 and the interactive copy. Text is escaped before rendering.
(()=>{
const root=document.createElement('div');root.id='pipeline';root.style.display='none';document.body.append(root);
const escape=t=>String(t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const phases=['Log','Diagnose','Propose','Edit','Replay','Validate','Deploy','Observe','Repeat'];
const routes={
0:['Slow request|Cause|Change the rule|Check the next log'],
1:['Three GPUs|Video: 90%|Math: 75%|Filter placements','12 calls/s|1 large: 6|2 large: 12|Cost 6','1 large + 2 small|Video: 4 large|Math: 2 large + 6 small|Cost 5','Publish plan|Route by fraction|Watch the queue|Replan'],
2:[
'20 training tasks|Museum X · 1965|Museum Y · 1960|Reference Y',
'Question 07|Answer only|Returns X|Wrong · 0 / 1',
'20 logs|6 comparison errors|2 single-fact errors|Look for missing dates',
'Trace + reference|Teacher proposes|Both dates required|Composer revises',
'W0 · answer|W1 · one query|W2 · two queries|Look up X and Y',
'Question 07|X · 1965|Y · 1960|Y came first',
'Select a parent|W2 · 16/20|Add review|W3 · 15/20',
'Run 3 times|W1 · 48/60|W2 · 51/60|Keep W2',
'Busy service|Quality 85%|Allow 5 points|Floor 80%',
'Target ≥ 16/20|14/20 · 12 s|16/20 · 18 s|Move Answer only',
'W2 template|Evidence rule|Model skill|Load rule',
'New question|Large queue · 8|Medium queue · 0|Build a fresh plan',
'Decompose · L|Search · L|Evidence ready|Answer · M',
'Find A and B|A · 1978|B · 1983|A by five years',
'600 requests|Plan · 2.3 s|Total mean · 34 s|p95 · 128 s',
'New load|Large queue · 0|Medium queue · 12|Reconsider placement'],
3:['145 visible|Fit predictor|30 masked|Check held-out runs','Log history|10.0% · mask|23.5% · keep|Threshold 23.4%','2,400 tokens|4 units|2,200 tokens|3 units','42 free|Protect 12|30 remain|Admit session 5'],
4:[
'Two developers|A · parser|B · typo|Two final reports',
'B · 1 + 5 s|A · 5 + 1 s|Both ready at 6 s|Choose an order',
'Prior service|B · 1 s|A · 4 s|B before A',
'30 coding jobs|Fixed resources|Choose the seed|Minimize mean time',
'3 best + 2 diverse|Live state only|Write an edit|Test in replay',
'Policy pool|Model edits code|Evaluate diff|Update pool',
'Prior service|Context cost|Cache credit|Lowest score first',
'Protected prefix|A · 600|B · 1,060|A before B',
'Ready requests|Batch + cache|Predict GPU time|Next event',
'Ready · 6 s|A · 0.3 s|B · 1 s|Finish · 7.3 s',
'Completion times|Old · 6.65 s|New · 6.30 s|Keep in search',
'Hardware pairs|Starting rules|Search · simulation|2.8% lower mean',
'Available slot|Call priority()|Scores 600 / 1,060|A enters first',
'Matched pools|Test both rules|Check mean + p99|Approve or stop',
'Long output|B first · 7.5 s|A first · 8.0 s|Keep the old rule',
'Save failure|Cap credit at 1,000|B leads again|Retest both cases'],
7:[
'Contract R|Input · 1,000 ms|Token · 1,088 ms|Wait · 88 ms',
'Prompt ready|A · 50 + 25 ms|B · 0 + 50 ms|B finishes first',
'Existing router|Tune weights|Best setting|Try rewriting code',
'Old queue|Add recent sends|Run the edit|Compare latency',
'Base score|Subtract time|Subtract queue cost|Sample a server',
'Request R|A · 80 → 36|B · 60 → 44|Draw B · 256/257',
'Offline profiles|CPU event queue|Update cache|Predict TTFT',
'Start together|Transfer · 12 ms|Compute · 20 ms|Join + 5 = 25 ms',
'Same arrivals|Live baseline|Two simulations|Test accuracy first',
'72 windows|Error ≤ 8%?|Candidate faster?|Recommend',
'Two paths|A · weights go live|B · code held back|Measure A only',
'Check baseline|A · live −13%|B · simulated −8%|Separate studies',
'Failed saves|More computation|Longer queue|Check model again'],
8:[
'One slot left|L · 8,000 tokens|S · 1,000 tokens|R2 at 90%',
'2,000 positions|L evicts 6,000|S evicts 0|Compare orders',
'Current rule|Observed pressure|Edit admission|Isolate code',
'Waiting L, S|V0 · take L|V1 · take S|Check low pressure',
'Cache pressure|High · shortest|Low · longest|90% → S',
'Finish earlier|8 s → 6 s|Test · 3 s|Return 11 s → 9 s',
'Two orders|Check every call|Check backlog|Reject invalid run',
'Two order ratios|V1 · 0.980|V2 · 1.065|V2 advances',
'Freeze edits|Unseen C, D|1.065 > 1.030|Runtime checks',
'Session on R2|V2 suggests R1|Replay actual R2|State matches reality',
'V0 active|Router A ready|Wait for B|Switch to V2',
'Active call|Finish on R2|Stay for one turn|Resume routing',
'V2 stalls|Detect timeout|Restore V0|Keep sessions',
'8 nodes|Detect + recover|155.7 ms|No lost replies',
'64 nodes|Frozen · 12,437|Live · 18,170|+46.1% tokens/s',
'Live log|Adjust limits|Propose a patch|Promote or keep',
'20 openings|20 short jobs|L still waiting|Test a wait limit'],
14:['Model mismatch|Transfer · 200 ms|Rebuild · 180 ms|Verify quality'],
15:['Plan per request|Replay only|Tuned canary|Live code switch','Change model|Rerun tools|Test a small pool|Count every user'],
19:['x / y / z|Send once|Forward once|All have x, y, z'],
22:['70 bytes|1–32 · start|33–64|65–70 · end'],
23:['Write order 7|Queue read 7|Read 8 proceeds|7 is shipped'],
25:['New flow|Find policy|Cache action|Apply on next hit'],
26:['Price 1,980|Existing · 1,996|First · 1,980|Check the guard']
};
const split={1:[0],2:[0,2,5,9,11,13,15],4:[0,2,7,10,14],7:[1,5,7,10,11],8:[0,1,3,4,7,14],14:[0],26:[0]};
const schedules={
'4:loop9':[['PLAS',[[0,1,'B'],[1,.3,'A']]],['Candidate',[[0,.3,'A'],[.3,1,'B']]],1.3,6],
'4:loop14':[['PLAS',[[0,1,'B'],[1,2,'A']]],['Candidate',[[0,2,'A'],[2,1,'B']]],3,6],
'7:loop7':[['Transfer',[[0,12,'12 ms']]],['Compute',[[0,20,'20 ms'],[20,5,'5 ms']]],25,0],
'8:loop5':[['V0',[[0,8,'Call · 8'],[8,3,'Tool · 3']]],['V2',[[0,6,'Call · 6'],[6,3,'Tool · 3']]],11,0]};
const teal='#17605a',red='#96354a',dark='#393b37';
function tx(x,y,v,c=dark,sz=21,heavy=0,align='middle'){
 return '<text x="'+x+'" y="'+y+'" font-size="'+sz+'" font-weight="'+(heavy?'bold':'normal')+'" text-anchor="'+align+'" fill="'+c+'">'+escape(v)+'</text>'
}
function chart(key,id,n,h,len){
 let s='',ticks=[],pos=0;
 if(schedules[key]){
  let [r1,r2,max,origin]=schedules[key],unit=key[0]==='7'?'ms':'s';
  for(const [k,[label,bars]] of [r1,r2].entries()){
   const y=6+k*57;
   s+=tx(145,y+28,label,teal,22,1,'end');
   s+='<path d="M170 '+(y+40)+'h880" stroke="#9c988b"/>';
   for(let i=0;i<bars.length;i++){
    let [start,dur,name]=bars[i],x=170+880*start/max,w=880*dur/max;
    const c=name==='A'||name.startsWith('Call')||name==='20 ms'?teal:red;
    const lit=k===0||h>0;
    s+='<rect x="'+x+'" y="'+y+'" width="'+(w-2)+'" height="39" fill="'+(lit?c:'#deddd5')+'"/>'+tx(x+w/2,y+27,lit?name:'', 'white',22,1)
   }
   let last=bars.at(-1);s+=tx(1100,y+28,h||!k?Number((origin+last[0]+last[1]).toFixed(1))+' '+unit:'',dark,21,1);
  }
  ticks=[[170,53],[1050,53],[1050,110]];pos=h?2:1;
 }else{
  const words=routes[id][n].split('|'),fork=split[id]?.includes(n);
  const edges=fork?[[0,1],[0,2],[1,3],[2,3]]:[[0,1],[1,2],[2,3]];
  const loc=fork?[[154,58],[585,28],[585,88],[1018,58]]:[[133,58],[435,58],[737,58],[1039,58]];
  const width=fork?300:260;
  pos=Math.max(1,Math.round(3*(h+1)/len));if(h===0&&fork)pos=1;
  for(const [a,b] of edges){
   let [x,y]=loc[a],[u,v]=loc[b];x+=width/2;u-=width/2;
   let col=b<=pos?teal:'#b8b4ac';
   s+='<path d="M'+x+' '+y+' L'+(u-5)+' '+v+'" stroke="'+col+'" stroke-width="2.5"/><path d="M'+(u-10)+' '+(v-5)+'l9 5 -9 5z" fill="'+col+'"/>';
  }
  words.forEach((word,i)=>{
   const [x,y]=loc[i],sel=i===pos,done=i<pos;
   const fg=sel?'white':done?teal:'#787971',bg=sel?teal:done?'#e0ece6':'#f0eee8';
   s+='<g class="pGraphItem"><rect x="'+(x-width/2)+'" y="'+(y-24)+'" width="'+width+'" height="48" fill="'+bg+'"/>'+tx(x,y+7,word,fg,Math.min(22,Math.floor((width-14)/(.59*word.length))),1)+'</g>';
   ticks.push([x,y+30]);
  });
 }
 return '<svg viewBox="0 0 1172 124" data-ticks="'+JSON.stringify(ticks)+'" data-stop="'+pos+'">'+s+'</svg>'
}
window.flowFrame=(id,scene,h=0)=>{
 if(id===null){root.style.display='none';return}
 const key=id+':'+scene,p=window.policyPanels[key];
 const book=scene==='cite',n=p.num-1,k=p.phase,len=p.say.length;
 root.style.display='block';
 const head='<div class="pHead"><strong>'+escape(p.name)+'</strong><span class="'+(p.source?.includes('Proposed')?'proposed':'')+'">'+escape(book?'Original paper':p.source)+'</span><small>'+(book?'Source':p.num+' / '+p.count)+'</small></div>';
 const foot=(l,r)=>'<div class="pFoot"><span>'+escape(l)+'</span><span>'+escape(r)+'</span></div>';
 if(book){
  root.innerHTML=head+'<div class="pBook"><div class="pBookTitle">'+escape(p.title)+'</div><div class="pBy">'+escape(p.by)+'</div></div><div class="pQuestion"><b>Question</b>'+escape(p.say[0][1])+'</div>'+foot('MSRA 26   /   Agentic AI serving',p.url.includes('doi.org')?p.url.split('https://')[1]:'Full reference and paper link in the source index');
  return {book:true}
 }
 const a=Math.ceil(h*p.rows.length/len), b=Math.ceil((h+1)*p.rows.length/len);
 const rail=k<0?'<div class="pRail plain">'+(id===0||id===15?'Reading the evidence across studies':'Worked example   /   Input, decision and outcome')+'</div>':'<div class="pRail">'+phases.map((x,i)=>'<div class="'+(i===k?'active':i<k?'done':'')+'">'+(i+1)+' '+x+'</div>').join('')+'</div>';
 root.innerHTML=head+rail+'<div class="pName">'+escape(p.title)+'</div><div class="pDrawing">'+chart(key,id,n,h,len)+'</div><section class="pGrid">'+p.rows.map(([u,v],i)=>'<div class="pRow '+(i>=b?'later':i>=a?'hot':'')+'"><em>'+String(i+1).padStart(2,'0')+'</em><strong>'+escape(u)+'</strong><span class="pVal">'+escape(v)+'</span></div>').join('')+'</section>'+foot(p.ref,k<0?'MSRA 26   /   Agentic AI serving':'Policy walkthrough   /   '+phases[k]);
 root.querySelectorAll('.pVal,.pName,.pRow strong').forEach(el=>{
  let sz=parseFloat(getComputedStyle(el).fontSize);
  while(el.scrollWidth>el.clientWidth+1&&sz>18)el.style.fontSize=(--sz)+'px';
 });
 let svg=root.querySelector('svg'),box=root.getBoundingClientRect(),r=root.querySelector('.pRow.hot').getBoundingClientRect(),last=Array.from(root.querySelectorAll('.pRow.hot')).at(-1).getBoundingClientRect();
 return {ticks:JSON.parse(svg.dataset.ticks),stop:+svg.dataset.stop,offset:svg.getBoundingClientRect().top-box.top,top:r.top-box.top,bottom:last.bottom-box.top};
};
})();
