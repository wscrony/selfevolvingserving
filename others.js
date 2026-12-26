// Dynamic traces use the same controls as the compact lab. Paper measurements
// and illustrative requests are identified separately in each explanation.
Object.assign(TRACES,{
'OasisKV':function(v,r){
  const [q]=v;
  const options=[[0,76.04,1],[192,76.67,1.51],[128,75.52,1.86],[64,71.67,2.26]];
  const eligible=options.filter(z=>z[1]>=q);
  const best=eligible.at(-1),k=best?best[0]:192;
  return [
    ['Continue a long calculation',[
      ['Task','Generate the next math token'],['Model','Qwen3-8B'],['Score target',`avg@32 ≥ ${q} points`],['Compare','Dense attention and three budgets']
    ],`The model needs keys and values, or KV, from earlier tokens to continue a long solution. We want the fastest measured configuration with an AIME24 score of at least ${q}, averaged over 32 attempts.`,'input'],
    ['Filter the measured options',options.map(([n,score])=>[n?'K = '+n:'Dense',score+' points · '+(score>=q?'pass':'below target')]),
      `K counts past blocks per attention head on the GPU. A head reads part of the model’s context. This teaching rule accepts ${eligible.length} of the four settings in Figure 11 and Table 2 using published averages.`,'compute'],
    ['Choose a block budget',[
      ['Eligible',eligible.map(z=>z[0]||'Dense').join(' · ')||'None'],[best?'Best setting':'Example only','K = '+k],['Past tokens',k+' × 16 = '+fmt(k*16)],['Current block','Up to 16 more tokens']
    ],best?`With K set to ${k}, throughput is highest among the settings that pass. Each block holds 16 tokens, giving each head ${fmt(k*16)} past tokens. The GPU also keeps the block currently being written.`:
      'Even the highest score, 76.67, misses the target. We will trace that setting, K = 192, to see how the algorithm works. We will leave the deployment choice open.','decision'],
    ['Store the full input and summaries',[
      ['Remote memory','All prompt KV'],['Host memory','Fetched blocks and generated KV'],['Decode GPU',`${k} blocks per head + key summaries`]
    ],'Assume separate machines read the prompt and generate the answer. The first retains all prompt KV. The GPU generating the answer holds a subset plus the minimum and maximum key values for every block.','compute'],
    ['Predict where the next token looks',[
      ['Inputs','Current token and draft token'],['Shared data','KV already on the GPU'],['Current output','Attention for this step'],['Prediction','Approximate next query']
    ],'The main model processes the current token alongside a proposed next token. Both use the same cached KV. The draft yields a query, a vector that predicts which parts of the context the next token will need.','compute'],
    ['Rank blocks for each head',[
      ['One dimension','Query 2 · keys from 1 to 3'],['Summary','Center 2 · radius 1'],['Block score','2×2 + 0.5×2×1 = 5'],['Two examples','H0 wants AB · H1 wants GH']
    ],`In one dimension, Equation 3 gives this block a score of 5. The full rule adds contributions across dimensions and query heads, then ranks the top ${k} blocks. Follow one new block for each of two heads.`,'decision'],
    ['Find the missing blocks',[
      ['New requests','AB and GH'],['Already on host','AB'],['Remote read','All heads of block GH'],['Update limit','Default 5% after initial load']
    ],'Assume both blocks fit the update limit and neither is on the GPU. The host already has AB, so it fetches only GH from remote memory. Moving the whole block lets other heads reuse it later.','compute'],
    ['Overlap copying with computation',[
      ['Host to GPU','H0 slice of AB and H1 slice of GH'],['Replace','Least recently used blocks'],['Wait point','Just before each layer uses its KV'],['New state',`${k} blocks retained per head`]
    ],'The GPU copies just the slices each head needs and replaces the same number of old blocks. Copies overlap with current work. At the next step, each layer waits only for its own transfer to finish.','compute'],
    ['Read the next token and the result',[
      ['Runtime output','Context for next-token prediction'],['Threshold',q+' points or higher'],['Lab choice',best?'K = '+k:'No setting qualifies'],['Reported result',best?best[1]+' points · '+best[2]+'× throughput':'Best score 76.67']
    ],best?`The model uses the updated KV to generate the next token and repeats the cycle. The paper reports ${best[1]} points and ${best[2]} times the throughput of dense vLLM for this setting. These are aggregate results.`:
      `K = 192 still falls short of ${q} points. Generation can proceed, but none of the measured configurations meets our target. We have no measurement for intermediate budgets and leave them out.`,'output'],
    ['What if the next step needs more?',[
      ['Suppose','20% of blocks must change'],['Per-step cap','5% by default'],['Shortfall','At least 15 percentage points'],['Risk','Missing evidence in the answer']
    ],'Suppose a solution suddenly refers to a different equation. Even perfect predictions can exceed the transfer limit. To find why quality fell, test prediction errors separately from the cap on new blocks.','limit']
  ];
},
'Tandem':function(v,r){
  const [a,w,b]=v;
  const first=a<w*b,tie=a===w*b,who=first?'A':'B';
  const ahead=first?0:b,behind=first?b:0,busy=Math.min(256,behind);
  const total=a+ahead+busy,remote=a+2000;
  const compared=tie?'The scores tie, so B goes first because it arrived earlier.':first?'A has the lower score and goes first.':'B has the lower score and goes first.';
  return [
    ['Two coding agents need a turn',[
      ['Program A','Premium · resuming after a pause'],['Program B','Standard · already waiting'],['Assumption','Both servers X and Y have room'],['A’s weight',w+'×']
    ],'Program A has finished a tool call and is ready to resume. Program B is already waiting on server X. We will follow two decisions, where the router sends A and which request that server runs first.','input'],
    ['Separate starts from resumptions',[
      ['This request','A is ready to resume'],['Router interval','Every 5 seconds'],['New programs','Check total GPU memory demand'],['Active programs','Return directly to prior server']
    ],'The router considers paused programs ready to resume before new ones. A new program normally needs room alongside all started programs. An active program can send its next request straight to the same server.','decision'],
    ['Count work missing on each GPU',[
      ['A’s prompt','Assume 4,096 tokens'],['Cached on X',fmt(4096-a)+' tokens'],['Missing on X',fmt(a)+' tokens'],['Missing on Y',fmt(remote)+' tokens']
    ],`Of A’s 4,096 tokens, X can immediately reuse ${fmt(4096-a)}. The other ${fmt(a)} need a copy or fresh computation. In our example, Y has 2,000 fewer cached tokens than X. Both servers have enough space.`,'compute'],
    ['Predict the order on server X',[
      ['A on X',a+' ÷ '+w+' = '+fmt(a/w)],['B on X',b+' ÷ 1 = '+b],['A first if','A missing tokens < '+fmt(w*b)],['Predicted order',first?'A → B':tie?'B → A · earlier arrival':'B → A']
    ],`Divide the missing token count by each program’s service weight. A lower score earns an earlier turn. ${compared} Arrival order breaks ties, so A needs strictly fewer than ${fmt(w*b)} missing tokens to lead.`,'decision'],
    ['Estimate work ahead and behind',[
      ['Ahead of A',fmt(ahead)+' tokens'],['Behind A',fmt(behind)+' tokens'],['Possibly running','min(256, '+behind+') = '+busy],['X score',ahead+' + '+busy+' + '+a+' = '+total]
    ],`Weights determine queue order. Count all work ahead of A and up to one batch behind it because some work may already be running. Assume a 256-token batch limit. Add A’s own ${fmt(a)} missing tokens.`,'compute'],
    ['Choose a server and reserve work',[
      ['Expected on X',fmt(total)+' tokens'],['Expected on Y',fmt(remote)+' tokens · empty queue'],['Place on X',fmt(remote-total)+' fewer tokens'],['Reservation','A’s missing tokens and weight']
    ],'Even with an empty queue, Y would require more work. The router reserves A’s place on X so later placements see this pending work. The reservation ends at the first output token or when the request ends.','decision'],
    ['Recheck the queue before execution',[
      ['Server X','Inspect current GPU cache'],['Assumption','No change since placement'],['A score',fmt(a/w)],['B score',fmt(b)]
    ],`Before building a batch, X checks what its GPU still holds. Nothing changed in this example, so ${who} leads. If another request had displaced a shared prefix, X could see a different order from the router.`,'compute'],
    ['Restore context and update state',[
      ['First request',who+' · '+fmt(first?a:b)+' missing tokens'],['CPU cache hit','Copy matching KV to the GPU'],['CPU cache miss','Recompute the missing part'],['After the call','Recheck any pending pause']
    ],(first?a:b)>0?'A shared CPU cache can supply keys and values, or KV, even after a server change. The server recomputes only what is missing. If memory pressure has eased by the end of the call, it cancels a pending pause.':
      'The first request finds all its cached keys and values, or KV, on the GPU. It can proceed without copying or recomputing its prefix. After the call the server checks whether a pause is still necessary.','compute'],
    ['Which request gets the first turn?',[
      ['Placement','A → X'],['First in queue',who+(tie?' · earlier arrival':' · lower score')],['Next in queue',first?'B':'A'],['Finish time','Requires batch and output sizes']
    ],`The router sends A to X. The server places ${who} first in the queue. Both requests may fit in one batch, so the order alone cannot tell us when they finish. We need the available capacity and output lengths.`,'output'],
    ['Who waits longer for priority?',[
      ['Paper, Figure 9','Equal weights → four to one'],['Premium maximum','77.6 min → 67.2 min'],['Standard maximum','76.3 min → 92.3 min'],['Population','Finished within 180 minutes']
    ],'In a separate experiment, the longest completed premium job got 13% faster while the longest standard job took 21% longer. These maxima exclude unfinished jobs. Check their elapsed time as well.','limit']
  ];
},
'SKILL-DISCO':()=>[
  ['Read successful posting sessions',[
    ['Example task','Post a seminar announcement'],['Training data','First 406 WebArena tasks'],['Trace','Page, action, resulting page']
  ],'Imagine an agent entering a title and message, choosing a forum, then posting. The system starts with successful sessions. For each action, it reads what the page showed before the action and what changed afterward.','input'],
  ['Separate repeated steps from inputs',[
    ['Common steps','Open editor → fill fields → submit'],['Parameters','Title, message and forum'],['Branch','Add a link only if supplied']
  ],'The posts differ in content but follow much the same sequence. The system groups repeated actions into a reusable procedure called a skill. Values that vary across tasks become inputs to the procedure.','compute'],
  ['Bind steps to the current page',[
    ['Current state','Ready to enter the title'],['Control name','Title'],['Example field ID','Old page 17 → current page 42'],['Action','Enter seminar title in field 42']
  ],'The model turns the procedure into code. Yesterday’s title field might have been number 17 and today’s might be 42. The code looks up the name on the current page and reads the page again after acting.','compute'],
  ['Repair a skill that fails in tests',[
    ['Test example','One success in four calls'],['Success rate','1 ÷ 4 = 25%'],['Trigger','At least 3 calls and below 30%'],['Repair','Up to three revisions']
  ],'One success in four calls falls below the acceptance threshold. An unhandled error also triggers repair. The model reads the execution record, revises the code and runs the skill again to check the fix.','decision'],
  ['Call once and perform several steps',[
    ['Fresh task','Announce next week’s seminar'],['Skill returns','Status, new page and action log'],['Paper result','10.9 → 8.5 model turns on average']
  ],'A verified skill takes the new title and message, performs several browser actions and returns a record to the agent. In the WebArena evaluation, CodeAct agents using skills needed fewer model turns per task.','output'],
  ['Fewer turns can still cost more',[
    ['Test set','Last 406 tasks · CodeAct'],['Mean input','75,962 → 85,649 tokens'],['Mean cost','$0.1435 → $0.1606'],['Success rate','20.0% → 22.9%']
  ],'In the same experiment, input length increased and mean inference cost rose 11.9% per task. To explain why, count the tokens used to describe skills, the browser actions and the tasks that actually succeeded.','limit']
],
'Agent workloads':()=>[
  ['Three tool calls share two cores',[
    ['Example machine','Two CPU cores'],['Arrivals','Calls A, B and C'],['Compare','No limit versus two active calls']
  ],'Three agents call tools at almost the same time. Suppose they share a machine with two processor cores. We will compare letting all three calls start with a policy that caps active calls at the core count.','input'],
  ['Hold a slot until a tool returns',[
    ['Time zero','A and B start · C waits'],['A returns','One execution slot opens'],['Next state','B and C are active']
  ],'A tool can start only when a slot is available. When A finishes, C takes the free slot. Count active tools and busy CPU cores separately, since a tool can keep its slot while waiting for a response.','compute'],
  ['Suppose every call needs the CPU',[
    ['A and B','Both computing'],['Admit C too','Three calls compete for two cores'],['Limit to two','Reduce concurrent CPU demand']
  ],'If every call keeps computing, starting C creates competition for the same two cores. Limiting concurrency may reduce that interference. To tell whether the policy helps, include the time C spent waiting.','decision'],
  ['Suppose two calls wait for data',[
    ['Assumption','A and B wait for the first 2 s'],['C needs','1 s of CPU time'],['Unrestricted','C could finish at 1 s'],['Two slots','C finishes no earlier than 3 s']
  ],'Now suppose A and B spend two seconds waiting for external responses. They occupy both slots while the CPU sits idle. Without the cap, C could finish its one second of computation during that wait.','compute'],
  ['One rule gives opposite outcomes',[
    ['Paper, Figure 5','0.5 requests/s · ReAct agents'],['Baseline','Unlimited concurrent tool calls'],['HotpotQA','Mean latency ≈ baseline ÷ 3.23'],['SWE-bench','Mean latency = 2.76× baseline']
  ],'The paper reports lower latency for HotpotQA and higher latency for SWE-bench when it caps active calls at the core count. These ratios measure mean end-to-end task latency in the study, separate from our two-core example.','output'],
  ['What if the task mix changes?',[
    ['Record','CPU time and external waits'],['Separate','Queue delay and tool runtime'],['Test','Fixed cores, different task mixes']
  ],'The share of computation and external waiting can change throughout the day. Keep the CPU budget fixed and vary the mix of tasks. This would reveal when a fixed concurrency limit starts to hurt.','limit']
],
'Mosaic':()=>[
  ['Find a number in a long document',[
    ['Example question','What amount appeared midway?'],['Example length','4,096 tokens'],['Work unit','Attention head for the next token']
  ],'Suppose a reader asks for a figure from the middle of a long document. Each attention head chooses how much weight to give earlier tokens. Some heads rely on recent words, while others need to look much further back.','input'],
  ['Keep frequent reads on the GPU',[
    ['GPU','First 64 and latest 256 tokens'],['Total','64 + 256 = 320 tokens'],['CPU memory','4,096 − 320 = 3,776 tokens']
  ],'The GPU stores attention keys and values, called KV, for the beginning and end of the document. The middle 3,776 tokens reside in CPU memory. Reading selected blocks can save repeated scans of the full document.','compute'],
  ['Identify heads that search history',[
    ['Streaming head','Use the GPU-resident range'],['Retrieval head','Also search past blocks'],['Estimate','Error and memory access cost'],['Choose','Block size and budget per head']
  ],'A predictor estimates which heads need older text. For each retrieval head the selector chooses a block size and how much to read. A larger budget can capture more evidence, at the cost of more memory traffic.','decision'],
  ['Assign larger tasks first',[
    ['Work unit','Heads sharing the same KV'],['Queue rule','At least one retrieval head'],['Expected reads','Example G1 > G2 > G3'],['Assignment','GPU takes G1 · CPU takes G2']
  ],'Query heads that share keys and values form a group. The scheduler puts groups with larger expected reads first in a common queue. The CPU and GPU each take one group. Whoever finishes first can take the next.','compute'],
  ['Combine the two attention results',[
    ['GPU subset','First and most recent tokens'],['Older text','Selected middle blocks'],['Merged result','Final output of each head']
  ],'Assume the selected blocks contain the requested amount. The model combines their weighted attention result with the result for the tokens that stayed on the GPU. The combined output helps predict the next token.','output'],
  ['What if tools share those CPU cores?',[
    ['Study setup','One A100 GPU · batch of four'],['Sparse attention','20 CPU cores'],['Speed at 128K','3.4× Quest (16, 0.05)'],['Further test','Measure delays under CPU sharing']
  ],'The reported 128K result used 20 CPU cores for attention over selected blocks. If agent tools run on those cores too, measure both the delay between generated tokens and the time until each tool returns.','limit']
],
'EvoRoute':()=>[
  ['Pick a model for one step',[
    ['Example request','Find third-quarter revenue'],['Current role','File-reading agent'],['Models','A, B and C'],['Decision','Who handles the next step?']
  ],'An agent finds a report, reads a table and then performs a calculation. Focus on the table-reading step. To choose a model, the router looks for earlier steps with similar instructions, roles or tool use.','input'],
  ['Retrieve evidence in three ways',[
    ['Same role','Records 1, 2'],['Similar text','Records 2, 3'],['Shared tool','Records 3, 4'],['Union','Records 1, 2, 3, 4']
  ],'A past step qualifies if its agent role matches, its instructions are similar or it used a tool expected here. The router takes the union and removes duplicates. In this example, four distinct records remain.','compute'],
  ['Remove clearly inferior choices',[
    ['Example means','Quality · cost · delay'],['A','0.90 · 0.30 · 0.20'],['B','0.82 · 0.12 · 0.10'],['C','0.80 · 0.20 · 0.15']
  ],'Compute each model’s averages over the relevant records. In this scaled example, B is better, cheaper and faster than C, so C drops out. A and B both stay because A scores higher but B is cheaper and faster.','decision'],
  ['Sample uncertain outcomes',[
    ['Example weights','One for each metric'],['Draw for A','0.92 − 0.28 − 0.19 = 0.45'],['Draw for B','0.80 − 0.13 − 0.14 = 0.53'],['This choice','B']
  ],'Thompson sampling draws plausible outcomes using the amount and variability of past evidence. In this separate example draw, quality minus cost and delay favors B. The next draw could favor A.','decision'],
  ['Record what the selected model did',[
    ['Model B','Example answer $12 million'],['Log','Tool used and step success'],['Also record','Cost, time and final correctness'],['Next query','Search the updated history']
  ],'B returns the revenue figure and the agent continues its calculation. The log records the model, tool, cost and time. Once the full task is graded, its outcome becomes evidence for future decisions.','output'],
  ['What if a model changes?',[
    ['Paper, Table 3','GAIA Level 1'],['Empty history','69.81%'],['Full method','83.02%'],['Further test','Recovery after a model update']
  ],'Starting with an empty history reduced the reported score by 13.21 percentage points. But what if a model update makes older records misleading? Compare recent and full histories on the same sequence of new tasks.','limit']
],
'SHADOWPREFILL':()=>[
  ['Prepare for a possible model switch',[
    ['Current call','Model A reviews code'],['Shared text','Assume 4,096 tokens'],['Next candidate','Model B may check the patch']
  ],'A reviews the code, and B might verify the patch next. Even when two models read identical text, their weights produce different attention keys and values, or KV. Could B prepare its own copy ahead of time?','input'],
  ['Queue background work on B',[
    ['A’s task','Answer the current question'],['B’s task','Read the shared prefix in advance'],['Waiting traffic','Defer background work'],['Goal','Less work when the model changes']
  ],'While A answers, B can prefill the prefix, meaning it processes the shared text and stores KV. If regular calls are waiting or admission is blocked, B skips this background work for the current iteration.','compute'],
  ['Set a budget for this iteration',[
    ['Example batch','Ordinary requests only'],['Least slack','Assume 3 ms to spare'],['Iteration cap','Assume 2 ms'],['Allowed time','At most the smaller value, 2 ms']
  ],'The latency-aware variant checks the smallest margin before an active request would miss its target. Here the cap allows two extra milliseconds. B estimates how many tokens fit both that time and the free memory.','decision'],
  ['Check how much survived the switch',[
    ['Next input','4,096 old + 512 new tokens'],['Ready on B','Assume 3,072 tokens'],['Missing prefix','4,096 − 3,072 = 1,024'],['Tokens to read','1,024 + 512 = 1,536']
  ],'The router now chooses B. It can reuse the 3,072 tokens already prepared. It reads the missing part of the old prompt and the new text, 1,536 tokens in all. Only an empty cache requires reading the whole input.','compute'],
  ['Measure time to the first token',[
    ['Switch call','B completes the prefix and replies'],['Paper, Table 5','S7/Q72 · replay on 16 H100 GPUs'],['First token','65.9% less latency on switches']
  ],'B uses whatever is ready without waiting for background work. In a separate test with Harvest, the fixed-credit variant, the reported delay to the first output token fell sharply for calls that changed models.','output'],
  ['Why did total time barely change?',[
    ['Switched model','13% of calls in this experiment'],['Same model','87% of calls'],['Main cost','Generating the answer'],['Overall result','Little change in model time per task']
  ],'Only 13% of calls changed models in this experiment, and generating output took most of the time. Faster first tokens on those switches therefore had little effect on total model execution time per task.','limit']
],
'Unified AI Gateway':()=>[
  ['Resume a conversation on the move',[
    ['Request','Summarize a document read earlier'],['Sites','Device, nearby edge server, cloud'],['Example target','First token within 200 ms'],['Saved context','Previous conversation KV in cloud']
  ],'A user moves to a new location and asks about an earlier document. Its cached attention keys and values, or KV, remain in the cloud. We will use assumed times and sizes to illustrate the gateway’s choices.','input'],
  ['Evaluate each model and site',[
    ['Small on-device','Below the example quality target'],['Edge model A','Same model and version as before'],['Cloud model A','220 ms expected · too slow'],['Options left','Transfer KV or recompute at edge']
  ],'The gateway checks quality, cost and latency for each model and site. In this example, the device misses the quality target and the cloud is too slow. We must check whether the edge model can use the saved context.','decision'],
  ['Estimate transfer and setup time',[
    ['Verify','Access, version and matching text'],['Example size','8 MB'],['Bandwidth','100 MB/s'],['Restore time','80 ms transfer + 20 ms setup']
  ],'Assume the user can access the saved prefix and the model versions match. At 100 megabytes per second, copying 8 megabytes takes 80 milliseconds. Adding 20 milliseconds for connection and setup gives 100 milliseconds.','compute'],
  ['Compare two ways to start at edge',[
    ['Transfer','100 + 30 = 130 ms'],['Recompute','150 + 30 = 180 ms'],['Target','Both within 200 ms'],['Choice','Transfer at equal cost and quality']
  ],'Suppose reading the document again on the edge server takes 150 milliseconds. Each option needs another 30 milliseconds to produce a token. At equal cost and quality, transferring the cache saves 50 milliseconds.','decision'],
  ['Send the request and plan ahead',[
    ['Decision','Model A · edge · transfer cache'],['Result','A reply using prior context'],['First token','130 ms expected'],['Next decision','Where and how long to keep copies']
  ],'The gateway sends the model, destination and cache action together. The edge server resumes the conversation. Available storage and the expected location of future requests influence which copies to keep.','output'],
  ['A slower link reverses the choice',[
    ['Change one input','100 → 40 MB/s'],['Transfer path','200 + 20 + 30 = 250 ms'],['Recompute path','Still 180 ms'],['Paper evidence','Eight simulated workload profiles']
  ],'At 40 megabytes per second, transferring the same data misses the deadline. Only the link speed changed in this calculation. The paper’s eight analytical scenarios also need validation on mobile devices in service.','limit']
]
});
