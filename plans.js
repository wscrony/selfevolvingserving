// Traces use the same inputs as the corresponding teaching simulations.
Object.assign(TRACES, {
 'CARTA':function(v,r){
  const [p,n,k,essential]=v;
  const saved=200*n, recover=3000+212*(n-2), expected=recover*p/100;
  const plan=saved>expected, delta=plan?200:0, use=plan&&k<3;
  // Admission uses logical footprints. A later physical shortage is an independent assumption.
  // Both idle sessions hold the same prefix. Only unshared cache units can be reclaimed.
  const idle=6000-delta, cap=2+(8800-idle)/1000;
  const shared=k*528, free=3000-shared, score=(free+delta*8)/(3000-delta), scoreB=free*0.85/3000;
  const reason=plan?'The saving exceeds the cost, so CARTA proposes an edit.':'Recovery costs at least as much as the saving, so CARTA keeps the text.';
  return [
   ['Keep the old test log?',
    [['Task','Fix a bug and run the tests'],['Old tool output','212 tokens naming the failed line'],['Context cost','3,000 token equivalents']],
    'A developer asks a coding agent to fix a failing test. The agent reads the error and calls another tool. Each model call carries the old log again. CARTA decides whether to replace it with a short marker.','input'],
   ['Find the editable span',
    [['Keep','Task, replies and tool calls'],['Edit starts','Cache unit 3 of the old input'],['Marker','12 tokens for omitted text'],['New tool result','Keep in full']],
    'CARTA knows where each tool result starts and ends. In this example it marks the old failure log as a candidate. It keeps the task, the tool calls and the new result that will arrive next.','compute'],
   ['Predict a second lookup',
    [['Clues','Age, tool type and prior repeats'],['Fetch again',p+'% probability'],['Remaining calls',n+' model calls'],['Delay assumed','Two calls before recovery']],
    'The paper trains a predictor on past runs of the same model. We set its output to '+p+'%, the chance that the agent will fetch the log again if we hide it. We assume '+n+' more model calls.','compute'],
   ['Count the repeated savings',
    [['Per call','212 − 12 = 200 tokens'],['Calls left',n+' calls'],['Potential saving','200 × '+n+' = '+fmt(saved)+' tokens']],
    'Replacing the log with the marker shortens one input by 200 tokens. Our estimate counts how often that shorter input would recur. Over '+n+' calls, the potential saving grows to '+fmt(saved)+' tokens.','compute'],
   ['Price a second lookup',
    [['Extra call','3,000 token equivalents'],['Log after return','212 × '+(n-2)+' = '+fmt(212*(n-2))],['Recovery cost',fmt(recover)+' token equivalents'],['Expected cost',p+'% × '+fmt(recover)+' = '+fmt(expected)]],
    'In our example a second lookup adds a full call. After two calls, the recovered log also adds 212 tokens to each remaining input. Weight this total by the lookup probability to get an expected cost of '+fmt(expected)+' tokens.','compute'],
   ['Decide whether to plan an edit',
    [['Potential saving',fmt(saved)+' tokens'],['Expected cost',fmt(expected)+' token equivalents'],['Break-even risk','About '+fmt(100*saved/recover,2)+'%'],['Planned cut',delta+' tokens per input']],
    reason+' CARTA uses this planned cut of '+delta+' tokens to estimate how many sessions will fit. For now, the stored history and the GPU cache stay intact.','decision'],
   ['Can a fifth session enter?',
    [['Budget','8,800 units · 2 active at 1,000 each'],['Idle A and B',fmt(3000-delta)+' + 3,000 = '+fmt(idle)],['Capacity','2 + '+fmt(8800-idle)+' / 1,000 = '+fmt(cap)],['Whole sessions',Math.floor(cap)+' · '+(plan?'admit the fifth':'fifth waits')]],
    'We subtract the planned sizes of the two waiting sessions from the pool. Divide the rest by the average active size and add the two waiting sessions back. Equation 3 gives '+fmt(cap)+', so '+(plan?'a fifth session may enter.':'the fifth session waits.'),'decision'],
   ['Choose a cache to evict',
    [['Private units','3,000 − '+k+'×528 = '+fmt(free)],['Score A','('+free+'×1+'+delta+'×8)/'+(3000-delta)+' ≈ '+fmt(score,3)],['Score B',free+' × 0.85 / 3,000 ≈ '+fmt(scoreB,3)],['Free first','A · '+fmt(free)+' private units']],
    'Assume we later need space. Count only private units, times the wait of 1 s for A or 0.85 s for B. Add eight seconds of planned savings for A. Divide by the work to rebuild each input. A scores higher and goes first.','decision'],
   ['Check the prefix on return',
    [['Engine receives','Full input and any proposed edit'],['Reusable start',k+' × 528 = '+fmt(shared)+' tokens'],['First edit','Would start in unit 3'],['Engine choice',use?'Use the marker':'Keep the log']],
    !plan?'The tool returns. The engine adds the new result to the original conversation. Our example has no pending edit, so the old 212-token failure log stays visible regardless of how much of the input is cached.':!k?'No part of the old input remains in the cache in this example. CARTA can safely apply the proposed change in unit 3. The engine replaces the log with the marker and processes the shorter input from the beginning.':k<3?'The first '+k+' cache '+(k===1?'unit remains':'units remain')+' available through sharing. This reusable prefix ends before the planned change in unit 3. The engine keeps that prefix, inserts the marker and processes only the missing part.':'Another session still holds unit 3. Editing it would waste reusable work, so CARTA runs the original input as soon as memory is allocated. The saving we counted when admitting a session never materializes here.','decision'],
   ['Make the two histories agree',
    [['Engine reply',use?'Edit applied · length and hash':'No edit applied'],['Agent history',use?'Update if length and hash match':'Keep the original log'],['Old input cost',fmt(3000-(use?200:0))+' token equivalents'],['Next addition','Append the new tool result']],
    use?'CARTA reports the length and a fingerprint of the edited input. The agent reconstructs that input and checks both values before updating its history. This keeps the agent and the engine in sync for the next turn.':'The engine reports that it used the full input. CARTA keeps the original log in the agent history and appends the new tool result and model reply. Once the request ends, the agent can prepare a fresh plan.','compute'],
   ['Read the next model input',
    [['Old log',use?'12-token marker':'Original 212 tokens'],['Saved this call',use?'200 tokens':'0 tokens'],['Expected net',use?fmt(saved-expected)+' token equivalents':'0 tokens from this edit'],['Failed line',use?(essential?'Only evidence lost':'Other evidence remains'):'Still visible in the log']],
    use?'In this run the next call receives the shorter input. If the edit persists, the expected net saving after recovery costs is '+fmt(saved-expected)+' tokens. We still need to run the tests to know whether the patch works.':'In this run the model can still read the failed line. '+(plan?'The cached prefix blocked the proposed edit.':'The expected cost of a second lookup ruled out an edit.')+' The current call saves zero tokens, even if a shorter input looked appealing at first.','output'],
   ['Can a missing clue go unnoticed?',
    [['Only evidence',essential?'Yes':'No'],['In this example',use&&essential?'An incorrect fix is possible':'The clue remains available'],['Paper, Table 12','4.7 more repeats per 100 tool calls'],['Check next','Patch success and repeated calls']],
    (use&&essential?'Here the only clue is gone. The agent may attempt the wrong fix without ever asking for the log.':'The clue survives here. If the agent lost its only clue, it could fail without ever asking for it again.')+' The paper saw more repeated calls with its 27B model. That count alone cannot tell us whether a patch works.','limit']
  ];
 },
 'Murakkab':function(v,r){
  const [d,w,o,g]=v;
  const names=['Both on GPU','Speech on CPU','Detector on CPU','Both on CPU'];
  const choices=[[5,4,6],[5,w,5],[o,4,5],[o,w,4]].map(([detect,voice,gpu],j)=>{
   const path=detect+voice,elapsed=Math.max(20,path)+3;
   return {j,detect,voice,gpu,path,elapsed,ok:gpu<=g&&elapsed<=d};
  });
  const good=choices.filter(c=>c.ok).sort((a,b)=>a.gpu-b.gpu||a.elapsed-b.elapsed);
  const best=good[0],fastest=Math.min(...choices.filter(c=>c.gpu<=g).map(c=>c.elapsed));
  const [,b,c,h]=choices;
  const status=x=>x.ok?'fits':(x.gpu>g?(x.elapsed>d?'both exceeded':'too many GPUs'):'late');
  const row=x=>[names[x.j],x.gpu+' GPUs · '+x.elapsed+' s · '+status(x)];
  return [
   ['Check a student’s solution',
    [['Input','Problem and a video explanation'],['Deadline',d+' seconds'],['Hardware','Up to '+g+' GPUs and a CPU'],['Output','Compare student and reference code']],
    'A teacher wants to check a student’s video against reference code. In this example Murakkab decides which video tools can run on the CPU while the service checks the answer within '+d+' seconds on at most '+g+' GPUs.','input'],
   ['Start two independent branches',
    [['Code path','Problem → Gemma → reference code'],['Video path','Video → detection and speech → text'],['Join','Compare both solutions']],
    'The paper runs code generation and video analysis in parallel. The model can start writing the reference before the student’s words are available. The final check has to wait for both branches.','compute'],
   ['Look up the cost of each task',
    [['Reference code','4 GPUs · 20 s'],['Object detection','GPU 5 s · CPU '+o+' s'],['Speech to text','GPU 4 s · CPU '+w+' s'],['Final check','3 s after both paths finish']],
    'Murakkab profiles each model on different devices. We use assumed times and run two video tools in sequence. OmDet finds objects and Whisper transcribes speech. The code path takes 20 seconds in all four trials.','compute'],
   ['Give both tools a GPU',
    [['GPUs needed','4 for code + 1 for each tool'],['Video path','5 + 4 = 9 s'],['Both ready','Code finishes last at 20 s'],['Total time','20 + 3 = 23 s']],
    'With our timings, the video is ready after nine seconds. Its output waits another eleven seconds for the reference code. Adding three seconds for the comparison gives 23 seconds and uses six GPUs.','compute'],
   ['Move only speech to the CPU',
    [['GPUs needed','4 for code + 1 for detection'],['Video path','5 + '+w+' = '+b.path+' s'],['Both ready','max(20, '+b.path+') = '+(b.elapsed-3)+' s'],['Total time',b.elapsed+' s']],
    'In our second trial, running Whisper on the CPU makes the video path take '+b.path+' seconds. '+(b.path<=20?'It still finishes by the time the code is ready. We save one GPU and the total stays at 23 seconds.':'It now finishes '+(b.path-20)+' seconds after the code. The check must wait, so the full request takes '+b.elapsed+' seconds.'),'compute'],
   ['Move only detection to the CPU',
    [['GPUs needed','4 for code + 1 for speech'],['Video path',o+' + 4 = '+c.path+' s'],['Both ready','max(20, '+c.path+') = '+(c.elapsed-3)+' s'],['Total time',c.elapsed+' s']],
    'Our third trial keeps Whisper on its GPU and moves OmDet to the CPU. This also uses five GPUs. The total is '+c.elapsed+' seconds. Which tool moves matters because their CPU processing times can differ.','compute'],
   ['Run both tools on the CPU',
    [['GPUs needed','Only the 4 used for code'],['Video path',o+' + '+w+' = '+h.path+' s'],['Both ready','max(20, '+h.path+') = '+(h.elapsed-3)+' s'],['With final check',h.elapsed+' s · '+status(h)]],
    'The fourth trial leaves all four GPUs for code. To reserve three seconds for the final check, both branches must finish by '+(d-3)+' seconds. With the current timings, this plan '+(h.ok?'meets the deadline.':'misses it by '+(h.elapsed-d)+' seconds.'),'compute'],
   ['Apply both constraints',
    choices.map(row),
    'In this exercise, a plan needs at most '+g+' GPUs and must finish within '+d+' seconds. Apply both tests to each row. We have '+good.length+' feasible '+(good.length===1?'option':'options')+'. The fastest plan may ask for hardware we do not have.','decision'],
   ['Pick a feasible placement',
    [['First priority','Fewer GPUs'],['Break ties','Earlier completion'],['Placement',best?names[best.j]:'No feasible placement'],['Fastest allowed',fastest+' s within the GPU budget']],
    best?'Our exercise chooses the feasible plan that uses the fewest GPUs. If two use the same number, we pick the faster one. The selected placement is “'+names[best.j]+'” and requires '+best.gpu+' GPUs.':'The fastest option within our GPU budget still needs '+fastest+' seconds. That exceeds the deadline by '+(fastest-d)+' seconds. None of these four ways of assigning the two tools can meet both requirements.','decision'],
   ['What does the full planner add?',
    [['Paper inputs','Quality, demand and device profiles'],['Joint choices','Workflow, models and replica counts'],['Routing','Traffic fraction per replica'],['During bursts','Scale out or replan earlier']],
    'The paper’s planner considers many requests together. It chooses model copies and a traffic split while balancing cost, quality and delay. Our four-way calculation isolates how moving one tool changes the completion time.','decision'],
   ['Read the plan and the finish time',
    best?[['OmDet',[0,1].includes(best.j)?'GPU':'CPU'],['Whisper',[0,2].includes(best.j)?'GPU':'CPU'],['Both ready','Start checking at '+(best.elapsed-3)+' s'],['Result',best.elapsed+' s · '+(d-best.elapsed)+' s to spare']]:
     [['Result','All four placements fail'],['Fastest allowed',fastest+' s'],['Minimum delay',(fastest-d)+' s past the deadline'],['Next action','Revisit the workflow or deadline']],
    best?'Using this placement, both solutions are ready at '+(best.elapsed-3)+' seconds. The check finishes with '+(d-best.elapsed)+' seconds to spare. This simulation computes the plan and timing. Grading an actual video would require running the models.':'Under these assumptions, the scheduler has no valid assignment. Keeping the same hardware and task structure requires a deadline of at least '+fastest+' seconds. Another option is to search for a shorter workflow.','output'],
   ['When does one fewer GPU hurt?',
    [['Paper, Fig. 12','30 s target · 6 GPUs initially'],['Met target','Speech on CPU · 5 GPUs'],['Missed target','Both tools on CPU · 4 GPUs'],['Try next','Change CPU speech from 14 to 26 s']],
    'In the paper, OmDet occupied all CPU cores when both tools moved, and the plan ran late. In the default example, raise speech time from 14 to 26 seconds. Even the five-GPU plan now misses the 30-second deadline.','limit']
  ];
 },
 'SymbioSys':function(v,r){
  const [q,loss,delay]=v;
  const names=['All large','Medium answer','Early exit'];
  const score=[39,40,42-loss], seconds=[109,22.8+delay,16+delay];
  const good=[0,1,2].filter(j=>score[j]>=q).sort((a,b)=>seconds[a]-seconds[b]);
  const pick=good[0], feasible=pick!==undefined;
  const rows=score.map((x,j)=>[names[j],x+' pts · '+fmt(seconds[j])+' s · '+(x>=q?'pass':'fail')]);
  const why=!feasible?'All three fall below the quality target.':pick===2?'Early exit is still the fastest qualifying option.':score[2]<q?'Early exit misses the quality target.':seconds[2]===109?'The large and early exit plans tie, so we keep the first.':'The queue makes the large model faster.';
  return [
   ['Which research lab opened first?',
    [['Question','Which of two labs opened first?'],['Document A','Fictional lab A opened in 1978'],['Document B','Fictional lab B opened in 1983'],['User preference','A quick answer backed by evidence']],
    'Imagine a reporter who needs two opening dates before a deadline. The largest model has a long queue. SymbioSys must decide how much to search and which model can answer quickly without losing either source.','input'],
   ['Learn a reliable procedure first',
    [['Offline input','20 training tasks per application'],['Initial workflow','Search → read → answer'],['Teacher model','Compare the trace with the answer'],['Example edit','Search again if one date is missing']],
    'SymbioSys first studies past attempts on training tasks. A teacher model inspects intermediate results and compares the answer with a reference. In our example it could add a search when one date is missing.','compute'],
   ['Keep alternatives worth testing',
    [['Search tree','Each edit creates a branch'],['First evaluation','Keep the top three by quality'],['Repeat','Two more runs per finalist'],['Stage 1 output','Best mean across three runs']],
    'In the paper, each revised procedure becomes a branch in a search tree. The teacher can revisit other branches after a bad edit. It reruns the top three twice each and keeps the one with the highest three-run mean.','compute'],
   ['Recreate model congestion',
    [['Stage 2','Send real background requests'],['Target slowdown','Idle, about 2× and about 4×'],['Possible edits','Steps, effort and model per step'],['Record','Outputs, scores, time and cost']],
    'The researchers add traffic to busy models. The teacher tests changes to search depth, reasoning effort and model choice. The trace lets it see which changes delay an answer and which ones remove useful evidence.','compute'],
   ['Compare three offline candidates',
    [['All large','39 points · 109 s'],['Medium answer','40 points · 22.8 s'],['Medium and stop','42 points · 16 s'],['Reported unit','Means across training tasks']],
    'Figure 8 reports three alternatives under heavy load on the large model. A medium model can write the answer once evidence is available. These are separate candidate means, so we do not add the three times together.','compute'],
   ['Turn past runs into advice',
    [['Paper threshold','Mean score loss at most 0.05'],['Among survivors','Compare utility for the user'],['Model abilities','Which steps need a check?'],['Learned advice','Use medium after gathering evidence']],
    'The paper keeps plans whose mean quality is close enough to the reference, then compares value to the user. From multiple load conditions the teacher learns when a smaller model is suitable and when to check its work.','decision'],
   ['Write one plan for the live task',
    [['Task','Compare two opening dates'],['Gateway reports','Model load and slowdown'],['Example plan','Search → read → stop if ready'],['Output format','JSON lists steps, inputs and models']],
    'For each new task, a planning model reads the question, the learned advice and current load. It writes one plan in JSON, a structured list of actions and dependencies. It skips the expensive offline search.','decision'],
   ['Follow the evidence to the answer',
    [['Read A','Lab A opened in 1978'],['Read B','Lab B opened in 1983'],['Compare','1978 comes before 1983'],['Answer','Lab A opened five years earlier']],
    'In our successful example the executor passes search results to the reading step and then supplies both dates to the answer model. With both documents available, the model can subtract 1978 from 1983 and explain the five-year gap.','compute'],
   ['What if the second source is lost?',
    [['Failure example','Stop after reading document A'],['Missing fact','Opening year of lab B'],['Assumed loss',loss+' points'],['Early exit mean','42 − '+loss+' = '+score[2]+' points']],
    'One date alone cannot establish which lab opened first. To explore this failure, we subtract '+loss+' points from the average early exit score. The slider sets a hypothetical loss across tasks, separate from the outcome of this one question.','compute'],
   ['Change the medium model’s queue',
    [['Extra wait',delay+' s per affected plan'],['All large','109 s, unchanged'],['Medium answer','22.8 + '+delay+' = '+fmt(seconds[1])+' s'],['Early exit','16 + '+delay+' = '+fmt(seconds[2])+' s']],
    'Suppose new traffic arrives after the plan is written. Our exercise adds '+delay+' seconds to each option using the medium model. We hold the large-only plan at 109 seconds to isolate the effect of this queue.','compute'],
   ['Which plan wins in hindsight?',
    [...rows,['Best afterwards',feasible?names[pick]:'No plan meets the target']],
    'For this exercise, filter by a mean score of at least '+q+' and pick the fastest survivor. '+why+' The live planner cannot see these future scores when it chooses the plan.','output'],
   ['Who loses when the mean improves?',
    [['Paper, mid load','Model and effort only · 63%, 33 s'],['Full adaptation','Mean quality 66%, time 34 s'],['Open question','Who lost essential evidence?'],['Next experiment','Check timely answers on paired tasks']],
    'These are the paper’s separate medium-load results. To see who suffered under early exit, run both plans on the same tasks. Compare missing evidence and count correct answers delivered before each deadline.','limit']
  ];
 }
});
