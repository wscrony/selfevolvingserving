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
