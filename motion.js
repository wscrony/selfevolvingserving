// All values come from the same input vector as the written trace.
function motion(key,j,v,r,steps){
 if(GUIDE[key]&&j>0){j--;steps=steps.slice(1)}
 const dark='#262527',muted='#68645e',faint='#ddd8cb',blue='#2b625d',wine='#8b2c39';
 let a='',svg=(w=828,h=153)=>'<svg role="img" aria-label="'+E(steps[j][0])+'" viewBox="0 0 '+w+' '+h+'">'+a+'</svg>';
 function tx(x,y,label,col=dark,size=19,b=false,anchor='middle'){
 a+='<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+col+'" font-weight="'+(b?700:400)+'" font-size="'+size+'">'+E(label)+'</text>'}
 function line(x,y,u,t,c=muted,w=1.5,d=''){a+='<path d="M'+x+' '+y+'L'+u+' '+t+'" stroke-width="'+w+'" stroke="'+c+'" stroke-dasharray="'+d+'"/>'}
 function arrow(x,y,u,t,c=muted){line(x,y,u-6,t,c,2);a+='<path d="M'+(u-9)+' '+(t-5)+'l9 5 -9 5Z" fill="'+c+'"/>'}
 function block(x,y,w,h,c,txt='',size=17,animate=false){
 a+='<rect '+(animate?'class="grow" ':'')+'x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" fill="'+c+'"/>';if(txt)size=Math.min(size,fit(txt,w-10,size,"Arial",true));if(txt)tx(x+w/2,y+h/2+size*.34,txt,c===faint||c===paper?dark:'#fff',size,true)}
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
 tx(817,y+h*.67,fmt(val)+unit,n===selected?wine:dark,Math.min(18,fit(fmt(val)+unit,108,18,"Arial",true)),true,'end')}
 if(limit!==null){let x=219+limit*w/mx;line(x,3,x,12+h*rows.length,dark,2,'5 3')}
 if(cap)tx(412,144,cap,muted,16)
 }
 if(steps[j][3]==='context'){chain(['Input','Decision','Output'],1,GUIDE[key].slice(1,4));return svg()}
 if(steps[j][3]==='compare'){
 const [,a1,b1,x,y]=PAIRS[key];
 [a1,b1].forEach((lab,n)=>{let c=n?wine:blue,x0=4+420*n;
 tx(x0+24,39,n?'New':'Base',c,18,true);
 block(x0+62,8,336,49,c,lab,19,true);
 line(x0+227,59,x0+227,84,c,2);
 a+='<path d="M'+(x0+221)+' 80l6 9 6 -9Z" fill="'+c+'"/>';
 block(x0+62,91,336,47,dark,n?y:x,19,true)});
 return svg()}
 if(key===OVER&&j===0){
 let [t,d,p,l,b]=v;
 tx(2,36,'Alice',wine,17,true,'start');tx(160,36,'“Does this $120 invoice match our purchase order?”',dark,23,true,'start');
 tx(1184,35,'Deadline  '+fmt(b)+' s',blue,19,true,'end');
 let labels=['Ask','Read invoice','Look up order','Manage cache','Resume','Reply'],sub=['Invoice and ID','Find order 42','Database search',r.lost?'Rebuild in 0.3 s':'Reuse context','Compare amounts',r.bad?'Correct but late':'Correct and on time'];
 let times=['0 s',fmt(t)+' s',fmt(d)+' s elapsed',p?'Bob at 5.5 s':'Room to spare',fmt(r.ready)+' s',fmt(r.finish)+' s'];
 for(let n=0;n<6;n++){
 let x=85+n*203;
 a+='<g class="pointer" data-step="'+(n+1)+'"><rect x="'+(x-84)+'" y="56" width="170" height="162" fill="transparent"/>';
 if(n)arrow(x-121,104,x-82,104);
 block(x-79,76,158,56,(n===5&&r.bad)||(n===3&&r.lost)?wine:(n%2?dark:blue),labels[n],20,true);
 tx(x,166,sub[n],dark,Math.min(18,fit(sub[n],193,18,"Arial",true)),true);tx(x,196,times[n],muted,17);
 a+='</g>'}
 a+='<path d="M897 209 V242 H288 V218" stroke="'+wine+'" stroke-dasharray="5 4" fill="none" stroke-width="1.6"/><path d="M282 220l6 -10 6 10Z" fill="'+wine+'"/>';
 block(414,225,352,32,paper,'A new model call uses the tool result',17);
 tx(2,278,'Select a stage or press Play to follow Alice’s request.',muted,16,false,'start');tx(1184,278,'Teaching example  ·  One lookup and one second for the final answer',muted,16,false,'end');
 return svg(1188,300)}
 if(key===OVER||key==='AgentServeSim'){
 const demo=key===OVER,t=demo?v[0]:4,d=demo?v[1]:v[2],p=demo?v[2]:v[3],end=demo?r.end:4+v[1]*2*Math.max(.3,1-v[0]/100),back=t+d,lost=demo?r.lost:r.bad;
 let ready=back+(lost?.3:0);
 if(j<3||j===(demo?7:steps.length-2)){
 if(j===(demo?7:steps.length-2))chain(demo?['Plan the task','Manage state','Revise policy']:['Old log','New model','New patch','New path'],demo?2:3,demo?['Murakkab · SymbioSys','CARTA · AgentServeSim','ShadowSched · RSI-Scale']:['Failed run','Action changes','Different tests','Run again']);
 else chain(demo?['Invoice','Read amount','Find order ID','Call tool']:['Call trace','Queue','First call','Tool returns'],j===2?2:j,demo?['Alice','$120','Order 42','get_order(42)']:['Rebuild tasks','Pick order','Ends at 4 s','Update timing']);return svg()}
 let X=q=>139+(q-t)*642/(Math.max(end,ready,p?5.5:0,t+2)-t+.04),ev=j>=(demo?4:7),final=j>=(demo?5:8);
 tx(1,46,'Tool wait',dark,17,true,'start');tx(1,90,'KV cache',dark,17,true,'start');
 block(139,24,X(back)-139,28,dark,'',17,true);block(139,68,X(Math.min(back,end))-139,28,blue,'',17,true);
 if(back>end)block(X(end),68,X(lost&&ev?5.5:back)-X(end),28,faint);
 if(ev&&lost)block(X(5.5),68,X(back)-X(5.5),28,wine,'',17,true);
 if(p&&ev&&5.5>=t)line(X(5.5),15,X(5.5),104,wine,2,'4 3');
 if(final&&lost)block(X(back),24,X(ready)-X(back),28,wine,'',17,true);
 tx(139,18,fmt(t)+' s start',dark,15,true,'start');tx(808,18,'Return at '+fmt(back)+' s',dark,16,true,'end');
 tx(139,122,'Protected until '+fmt(end)+' s',blue,17,true,'start');
 tx(465,122,ev?(p?'Pressure at 5.5 s':'No pressure'):'Tool takes '+fmt(d)+' s',muted,16);
 tx(810,122,ev?(lost?'Evicted · rebuild in 0.3 s':'Ready to reuse'):'Protected KV',ev&&lost?wine:blue,17,true,'end');
 return svg()}


 if(key==='Murakkab'){
 if(j<3){
 block(3,55,116,40,dark,'Video');line(119,75,158,75);line(158,35,158,116);
 arrow(158,35,197,35);arrow(158,116,197,116);
 block(199,16,332,39,j===1?wine:blue,'Generate code  ·  4 GPUs  ·  20 s');
 block(199,97,137,39,j===2?wine:blue,'Detect objects');arrow(336,116,395,116);block(395,97,136,39,j===2?wine:blue,'Transcribe');
 line(531,35,610,35);line(531,116,610,116);line(610,35,610,116);arrow(610,75,662,75);block(663,55,160,40,dark,'Verify  +3 s');return svg()}
 const [d,w,o,g]=v,nums=[6,5,5,4],ok=r.bars.map((q,h)=>[h,q[1]]).filter(([h,t])=>g>=nums[h]&&d>=t).sort(([a,x],[b,y])=>nums[a]-nums[b]||x-y);
 if(j<7){const ix=j-3,det=ix>1?o:5,speech=ix%2?w:4,max=Math.max(d,23,det+speech+3),u=530/max;
 tx(4,41,'Code',dark,17,true,'start');tx(4,87,'Video',dark,17,true,'start');
 block(105,20,20*u,29,blue,'',14,true);block(105,67,det*u,29,ix>1?wine:blue,'',14,true);block(105+det*u+2,67,speech*u-2,29,ix%2?wine:blue,'',14,true);
 let join=Math.max(20,det+speech);block(105+join*u,20,3*u,76,dark);
 line(105+d*u,6,105+d*u,105,wine,2,'4 3');
 tx(810,41,'20 s',dark,18,true,'end');tx(810,87,det+' + '+speech+' s',dark,18,true,'end');
 tx(414,135,'Teal is GPU, red is CPU   ·   Verification adds 3 s   ·   Dashed line marks the '+d+' s deadline',muted,17)}
 else plots(r.bars,' s',ok[0]?.[0]??-1,d,'Dashed line at '+d+' s   ·   Up to '+g+' GPUs   ·   '+(ok.length?'Red marks the selected plan':'No feasible plan'));
 return svg()}
 if(key==='SymbioSys'){
 if(j<4||j===5||j===6||j===7){
 let ph=j<4?j:j===5?2:j===6?1:3;
 chain(j<4?['Training tasks','Make plans','Simulate load','Log results']:['New question','Make plan','Find evidence','Answer'],ph,j<4?['Known answers','Model and stop rule','Include queue time','Time and quality']:['Compare two labs','JSON','Check dates','Which came first?'])}
 else{let [q,l,d]=v;if(j===4)l=d=0;
 let u=[39,40,42-l],t=[109,22.8+d,16+d];if(j===8)t=[109,22.8,16];
 let pick=[0,1,2].filter(x=>u[x]>=q).sort((x,y)=>t[x]-t[y])[0];
 plots(t.map((x,h)=>[['Large','Medium','Stop early'][h]+'  '+u[h]+' pts',x]),' s',pick,null,pick===undefined?'All plans score below '+q+' pts':'Red marks the fastest plan scoring '+q+' points or more')}
 return svg()}
 if(key==='CARTA'){
 let [p,n,k,b]=v,dis=r.bars[0][1],cost=r.bars[1][1],plan=dis>cost,cut=plan&&k<3;
 if(j<3||j>=8){
 let lab=['Instruction','History','Error log','New input'];
 for(let h=0;h<4;h++){let x=h*205+9;
 block(x,19,198,39,h===2?wine:dark,lab[h]+(h===2?' · 212 tokens':''));
 block(x,87,198,39,h===2&&(j<3||cut)?wine:h<k?blue:faint,h===2&&(j<3||cut)?(j<3?'Candidate · 12 tokens':'Marker · 12 tokens'):h<k?'Cache hit':'Recompute',17,h===2)}
 tx(414,79,j<3?'Eligible span':(cut?(b?'The only evidence is gone':'Edit unit 3'):'Preserve the history'),muted,16,true)}
 else if(j<6)plots(r.bars,'',cost>=dis?1:0,null,'Token equivalents   ·   Re-fetch chance '+p+'%   ·   '+(plan?'Plan edit':'Keep original'));
 else chain(['Capacity','Two idle sessions','Whole sessions','New request'],j===6?2:3,['8,800 tokens',plan?'5,800 tokens':'6,000 tokens',plan?'5':'4',plan?'Admit':'Wait']);return svg()}
 if(key==='OasisKV'){
 if(j<=2||j>=8){let q=[76.04,76.67,75.52,71.67],n=q.findLastIndex(x=>x>=v[0]);plots(r.bars,'×',n,null,'Throughput vs. dense   ·   Minimum '+v[0]+' points   ·   '+(n<0?'No option qualifies':'Red marks the selected option'))}
 else if(j<6)chain(['Full KV','Key summary','Approx. query','Predict blocks'],j-2,['Remote node','Min and max','Draft token','AB and GH']);
 else {for(let n=0;n<2;n++){let y=16+n*65;
 block(5,y,162,44,n?wine:faint,n?'Remote GH':'Skip AB');if(n)arrow(167,y+22,314,y+22);
 block(315,y,174,44,blue,n?'Host GH':'Host AB');
 if(j>=7){arrow(490,y+22,635,y+22);block(638,y,181,44,dark,n?'GPU · H1 slice':'GPU · H0 slice',17,true)}}}return svg()}
 if(key==='Tandem'){
 let [n,w,b]=v;
 if(j<3)chain(['A returns','Server X','Server Y','Compare'],j,['4,096 tokens',n+' uncached',n+2000+' uncached','Work ahead']);
 else if(j===4||j===5){let t=n+(n<w*b?Math.min(256,b):b);plots([['Work at X',t],['Work at Y',n+2000]],' tokens',0,null,'Estimated work at two servers')}
 else plots(r.bars,'',n<w*b?0:1,null,n===w*b?'Tie goes to B, which arrived first':'Uncached length ÷ weight   ·   Lower score first');return svg()}
 if(key==='ShadowSched'){
 if(j<4)chain(['Live request','Collect logs','Shortlist','Twin replay'],j,['Current rule','Load and cache','212 settings','Same arrivals']);
 else if(j>=9)plots(j===9?[['Mean TTFT drop',13],['p90 TTFT drop',27]]:[['Burst error',48]],'%',-1,null,'Separate result reported by the authors');
 else plots(r.bars.slice(0,j<6?2:j<7?3:4),' ms',j<6?1:j===6?2:3,100,'Dashed line at 100 ms   ·   '+(j<7?'Candidate latency unknown':'Hypothetical latency revealed'));return svg()}
 if(key==='RSI-Scale'){
 if(j<3)chain(['Live request','Log placements','New rule','Isolated replay'],j,['Admit and route','Save state','Rewrite code','Which came first?']);
 else if(j<8)plots(r.bars,'%',v[0]<v[1]?0:1,100,'100% is the baseline   ·   Use the minimum if either order slows down');
 else if(j<10)chain(['Old placements','Restore state','Shadow test','Switch policy'],j===8?1:3,['Replay log','Keep sessions','Check choices','Must pass checks']);
 else if(j===10)plots([['Current',80],['Candidate',v[2]]],' tasks',1,80,'Illustrative correct answers   ·   Same 100 tasks');
 else plots([['Fixed policy',12437],['Live updates',18170]],' tok/s',1,null,'64 nodes and the same gateway');return svg()}


 const pipelines={
 'SKILL-DISCO':['Submit post','Find steps','Code','Repair code','Run together','Total cost'],
 'Agent workloads':['Two cores','Three tools','Compute','Wait for I/O','Finish time','Load shift'],
 'EvoRoute':['New task','Find history','Shortlist','Sample','Log results','Drift'],
 'Mosaic':['Long prompt','On GPU','Group heads','Assign work','Combine','Contention'],
 'SHADOWPREFILL':['Model A','Queue at B','Spare time','Cached KV','Switch time','Total time'],
 'Unified AI Gateway':['User moves','Pick model','Price paths','Compare','Execute','Link slows'],
 [ENDING]:['Old log','Replay time','New path','Neighbors','Rank error','Score','Next test']
 };
 let seq=pipelines[key]||steps.map((x,n)=>x[1][0][0]);
 if(key===ENDING&&j===4)plots([['Current',100],['Predicted',95],['Actual',105]],' ms',2,100,'Choosing the candidate costs an extra 5 ms');
 else if(key==='SHADOWPREFILL'&&j===3)chain(['Prepared KV','Cached prefix','Fill the rest','Decode'],2,['Model B','Reuse it','Only misses','First token']);
 else if(key==='Agent workloads'&&j>=2&&j<=3){
 for(let q=0;q<2;q++){let y=23+q*63;tx(0,y+26,'Core '+(q+1),dark,18,true,'start');block(110,y,147,39,blue,'Tool '+(q?'B':'A'));block(262,y,284,39,j===2?blue:faint,j===2?'Compute':'Wait for I/O',17,true)}
 block(585,52,236,45,wine,'Tool C waits')}
 else chain(seq,j,steps.map((x,h)=>h===j?({input:'Input',compute:'Process',decision:'Choose',output:'Output',limit:'Limit'}[x[3]]||'Now'):''));
 return svg();
}
