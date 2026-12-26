const S=study.service;
const sloname={'sync':'Agent turn · 900 s','harness':'Agent turn · 3,600 s','async':'Agent turn · 8 hours',gitlab:'Call · under 30 s',fast:'Call · under 2.5 s',tol:'Call · under 10 s',xd:'First token <2 s + ≤35 ms/token',q1:'First token ≤6 s + ≤50 ms/token',q2:'Call · within 600 s',q3:'Call · within 1,800 s',batch:'Whole block · 24 hours'};
const titleOf=k=>({'FI changes':'FreeInference · 65 switches','FI all':'FreeInference · all available blocks','FI disjoint':'FreeInference · 27 disjoint periods',conversation:'Mooncake · Conversation',toolagent:'Mooncake · ToolAgent',burst:'BurstGPT'}[k]||pretty(k));
const thresholdLinks=()=>'<div class="fsFooter">'+link(url('slo'),'Methods and source register')+link(url('slo/results.csv',true),'All fixed-load pairs')+link('https://arxiv.org/pdf/2612.40527v1','RSI-Scale')+link('https://runbooks.gitlab.com/ai-gateway/code-suggestions/','GitLab Duo')+link('https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html','AWS limits')+link('https://arxiv.org/html/2508.02520v6','xDeepServe')+'</div>';
const sign=(v,d=2)=>(v>0?'+':'')+num(v,d)+'%';
const tone=v=>'<span class="'+(v<0?'fsBad':'fsGood')+'">'+sign(v,3)+'</span>';
const table=(titles,rows)=>'<div class="soTable"><table><thead><tr>'+titles.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const nb=(s,v)=>'<div><strong>'+s+'</strong>'+v+'</div>';
let cl='observed',win='FI changes',tm='recorded',test='sync',service='fi',mode='sync',score=90,clockType='observed_clock',period='turn_900s',who='account';
const ulist=(list,fn)=>[...new Set(list)].map(k=>[k,fn(k)]);
function fixedSlo(){
 let g=S.summary.filter(r=>r.trace===win&&r.timing===tm);
 if(!g.some(r=>r.clock===cl))cl='model';
 const clock=pick('Clock','Call times',ulist(g.map(r=>r.clock),k=>({observed:'Recorded durations',model:'Token model · 2 workers',wide:'Token model · 4 workers',fast:'Faster token model'})[k]),cl);
 g=g.filter(r=>r.clock===cl);
 if(!g.some(r=>r.target===test))test=g[0].target;
 const v=g.find(r=>r.target===test);
 const changes=v.raw.changes,before=v.hits,unit=['sync','harness','async'].includes(test)?'turns':test==='batch'?'blocks':'calls';
 const opts=pick('Data','Workload',ulist(S.summary.map(r=>r.trace),titleOf),win)+clock+pick('Arrival','Starts',[['recorded','Recorded gaps'],['simultaneous','Together']],tm)+pick('Target','Test',g.map(r=>[r.target,sloname[r.target]]),test);
 const row=(label,r)=>[label,n(r.changes),n(r.hits),percent(r.hits,v.n),n(r.lost)+' / '+n(r.saved),num(r.tps,3),tone(r.gain)];
 let findings= v.raw.hits<before? 'The promoted policies fail the original on-time rate.':v.raw.hits===before?'The on-time count matches exactly.':'More finish on time, so the original rate is preserved or exceeded.';
 let q=S.diagnosis.at_recorded_gaps;
 let control=(cl==='observed'&&tm==='recorded')?'<h3>Where does the wait move?</h3>'+table(['Rule','First wait','Later waits','By 900 s'],[['Seed',q.seed],['Updated',q.winner],['Restore order',q.restore_order],['Restore limit',q.restore_limit],['Restore route',q.restore_route]].map(([lab,z])=>[lab,num(z.start,1)+' s',num(z.more,1)+' s',n(z.turn900)]))+'<p class="fsSmall">Each control reverts one decision. The concurrency limit explains most of the shift. Times are mean extra waits per turn.</p>':
 '<h3>How to interpret the test</h3><p>'+ (['burst','toolagent','conversation'].includes(win)?'Independent requests, with no tool gaps or shared prefixes. The two Mooncake files can overlap.':'Each turn includes tool gaps and all model calls. Each new call is timed from its release. One turn may have many votes in a call-level test.')+'</p><p>Every block drains completely. Timing includes idle gaps inside blocks. The engine starts empty at the next block. Both arms use the same tokens and resources.</p>';
 return head('How many outputs survive the same deadline?','We replay the original rule and its selected replacement at the same arrival times. Select the event that must finish on time.')+
 '<div class="fsTools fsFlex">'+opts+'</div><div class="soLead">'+n(v.blocks)+' test blocks · '+n(v.n)+' '+unit+' · '+changes+' policy changes. '+findings+'</div>'+
 table(['Policy','Changes','In time','Share','Lost / saved','Tokens/s','Change'],[['Seed',0,n(before),percent(before,v.n),'—',num(v.base,3),'—'],row('Promoted',v.raw),row('Check earlier share',v.gate),row('Match earlier share',v.lock),row('Oracle · exact count',v.exact),row('Oracle · no decline',v.floor),row('Oracle · unrestricted',v.unconstrained)])+
 '<div class="fsPanel"><div><h3>What could we know in advance?</h3><p>The seed is the starting policy. The next two checks keep an update only when it matches or beats the earlier count, or matches it exactly. Neither check sees the later outcomes.</p><p>The oracle sees the test results and chooses one of the two rules per block. Its gain is a ceiling for this menu. A tie can hide newly late '+unit+'.</p><p class="fsSmall">'+(cl==='observed'?'Fixed gateway times include any upstream wait. We add two simulated worker queues.':'The token model computes service time from lengths. Its clock is an assumption.')+' These thresholds come from other services. No customer contract is available.</p></div><div>'+control+'</div></div>'+
 '<div class="fsFlex">'+button('capacity','Match by changing load')+button('accounts','Follow the same accounts')+button('gpucheck','Inspect timed calls')+'</div>'+thresholdLinks();
}
function fronts(series,goal,best){
 const pts=series.flat(),max=Math.max(...pts.map(r=>r[0]))*1.04||1;
 const x=t=>51+t/max*554,y=h=>231-h*196;
 const line=(x1,y1,x2,y2,c,w=1,d='')=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+d+'"/>';
 const label=(x,y,s,a='start')=>'<text x="'+x+'" y="'+y+'" font-size="13" fill="#434c48" text-anchor="'+a+'">'+s+'</text>';
 let svg='<svg viewBox="0 0 632 280" role="img" aria-label="Observed replay points, throughput on the horizontal axis and timely share on the vertical axis" style="width:100%;max-height:330px"><title>Each dot is a tested arrival spacing</title>';
 [0,.25,.5,.75,1].forEach(h=>svg+=line(51,y(h),605,y(h),'#d4d1c7')+label(45,y(h)+4,h*100+'%','end'));
 [0,.25,.5,.75,1].forEach(f=>svg+=label(x(f*max),250,num(f*max,1),'middle'));
 svg+=label(325,275,'Useful output tokens per second','middle')+label(51,14,'Share on time');
 series.forEach((s,i)=>{let col=i?'#ab3a4b':'#245d89';svg+='<g class="soPoints">'+s.map(([t,h])=>'<circle cx="'+x(t)+'" cy="'+y(h)+'" r="2.25" fill="'+col+'" opacity=".65"><title>'+num(t,3)+' tokens/s · '+percent(h,1)+'</title></circle>').join('')+'</g>';});
 svg+=line(51,y(goal),605,y(goal),'#193e36',1.7,'6 4');
 best.forEach((z,i)=>{if(!z)return;let col=i?'#ab3a4b':'#245d89';svg+=line(x(z.rate),y(goal),x(z.rate),231,col,1.8,'4 4')+'<circle cx="'+x(z.rate)+'" cy="'+y(goal)+'" r="'+(i?4:7)+'" stroke="'+col+'" stroke-width="3" fill="white"/>'});
 return svg+'</svg>';
}
let scopeRule='sync',scopeGoal=90;
function scopeTest(){
 const cfg=[['all','All 132 blocks'],['updates','65 with an update'],['isolated','27 non-overlapping updates']];
 const grids=[218,434,866,1730];
 const criterion=k=>k==='gitlab'?'calls':'turns';
 const at=(which,res,goal)=>S.populations[which][res].rows.find(r=>r.goal===goal/100&&r.target===scopeRule);
 const high=at('all',1730,scopeGoal);
 const gain=r=>r.matched_pct!=null?tone(r.matched_pct):'—';
 const pcut=r=>r.grid_maxima.every(Boolean)?tone(100*(r.grid_maxima[1][0]/r.grid_maxima[0][0]-1)):'—';
 const rows=cfg.map(([key,label])=>{
   const v=at(key,1730,scopeGoal);
   return [label,n(S.populations[key][1730][criterion(scopeRule)]),...grids.map(i=>gain(at(key,i,scopeGoal))),pcut(v)];
 });
 const points=cfg.map(([key,label])=>{
   const v=at(key,1730,scopeGoal);
   const arm=z=>!z?'—':num(z.rate,3)+' tok/s<br><small>'+num(100*z.weight_low,1)+'% at ×'+num(z.low_gap,3)+'<br>'+num(100*(1-z.weight_low),1)+'% at ×'+num(z.high_gap,3)+'</small>';
   return [label,arm(v.seed),arm(v.winner),gain(v)]
 });
 const opts=pick('ScopeEvent','Deadline',['sync','gitlab','harness'].map(k=>[k,sloname[k]]),scopeRule)+pick('ScopeGoal','On-time share',[80,85,89,89.5,90,90.5,91,95,99].map(x=>[x,x+'%']),scopeGoal);
 const equal=cfg.map(([key,label])=>{
   const z=at(key,1730,scopeGoal),v=z.integer;
   return [label,v?n(v.count)+' / '+n(v.n):'—',v?num(v.seed[0],3)+' at ×'+num(v.seed[1],3):'—',v?num(v.winner[0],3)+' at ×'+num(v.winner[1],3):'—',v?tone(v.gain):'—',z.jitter==null?'—':tone(z.jitter)];
 });
 const around=(scopeRule==='sync'&&scopeGoal===90);
 const c=cfg.map(([key,label])=>{let z=S.populations[key][1730].fixed;return [label,n(z['seed_'+scopeRule]),n(z['winner_'+scopeRule]),n(z['winner_'+scopeRule]-z['seed_'+scopeRule]),tone(100*(z.seed_seconds/z.winner_seconds-1))]});
 return head('Does the result hold across the full workload?', 'We rerun FreeInference on two workers with fixed gateway times. Each block replays 32 agent turns starting after its calibration period. Changes were selected before this test.')+
 '<div class="fsFlex fsTools">'+opts+'</div><div class="soLead">'+
 (high.matched_pct!=null?'At exactly '+scopeGoal+'% expected attainment across all 132 blocks, the finest grid gives '+gain(high)+'.':'The full workload cannot match this exact share on the tested loads.')+
 ' The updated schedule retains the starting policy in 67 blocks. Those blocks still contribute time and on-time completions.</div>'+
 '<h3>Matched throughput change as the grid gets finer</h3>'+table(['Blocks','Count of '+criterion(scopeRule),'218 loads','434','866','1,730','Single-load floor¹'],rows)+
 '<p class="fsSmall">The first four estimates mix two tested load levels per policy to reach the exact expected share. Each finer grid halves the log spacing. ¹The last column takes one load per policy at or above the target on the finest grid. A dash means no qualifying comparison exists.</p>'+
 '<h3>Can both policies finish exactly the same number on time?</h3>'+table(['Blocks','Same count','Seed tok/s','Updated tok/s','Rate change','Gap variation²'],equal)+
 '<p class="fsSmall">Use the smallest shared integer count at or above the target on the finest grid. Each policy gets its fastest single load with that count. ²The last column is a separate sensitivity test. Mix loads to match the target in expectation while varying each nonzero gap by roughly ±5% over 29 equally weighted log-spaced factors.</p>'+
 '<div class="fsPanel"><div><h3>What each policy can sustain</h3>'+table(['1,730 loads','Seed','Updated','Change'],points)+
 '<p class="fsSmall">A gap of ×1 keeps the recorded starts. ×2 doubles the gap between successive turns. The fractions are weights on full-workload repeats.</p></div>'+
 '<div><h3>Keep the original arrivals instead</h3>'+table(['On time','Seed','Updated','Net','Rate change'],c)+
 '<p>Adding the 67 unchanged blocks cannot alter the net count at identical arrivals. It can change which arrival gaps achieve the same aggregate target. '+(around?'Try 89.5% and 90.5% to see how quickly the comparison moves.':'')+'</p>'+
 '<p class="fsSmall">The 27 blocks come from the 65 changes. They have non-overlapping periods. The other two groups may reuse some turns. These rows describe different subsets of the same trace.</p></div></div>'+
 '<div class="fsFlex">'+button('capacity','Inspect the original curves')+button('live','GPU load test')+'</div><div class="fsFooter">'+link(url('slo/populations.py',true),'Population check')+link(url('slo/populations.json',true),'All estimates')+'</div>';
}

function matched(){
 const fi=service==='fi',a=fi?null:S.curves.find(g=>g.trace===service);
 const targets=fi?['sync','gitlab','harness','async']:['xd','gitlab'];
 if(!targets.includes(mode))mode=targets[0];
 const levels=fi?[80,85,90,95,99]:[90,95,99];
 if(!levels.includes(score))score=90;
 const q=score/100,v=(fi?S.fi_capacity.filter(x=>x.clock==='observed'):S.diagnosis.external.filter(x=>x.trace===service)).find(x=>x.goal===q&&x.target===mode);
 const grid=fi?S.grid.filter(x=>x.clock==='observed'):a.curve;
 const target=fi?null:a.targets[mode],bound=fi?null:target.thresholds.find(d=>d.floor===score);
 const unit=fi&&mode!=='gitlab'?'turns':'calls';
 const n0=fi?grid[0][unit]:a.n;
 const values=fi?['seed','winner'].map(k=>grid.map(z=>[z[k+'_tokens']/z[k+'_seconds'],z[k+'_'+mode]/n0])):['old','new'].map(k=>grid.map(z=>[z[k+'_tps'],z[mode][k]/a.n]));
 const best=fi?v.grid_maxima:[bound.old,bound.new].map(x=>x&&[x.tps,x.pct/100,x.gap]);
 const opts=pick('Src','Workload',[['fi','FreeInference'],['burst','BurstGPT'],['conversation','Mooncake · Conversation'],['toolagent','Mooncake · ToolAgent']],service)+pick('Event','Deadline',targets.map(k=>[k,sloname[k]]),mode)+pick('Goal','Required share',levels.map(k=>[k,k+'%']),score);
 let f=best[0]&&best[1]?100*(best[1][0]/best[0][0]-1):null;
 let why=f==null?'No pair of tested loads reaches this floor.': 'At least '+score+'% on time at a single tested load per policy gives '+sign(f,3)+'.';
 let body=v.matched_pct!=null?'At exactly '+score+'% expected attainment, throughput changes by <b>'+sign(v.matched_pct,3)+'</b>.':f==null?'Infeasible on the tested grid.':'At least one policy stays above this share at all tested loads. An exact match is unavailable.';
 let cross='';
 if(fi && v.seed && v.winner){
   const secondary=mode==='gitlab'?'sync':'gitlab',total=grid[0][secondary==='gitlab'?'calls':'turns'];
   const other=(z,k)=>[z.low_gap,z.high_gap].reduce((sum,x,j)=>sum+grid.find(row=>row.gap===x)[k+'_'+secondary]*(j?1-z.weight_low:z.weight_low),0)/total;
   cross='<p><b>At these same two operating points</b>, the share meeting '+(secondary==='gitlab'?'the 30-second call threshold':'the 900-second turn limit')+' moves from '+num(100*other(v.seed,'seed'))+'% to '+num(100*other(v.winner,'winner'))+'%.</p>';
 }
 const basis=v.seed&&v.winner?'<p class="fsSmall">Seed uses '+num(100*v.seed.weight_low,1)+'% of runs at ×'+num(v.seed.low_gap,3)+' gaps and the rest at ×'+num(v.seed.high_gap,3)+'. Updated uses '+num(100*v.winner.weight_low,1)+'% at ×'+num(v.winner.low_gap,3)+' and the rest at ×'+num(v.winner.high_gap,3)+'.</p>':'';
 return head('Throughput at a matched on-time share','Each dot replays the same work with a different gap between arrivals. Both schedules process all outputs. The line marks your target.')+
 '<div class="fsFlex fsTools">'+opts+'</div><div class="soLead">'+body+' '+why+(fi?' <b>65 policy updates only.</b> '+button('scope','Check all 132 blocks'):'')+'</div>'+
 '<div class="fsPanel"><div><div class="fsFlex"><b style="color:#245d89">● Seed</b><b style="color:#ab3a4b">● Updated</b><span class="fsSmall">'+n(n0)+' '+unit+' per replay · '+n(grid.length)+' loads</span></div>'+
 fronts(values,q,[v.seed,v.winner])+'<p class="fsSmall">'+(fi?'This curve covers the 65 updated blocks. FreeInference uses recorded call durations with two extra queues. Tool gaps and call lengths remain fixed.':'Here a job is one call. Two modeled workers process 4,000 input and 80 output tokens/s each. Simultaneous timestamps stay tied.')+'</p></div>'+
 '<div><h3>Two ways to compare the same target</h3>'+table(['Rule','Exact mix','Single load','Share at load'],['Seed','Updated'].map((lab,i)=>[lab,[v.seed,v.winner][i]?num([v.seed,v.winner][i].rate,3):'—',best[i]?num(best[i][0],3):'—',best[i]?num(100*best[i][1],3)+'%':'—']))+
 '<p>Rates are useful tokens/s. An exact mix repeats the full workload at two loads in proportions that give the requested average share. The single-load column takes each policy’s best tested rate at or above that share.</p>'+basis+cross+
 (target?'<p>At most '+n(target.tied_ceiling)+' of '+n(a.n)+' could meet this target even under an optimistic bound for simultaneous arrivals. The bound assumes these two workers.</p>':'')+'</div></div>'+
 '<p class="fsSmall">This offline comparison can use different arrival gaps per policy. It does not establish a gain at fixed demand. Published latency thresholds come from other services. The attainment percentages are our experimental choices.</p><div class="fsFlex">'+button('slo','Keep arrivals fixed')+button('accounts','Repeated misses')+button('gpucheck','GPU measurements')+'</div>'+thresholdLinks();
}
function accounts(){
 const id=S.identity, group=id[clockType];
 const targetNames={turn_900s:'Turn within 900 s',turn_3600s:'Turn within 3,600 s',turn_p90:'Calibration P90',first_ttft_6s:'First call · first token ≤6 s',first_ttlt_600s:'First call completed ≤600 s'};
 if(!group[period])period='turn_900s';
 const x=group[period],u=x[who],max=Math.max(.001,...x.by_length.map(q=>q.lost/(q.met_before||1)));
 const opts=pick('Acct','Group by',[['account','Account'],['session','Session']],who)+pick('PeriodClock','Call times',[['observed_clock','Recorded durations'],['tests','Token model']],clockType)+pick('Period','Deadline',Object.keys(group).filter(k=>targetNames[k]).map(k=>[k,targetNames[k]]),period);
 return head('Who loses a previously timely result?','Count each FreeInference turn once. If two test windows contain the same turn, we retain its first result. No account identifier enters the policy.')+
 '<div class="fsFlex fsTools">'+opts+'</div><div class="soLead">'+n(x.met_before)+' → '+n(x.met_after)+' timely turns of '+n(x.n)+'. '+n(x.lost)+' became late and '+n(x.rescued)+' recovered. '+n(u.newly_late_twice)+' '+who+'s had at least two new misses.</div>'+
 '<div class="fsPanel"><div><h3>Losses among previously timely turns</h3>'+
 x.by_length.map((q,j)=>'<div class="fsMetric"><div>'+['Shortest inputs','Second quarter','Third quarter','Longest inputs'][j]+'<small>'+n(q.lost)+' of '+n(q.met_before)+' previously timely</small></div><div class="fsAxis fsBad soLoss"><i style="left:0;width:'+100*q.lost/(q.met_before||1)/max+'%"></i></div><strong>'+(q.met_before?percent(q.lost,q.met_before):'—')+'</strong></div>').join('')+
 '<p class="fsSmall">Rank by first prompt length within each test block. The longest bar is the highest observed rate. A dash means no eligible turn.</p>'+
 table(['New miss count','Eligible','Affected'],[['Two or more',n(u.eligible_twice),n(u.newly_late_twice)],['Across blocks',n(u.eligible_multi_window),n(u.multi_window)]])+
 '</div><div><h3>Does activity explain repetition?</h3><p>Three newly late turns from one '+who+' make three distinct pairs. A frequent '+who+' has more chances to contribute pairs.</p>'+
 table(['Same '+who+' pairs','Count'],[['Observed',n(u.same_unit_pairs)],['Expected · same test window',num(u.expected_within_window,1)],['Also match input quarter',num(u.expected_within_window_quartile,1)]])+
 '<p>Random reassignment preserves the new-miss count inside each group. A difference from this expectation alone cannot establish a cause.</p><p class="fsSmall">An account may represent several people. Repeated observations are dependent. No customer deadlines were recorded.</p></div></div>'+
 '<div class="fsFooter">'+link(url('slo/identity.md',true),'Exposure controls')+link(url('slo/identity.json',true),'Account aggregates')+link(url('slo/identity_stress.json',true),'Gateway timing check')+button('capacity','Compare capacity')+'</div>';
}
