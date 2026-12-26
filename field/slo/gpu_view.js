/* Called from the field explorer. GPU summary and block timings come from separate files. */
function gpuEvidence(root, gpu) {
  const criteria=[
    ['GitLab_generation_lt30s',30,'Generation','Code generation target'],
    ['GitLab_completion_lt10s',10,'Tolerated','Code completion tolerance'],
    ['GitLab_completion_lt2.5s',2.5,'Completion','Code completion target']
  ];
  const labels={nl2bash:'NL2Bash',FreeInference:'FreeInference',mbpp:'MBPP',tau2_airline:'τ² airline',tau2_retail:'τ² retail'};
  const cohorts=Object.keys(labels).map(k=>gpu.find(v=>v.dataset===k)).filter(Boolean);
  let selected=cohorts[0], choice=0, call=-1, tick=0;
  const stop=()=>{if(tick)cancelAnimationFrame(tick);tick=0};
  const rules='https://runbooks.gitlab.com/ai-gateway/code-suggestions/';
  const view=root.querySelector.bind(root);
  const src=path=>url('slo/'+path,true);
  const s=x=>num(x)+' s';
  const styles=`<style>
  #fsLab .gsGrid{display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,1fr);gap:3%;border-block:1px solid var(--line);padding:14px 0;margin-bottom:12px}
  #fsLab .gsGrid>div{min-width:0}
  #fsLab .gsRow{display:grid;grid-template-columns:1.34fr 1.04fr .87fr .82fr;align-items:center;gap:5px;font-size:14px;text-align:right;border-bottom:1px solid var(--line);padding:6px 3px}
  #fsLab .gsRow>*{min-width:0}
  #fsLab .gsRow>:first-child{text-align:left}
  #fsLab .gsRow button{font-size:14px;padding:5px 2px;text-align:left}
  #fsLab .gsRow small{font-size:12px;display:block;color:var(--note);line-height:1.2}
  #fsLab .gsRow.gsActive{background:#e8efea}
  #fsLab .gsRow.gsTitle{font-size:12px;font-weight:600;color:var(--note);padding-top:1px;line-height:1.25}
  #fsLab .gsTrack{position:relative;background:var(--sand);height:21px;margin:4px 0 10px}
  #fsLab .gsTrack>i{position:absolute;left:0;top:0;display:block;height:100%;width:0}
  #fsLab .gsTrack>em{position:absolute;border-left:2px dashed var(--red);top:-4px;bottom:-4px}
  #fsLab .gsWait{background:repeating-linear-gradient(120deg,#eadbbd 0 4px,#b4925e 4px 6px)}
  #fsLab .gsTrack>span{position:absolute;display:block;border-left:1px solid var(--ink);top:-1px;bottom:-1px}
  #fsLab .gsControls{display:flex;align-items:center;gap:10px;margin:9px 0;flex-wrap:wrap}
  #fsLab .gsControls input[type=range]{flex:1;min-width:96px;height:24px;width:auto;margin:0;padding:0;accent-color:var(--teal);cursor:pointer;appearance:auto}
  #fsLab .gsControls output{font-weight:bold;font-size:14px;min-width:58px;text-align:right}
  #fsLab .gsControls button{min-width:86px}
  #fsLab .gsTally{font-size:15px;margin:10px 0;padding:0 0 0 10px;border-left:3px solid var(--teal)}
  #fsLab .gsText{line-height:1.38;font-size:15px}
  #fsLab .gsLegend{font:13px/1.4 Arial;color:var(--note);margin-bottom:12px}
  #fsLab .gsLegend i{display:inline-block;width:15px;height:10px;margin:0 3px 0 7px}
  #fsLab .gsLegend i:first-child{margin-left:0}
  #fsLab .gsLegend i:last-child{border-top:2px dashed var(--red);height:5px}
  #fsLab .gsRadio{margin:10px 0;gap:3px}
  #fsLab .gsRadio button{padding:8px 10px;font-size:14px}
  @media(max-width:840px){#fsLab .gsGrid{grid-template-columns:minmax(0,1fr);gap:19px}}
  @media(max-width:510px){#fsLab .gsRow,#fsLab .gsRow button{font-size:13px}#fsLab .gsRow{gap:2px;padding:6px 0;grid-template-columns:1.25fr 1fr .77fr .8fr}#fsLab .gsRadio button{font-size:13px;padding:8px 5px}}
  </style>`;
  function paint(focus) {
    stop();
    const [key,limit,,description]=criteria[choice];
    const group=selected.dataset, meta=selected.paired_mean, timings=study.gpu[group], score=meta.scores[key];
    const rule=selected.probe==='short'?'Short first':'Long first';
    const diagnostic=selected.status==='rejected diagnostic', transfer=selected.status==='external transfer';
    const calls=timings.batches.flatMap(block=>block.before.done.map((end,index)=>{
      const path=[block.before,block.after].map(run=>{
        const ix=Math.floor(run.rank[index]/4);
        return {batch:ix+1,wait:ix?run.ends[ix-1]:0,end:run.done[index]};
      });
      const first=end<limit,next=path[1].end<limit;
      return {path,kind:first?(next?'Both on time':'Newly late'):(next?'Recovered':'Both late')};
    }));
    if (call<0) {
      const loss=calls.findIndex(x=>x.kind==='Newly late'), save=calls.findIndex(x=>x.kind==='Recovered');
      call=loss>=0?loss:save>=0?save:0;
    }
    const current=calls[call], pair=current.path, lengths=timings.sizes[call];
    const extent=Math.max(limit,...pair.map(v=>v.end))*1.045;
    const position=x=>100*x/extent+'%';
    const match=score.attainment==='equal';
    const condition=score.attainment==='lower'?'Fewer calls meet the deadline. This pair fails the no-decline check.':
      !match?'More calls meet the deadline. The pair passes the no-decline check, but the rates differ.':
      !score.fifo_met?'Neither order completes a call in time. Equal counts at zero cannot establish usable service.':
      score.fifo_met===meta.n?'Both orders meet the deadline for every call. This cutoff is too loose to distinguish them.':
      'The on-time counts match exactly. Check the calls that crossed the deadline in each direction.';
    const qualify=diagnostic?'Validation kept FIFO. The alternative below is diagnostic only. Keeping FIFO changes throughput by 0%.':
      transfer?'This test applies the frozen FreeInference policy to MBPP. No local selection took place.':
      'Validation selected this ordering rule before timing the held-out calls.';
    const qualifier=diagnostic?'Diagnostic rate':match?'At equal attainment':score.attainment==='higher'?'With higher attainment':'With lower attainment';
    const status=v=>v.status==='selected'?(v.probe==='short'?'Short first':'Long first'):v.probe==='short'?'Transfer':'Rejected';
    const rows=cohorts.map(v=>{
      const a=v.paired_mean, m=a.scores[key];
      return `<div class="gsRow ${v===selected?'gsActive':''}">
      <div><button id="gs${v.dataset}" data-gs-work="${v.dataset}" aria-pressed="${v===selected}">${labels[v.dataset]}</button><small>${status(v)} · ${a.n} calls</small></div>
      <span>${m.fifo_met} → ${m.candidate_met}<small class="gsSmall">${m.attainment==='equal'?'Equal':m.attainment==='higher'?'Higher':'Lower'}</small></span>
      <span><b class="fsBad">${m.newly_late}</b> / <b class="fsGood">${m.rescued}</b></span>
      <span>${pct(a.gain_pct)}</span></div>`;
    }).join('');
    const tracks=pair.map((r,j)=>`<div>
      <div class="fsBetween gsText"><b>${j?rule:'FIFO'} · batch ${r.batch}</b><span>${s(r.end)} · <b class="${r.end<limit?'fsGood':'fsBad'}">${r.end<limit?'On time':'Late'}</b></span></div>
      <div class="gsTrack" aria-hidden="true"><i class="gsWait"></i><i style="background:var(--teal);left:${position(r.wait)}"></i><em style="left:${position(limit)}"></em><span></span></div></div>`).join('');
    const repeated=[selected.first,selected.second].map(r=>`${r.scores[key].fifo_met} → ${r.scores[key].candidate_met} (${pct(r.gain_pct)})`).join(' and ');
    root.innerHTML=styles+
      head('Who finishes before the deadline?',`<b class="fsGood">Our experiment · one RTX 4090.</b> Compare the same calls in arrival order (FIFO) and after sorting by input length. The GPU timings stay fixed when you change the target.`)+
      `<div class="fsFlex gsRadio" role="group" aria-label="Response target">${criteria.map((v,i)=>`<button id="gsLimit${i}" data-gs-limit="${i}" aria-pressed="${choice===i}">${v[2]} &lt; ${v[1]} s</button>`).join('')}</div>
      <p class="fsSmall">${link(rules,'GitLab Duo')} · ${description}. Only calls finishing strictly before ${limit} seconds count. We apply the published non-streaming timing rule to our own model calls.</p>
      <div class="gsGrid">
      <div><h3>Choose a workload</h3>
      <div class="gsRow gsTitle"><span>Workload</span><span>On time<br>FIFO → test</span><span>Newly late<br>/ recovered</span><span>Token rate<br>change</span></div>
      ${rows}
      <div class="gsTally"><strong>${qualifier} · ${pct(meta.gain_pct)}</strong><br>${percent(score.fifo_met,meta.n)} → ${percent(score.candidate_met,meta.n)} on time. ${num(meta.fifo_tps)} → ${num(meta.candidate_tps)} useful tokens/s.</div>
      <p class="fsSmall">${condition}</p></div>
      <div><h3>${labels[group]} · replay a measured call</h3>
      <div class="fsFlex">${pick('GSCall','Call',calls.map((x,i)=>[i,(i+1)+' · '+x.kind]),call)}</div>
      <div class="gsText" style="margin:8px 0 12px">${n(lengths[0])} input tokens · ${n(lengths[1])} output tokens. All 16 calls in this block arrive together. Each batch runs four calls.</div>
      ${tracks}
      <div class="gsLegend"><i class="gsWait"></i>Earlier batches <i style="background:var(--teal)"></i>Current batch <i></i>${limit} s cutoff</div>
      <div class="gsControls"><button id="gsPlay" class="fsCTA">▶ Replay</button><input type="range" min="0" max="${extent}" step="0.001" value="${extent}" id="gsRange" aria-label="Elapsed seconds for both schedules"><output id="gsClock"></output></div>
      <p class="fsSmall" id="gsNow"></p>
      <div class="gsTally"><b>${current.kind}.</b> Waiting for earlier batches takes ${s(pair[0].wait)} under FIFO and ${s(pair[1].wait)} under the tested order. The call finishes ${s(Math.abs(pair[1].end-pair[0].end))} ${pair[1].end>pair[0].end?'later':'earlier'}.</div>
      <p class="${diagnostic||transfer?'fsHold':'fsPale'} gsText">${qualify}</p></div></div>
      <p class="fsSmall"><b>Two reversed timing runs.</b> The on-time counts for ${labels[group]} were ${repeated}. We score each call once using its mean finish time. Rate equals all useful output tokens divided by the sum of mean block durations. Two runs cannot estimate a production failure rate.</p>
      <p class="fsSmall">Qwen3-0.6B processed synthetic token IDs with recorded lengths. These are final calls, without network or tool time. The code targets are sensitivity checks for other workloads. The τ² recordings share a benchmark family with RSI-Scale. The tested ordering rule covers only one part of that system.</p>
      <div class="fsFooter">${link(paper('rsi'),'RSI-Scale')}${link(src('gpu_slo.md'),'GPU protocol and deadline bounds')}${link(src('gpu_slo.csv'),'All targets')}${link(src('gpu_calls.csv'),'Per-call timings')}</div>`;
    const frame=view('#gsPlay'),range=view('#gsRange'), clock=view('#gsClock'), note=view('#gsNow'), charts=root.querySelectorAll('.gsTrack');
    function set(t) {
      range.value=String(t); clock.textContent=s(t);
      const stage=pair.map((r,i)=>{
        const el=charts[i], bars=el.querySelectorAll('i');
        bars[0].style.width=position(Math.min(t,r.wait));
        bars[1].style.width=position(Math.max(0,Math.min(t,r.end)-r.wait));
        el.querySelector('span').style.left=position(t);
        return t<r.wait?'waiting':t<r.end?'running':'finished';
      });
      note.textContent='FIFO '+stage[0]+' · '+rule+' '+stage[1]+' · '+(t<limit?'Before cutoff':'Cutoff reached');
    }
    set(extent);
    const pause=()=>{stop();frame.textContent=+range.value>=extent-.001?'▶ Replay':'▶ Play'};
    frame.onclick=()=>{
      if (tick) {pause();return}
      let offset=+range.value>=extent-.001?0:+range.value;
      const t0=performance.now();
      frame.textContent='Ⅱ Pause';
      function animate(now){
        if (!frame.isConnected || !root.contains(frame) || root.closest('dialog')?.open===false) {pause();return}
        const t=Math.min(extent,offset+Math.max(0,now-t0)*extent/7000);
        set(t);
        if(t<extent)tick=requestAnimationFrame(animate);else pause();
      }
      tick=requestAnimationFrame(animate);
    };
    range.oninput=()=>{pause();set(+range.value)};
    root.querySelectorAll('[data-gs-limit]').forEach(btn=>btn.onclick=()=>{choice=+btn.dataset.gsLimit;paint(btn.id)});
    root.querySelectorAll('[data-gs-work]').forEach(btn=>btn.onclick=()=>{selected=cohorts.find(q=>q.dataset===btn.dataset.gsWork);call=-1;paint(btn.id)});
    view('#fsGSCall').onchange=e=>{call=+e.target.value;paint('fsGSCall')};
    if(focus)view('#'+focus)?.focus({preventScroll:true});
  }
  paint();
}

/* The live-load study uses per-step timing. The earlier GPU tab has completion times only. */
function gpuLoadEvidence(root, trial) {
  if (!trial) {
    root.innerHTML=head('GPU load test','The complete set of timing runs is not available here. The earlier GPU experiment remains available.')+button('gpucheck','See the earlier GPU deadlines');
    return;
  }
  const cohorts=trial.cohorts;
  const tests={
    gitlab30:['Generation under 30 s','GitLab Duo code generation','Finish the entire response in under 30 seconds.'],
    xd:['First token and token pace','Huawei Cloud xDeepServe','The first token must arrive in under 2 seconds. Each call must also average at most 35 ms per subsequent token.'],
    gitlab10:['Completion under 10 s','GitLab Duo code completion','10 seconds is the tolerance threshold. Finishing exactly at 10 seconds fails this check.'],
    'gitlab2.5':['Completion under 2.5 s','GitLab Duo code completion','Finish in under 2.5 seconds to meet the stricter completion target.']
  };
  const labels={FreeInference:'FreeInference',nl2bash:'NL2Bash',tau2_airline:'τ² airline'};
  const names=Object.keys(cohorts);
  let dataset=names.includes('FreeInference')?'FreeInference':names[0],criterion='gitlab30',goal='100',scale=0;
  const arms=['fifo','candidate'];
  const formatCount=x=>Number.isInteger(x)?n(x):num(x);
  const factor=x=>Number(x).toLocaleString('en-US',{maximumFractionDigits:5})+'×';
  const delta=x=>x==null?'Unavailable':(x>0?'+':'')+num(x,Math.abs(x)<.1?3:2)+'%';
  const css=`<style>
  #fsLab .glGrid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:3%;padding:14px 0;border-block:1px solid var(--line);margin:10px 0}
  #fsLab .glGrid>div{min-width:0}
  #fsLab .glRow{display:grid;grid-template-columns:.83fr 1.3fr 1.3fr .95fr;gap:6px;align-items:center;text-align:right;padding:6px 4px;border-bottom:1px solid var(--line);font-size:15px}
  #fsLab .glRow>:first-child{text-align:left}
  #fsLab .glRow button{padding:6px 3px}
  #fsLab .glRow.glSel{background:var(--sea)}
  #fsLab .glRow small,#fsLab .glHead{display:block;font:13px/1.25 Arial;color:var(--note)}
  #fsLab .glHead.glRow{display:grid;font-weight:bold}
  #fsLab .glTrack{margin:5px 0 0;height:6px;background:#e8e4d9;text-align:left}
  #fsLab .glTrack i{display:block;height:100%;animation:fsFill .45s ease-out;transform-origin:left}
  #fsLab .glClock{display:grid;grid-template-columns:minmax(0,1.42fr) 1fr 1fr;gap:7px;align-items:center;padding:5px 0;text-align:right;font-size:15px;border-bottom:1px solid var(--line)}
  #fsLab .glClock>:first-child{text-align:left}
  #fsLab .glMatch{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:3%;margin:12px 0 15px}
  #fsLab .glMatch>div{min-width:0;border-top:2px solid var(--teal);padding-top:10px}
  #fsLab .glMatch>div:last-child{border-color:var(--steel)}
  #fsLab .glMatch h3,#fsLab .glGrid h3{font-size:21px}
  #fsLab .glMatch h3 span{display:inline-block;margin-left:5px;font:600 16px Arial}
  #fsLab .glMatchRow{display:grid;grid-template-columns:1fr 2.7fr;gap:7px;align-items:baseline;padding:8px 0;border-bottom:1px solid var(--line);font-size:15px}
  #fsLab .glMatchRow>div small{display:block;color:var(--note);font-size:13px;line-height:1.45}
  #fsLab .glMatchRow>div:first-child{color:var(--teal);font-weight:600}
  #fsLab .glNote{border-left:3px solid var(--teal);margin:10px 0;padding:0 0 0 10px;font-size:15px}
  #fsLab .glTitle{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:15px}
  #fsLab .glTitle h3{margin:0}
  @media(max-width:850px){#fsLab .glGrid,#fsLab .glMatch{grid-template-columns:minmax(0,1fr);gap:15px}}
  @media(max-width:480px){#fsLab .glRow,#fsLab .glClock,#fsLab .glRow button,#fsLab .glMatchRow{font-size:13px}#fsLab .glRow{gap:3px;padding:6px 0}#fsLab .glRow small,#fsLab .glHead{font-size:12px}}
  </style>`;
  let callIndex=0, repeat=0;
  function singleCall(group,policy){
    const pair=trial.timing?.find(v=>v.name===dataset&&v.scale===scale&&v.rep===repeat);
    if(!pair)return '';
    const limits={gitlab30:30,gitlab10:10,'gitlab2.5':2.5,xd:2};
    const cut=limits[criterion],joint=criterion==='xd';
    const arm=[pair.results.fifo.calls[callIndex],pair.results[group.policy].calls[callIndex]];
    const top=Math.max(cut,...arm.map(c=>c.finish))*1.06;
    const lock=c=>joint?(c.ttft<2&&c.tpot<=.035):c.finish<cut;
    const clocks=arm.map((c,j)=>{
      const bars=[[0,c.wait,'#b6a990'],[c.wait,c.ttft,'#355d8a'],[c.ttft,c.finish,'#12645a']].map(([a,b,color])=>'<i style="position:absolute;top:0;bottom:0;left:'+100*a/top+'%;width:'+100*(b-a)/top+'%;background:'+color+'"></i>').join('');
      return '<div style="margin:10px 0"><strong>'+(j?policy:'FIFO')+' · Batch '+c.batch+'</strong> &nbsp; <b class="'+(lock(c)?'fsGood':'fsBad')+'">'+(lock(c)?'Pass':'Miss')+'</b>'+
       '<div style="background:#eeebe4;height:20px;position:relative;margin:6px 0"><div style="height:100%;position:relative;overflow:hidden;clip-path:inset(0);animation:glSweep 1.8s linear both">'+bars+'</div><i style="position:absolute;left:'+100*cut/top+'%;border-left:2px dashed #962943;top:-4px;bottom:-4px"></i></div>'+
       '<div class="fsSmall">Wait '+num(c.wait)+' s · First token '+num(c.ttft)+' s · '+num(1000*c.tpot)+' ms/token · Finish '+num(c.finish)+' s</div></div>';
    }).join('');
    return '<style>@keyframes glSweep{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0)}}@media(prefers-reduced-motion:reduce){#fsLab .glSingle *{animation:none!important}}</style>'+
     '<section class="glSingle"><div class="fsFlex"><h3>3. Follow one measured call</h3>'+
     pick('GLRep','Timing run',group.each_repeat.map((_,i)=>[i,i+1]),repeat)+
     pick('GLCall','Call · input → output tokens',pair.sizes.map(([x,y],i)=>[i,(i+1)+' · '+n(x)+' → '+n(y)]),callIndex)+
     '<button id="glPlaySingle">Replay both</button></div><p class="fsSmall">Both clocks start at arrival, '+num(pair.release[callIndex])+' s after the block starts. Tan shows time in the queue. Blue ends at the first token. Green shows later tokens. The red line marks '+(joint?'2 seconds to first token. Token pace must also be at most 35 ms.':cut+' seconds to completion.')+'</p>'+clocks+'</section>';
  }
  function drawLoad(focus){
    const group=cohorts[dataset], pool=group.pooled;
    const at=pool.points.find(v=>v.scale===scale)||pool.points[0];
    scale=at.scale;
    const total=at.n, policy=group.policy==='short'?'Short first':'Long first', rule=tests[criterion];
    const armNames={fifo:'FIFO',candidate:policy}, cap=pool.capacity[criterion], cell=cap.targets[goal];
    const entry=at.hits[criterion];
    const ontime=(v,m,arm)=>v.hits[m][arm]+' / '+v.n;
    const clockRow=(title,a,b)=>`<div class="glClock"><span>${title}</span><span>${a}</span><span>${b}</span></div>`;
    const ratio=v=>num(100*v,1)+'%';
    const loaded=pool.points.map((point,i)=>{
      const bars=arms.map(key=>`<div>${num(point[key].rate)}<small>${ontime(point,criterion,key)}</small><div class="glTrack" aria-hidden="true"><i style="background:var(--${key==='fifo'?'steel':'teal'});width:${100*point.hits[criterion][key]/point.n}%"></i></div></div>`).join('');
      return `<div class="glRow ${point===at?'glSel':''}"><button id="glGap${i}" data-gl-gap="${i}" aria-pressed="${point===at}" aria-label="Select gap ${factor(point.scale)}">${factor(point.scale)}</button>${bars}<span>${delta(point.gain_pct)}<small>${point.hits[criterion].lost} / ${point.hits[criterion].saved}</small></span></div>`;
    }).join('');
    const repRows=group.each_repeat.map((r,i)=>{
      const pt=r.points.find(p=>p.scale===at.scale);
      return clockRow('Run '+(i+1)+' · '+delta(pt.gain_pct),...arms.map(k=>ontime(pt,criterion,k)));
    }).join('');
    const detail=(title,m)=>clockRow(title,...arms.map(k=>ontime(at,m,k)));
    const meanTime=(title,m)=>clockRow(title,...arms.map(k=>num(at[k][m])));
    const compare=(label,mode,description)=>{
      const c=cell[mode];
      const rows=arms.map((key,i)=>{
        const arm=c[key], [lo,hi]=cap.bounds[i];
        const reason=hi<total*Number(goal)/100?'Maximum '+hi+' / '+total+' falls short.':'Minimum '+lo+' / '+total+' exceeds this exact target.';
        const line=arm?`<b>${num(arm.rate)} tok/s</b> · ${formatCount(arm.expected_hits)} / ${total} (${ratio(arm.share)})<small>${arm.scale_weights.map(([gap,w])=>num(100*w,1)+'% of runs at '+factor(gap)).join(' + ')}</small>`:`<b>No qualifying point</b><small>${reason}</small>`;
        return `<div class="glMatchRow"><div>${armNames[key]}</div><div>${line}</div></div>`;
      }).join('');
      return `<div><h3>${label}<span class="${c.gain_pct==null?'':c.gain_pct<0?'fsBad':'fsGood'}">${delta(c.gain_pct)}</span></h3><p class="fsSmall">${description}</p>${rows}</div>`;
    };
    const gapText=at.scale===0?'All 16 calls arrive together.':
        'The four groups arrive at '+[0,1,2,3].map(i=>factor(i*at.scale/4)).join(', ')+' the calibration time.';
    const matchedInfo=cap.overlap?
      'The highest on-time share attainable by both orders in expectation is '+cap.overlap.high+' / '+total+' ('+percent(cap.overlap.high,total)+').':
      'The observed ranges do not overlap, so no exact expected match is available.';
    const device=String(trial.meta?.device||'GPU').replace(/[<>&]/g,'');
    root.innerHTML=css+
      head('How much throughput survives a service target?',`<b class="fsGood">Our experiment · ${device}.</b> We replayed final model calls with different arrival gaps. Compare arrival order (FIFO) with the input-length rule selected earlier. The rate counts all useful output tokens through the final completion.`)+
      `<div class="fsFlex fsTools">${pick('GLWork','Workload',names.map(k=>[k,labels[k]||pretty(k)]),dataset)}${pick('GLRule','On-time rule',Object.entries(tests).map(([key,item])=>[key,item[0]]),criterion)}</div>
      <p class="fsSmall"><b>${rule[1]}.</b> ${rule[2]} We apply published timing criteria to separate workloads. Each gap uses ${group.distinct_calls} distinct calls × ${group.repeats} runs = ${total} measured executions per order.</p>
      <div class="glGrid"><div>
      <h3>1. Compare the same arrivals</h3>
      <p class="fsSmall">Select a gap. Each column shows useful tokens/s, then on-time executions. Bar length shows the fraction on time.</p>
      <div class="glRow glHead"><span>Gap</span><span>FIFO</span><span>${policy}</span><span>Rate Δ<br>Lost / saved</span></div>
      ${loaded}
      <div class="glNote"><b>${factor(scale)} gap · ${delta(at.gain_pct)} throughput.</b> ${entry.lost} newly late, ${entry.saved} recovered. ${entry.fifo===entry.candidate?'The number on time stays the same.':'The number on time '+(entry.candidate>entry.fifo?'increases':'decreases')+' by '+Math.abs(entry.candidate-entry.fifo)+'.'}</div>
      <p class="fsSmall">Each block has four waves of four calls. The gap is a multiple of one quarter of the time FIFO took to finish 16 separate calibration calls. ${gapText}</p></div>
      <div><h3>What happens at ${factor(scale)}?</h3>
      ${clockRow('<b>Calls on time</b>','<b>FIFO</b>','<b>'+policy+'</b>')}
      ${detail('First token &lt;2 s','ttft')}${detail('Later tokens ≤35 ms','tpot')}${detail('<b>Both conditions</b>','xd')}
      ${criterion==='xd'?'':detail('<b>'+rule[0]+'</b>',criterion)}
      ${meanTime('Mean first token, s','mean_ttft_s')}${meanTime('Mean token pace, ms','mean_tpot_ms')}${meanTime('Mean finish, s','mean_end_s')}
      <p class="fsSmall" style="margin-top:8px">First-token time includes queueing. Token pace is the elapsed time after the first token divided by the remaining token count, calculated per call. A call must meet both Huawei-style thresholds to pass the joint test.</p>
      <p style="margin-top:10px"><b>${rule[0]} · separate runs</b></p>
      ${repRows}
      <p class="fsSmall" style="margin-top:7px">The order of the two policies reverses between runs. Repeating the same input lengths checks timing sensitivity, without adding independent workloads.</p>
      </div></div>
      <div class="glTitle"><h3>2. Compare across all tested gaps</h3>${pick('GLGoal','Required share',Object.keys(cap.targets).map(t=>[t,t+'%']),goal)}</div>
      <p class="fsSmall" style="margin-top:6px">The target percentage is ours. Each order uses its own fastest qualifying setting. ${matchedInfo}</p>
      <div class="glMatch">
      ${compare('Exactly '+goal+'% in expectation','exact','Mix whole runs at up to two gaps. Count all output tokens and divide by expected elapsed time. Fractional counts are expectations.')}
      ${compare('At least '+goal+'% at one gap','floor','Use one tested gap per order. Each order must reach the floor, but their observed pass rates can differ.')}
      </div>
      ${singleCall(group,policy)}
      ${dataset==='nl2bash'&&criterion==='xd'?'<div class="glNote"><b>Check the apparent 37.29% gain at 100%.</b> At 1× both orders group the same four calls. In the first timing run four FIFO calls average 35.59–35.74 ms per later token and miss by under 1 ms. All four pass on the repeat. The pooled 100% rule forces FIFO to 1.5×. The large difference is sensitive to timing noise and the coarse spacing grid.</div>':''}
      <p class="fsSmall"><b>Scope.</b> One GPU ran Qwen3-0.6B in BF16 with synthetic token IDs and recorded lengths. No real text or answer quality was evaluated. Only released calls compete for the next batch of four. We measured token generation and advanced the clock over idle gaps. No network, tools or end-to-end agent steps are included.</p>
      <p class="fsSmall">This is a small offline test of an RSI-Scale admission decision. Policy choice was frozen. Selecting a gap or mixture afterwards estimates capacity on these runs. It does not guarantee future attainment. The τ² airline benchmark family also appears in RSI-Scale.</p>
      <div class="fsFooter">${link(paper('rsi'),'RSI-Scale')}${link('https://arxiv.org/html/2508.02520v6','Huawei §7.2')}${link('https://runbooks.gitlab.com/ai-gateway/code-suggestions/','GitLab Duo')}${link(url('slo/live_gpu.py',true),'GPU timing code')}${link(url('slo/live_analyze.py',true),'Matching code')}${link(url('slo/live_summary.json',true),'Load summaries')}${link(url('slo/live_gpu.json',true),'Measured token times')}${link(url('slo/live.md',true),'GPU protocol')}</div>`;
    const bind=(id,change)=>{root.querySelector('#fs'+id).onchange=e=>{change(e.target.value);drawLoad('fs'+id)}};
    if(root.querySelector('#glPlaySingle')){
      bind('GLRep',v=>{repeat=+v});
      bind('GLCall',v=>{callIndex=+v});
      root.querySelector('#glPlaySingle').onclick=()=>drawLoad('glPlaySingle');
    }
    bind('GLWork',v=>{dataset=v});
    bind('GLGoal',v=>{goal=v});
    bind('GLRule',v=>{criterion=v});
    root.querySelectorAll('[data-gl-gap]').forEach(b=>b.onclick=()=>{scale=pool.points[+b.dataset.glGap].scale;drawLoad(b.id)});
    if(focus)root.querySelector('#'+focus)?.focus({preventScroll:true});
  }
  drawLoad();
}
