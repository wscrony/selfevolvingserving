// A row contains the title, state, narration and stage role.
Object.assign(TRACES,{
'AgentServeSim':function(v,r){
 const [u,g,a,p]=v,free=100-u,scale=Math.max(.3,1-u/100),life=g*2*scale;
 const end=4+life,ret=4+a,early=ret<=5.5,protectedAtPressure=end>5.5;
 const evicted=r.bad,ready=ret+(evicted ? 0.3 : 0),nextEst=.8*g+.2*a;
 const order=!p?'No demand for space':early?'A returns first':protectedAtPressure?'A and B both protected':'Only A has expired';
 const recovery=!p?'No eviction':early?'A is active':evicted?'Evict A':'Assume B loses the tie';
 return [
 ['Follow one code repair',[
 ['Job A','Fix a bug and run tests'],['Two calls','Write patch → read test results'],['Tool','Test runner'],['Goal','Finish the entire job sooner']],
 'A coding agent writes a patch and waits for tests to run. Its second model call needs the same code. Should the server keep the results of the first computation in memory while the agent waits?','input'],
 ['Build a record for the job',[
 ['Trace','Token counts and tool durations'],['Job state','Call 1 ready, no service yet'],['Policy sees','Current load and cache state'],['Hidden','Future output size and tool time']],
 'A trace is a record of past execution. The simulator creates a state record for A. The policy cannot see future tool durations or output lengths, so it must estimate how long A will be away.','input'],
 ['Assign the first model call',[
 ['Placement','One server in this example'],['Order','Rank ready calls in the queue'],['Execution','Group calls into a batch'],['Call 1 finishes','Assume 4 s from arrival']],
 'The dispatcher chooses a server and assigns a priority. The simulator groups calls into a batch and estimates computing and communication time. We set the first finish time to 4 s to isolate what happens next.','compute'],
 ['Start the tests and save state',[
 ['Clock','4 s'],['Job A','Running → waiting for a tool'],['Prefix','Keys and values for 40,000 tokens'],['Tool estimate',fmt(g)+' s']],
 'The model can serve other jobs while tests run. Its key and value tensors, or KV, store computations for earlier tokens. Keeping this shared beginning, called the prefix, can save work when A resumes.','compute'],
 ['Weigh length against free space',[
 ['Length factor','40,000 ÷ 20,000 = 2'],['KV occupancy',u+'%'],['Space left',free+'%'],['Space factor','max(0.3, '+fmt(free/100)+') = '+fmt(scale)]],
 'Equation 7 protects longer inputs for longer and shortens protection when memory fills up. The pool has '+free+'% free space. The rule sets a floor of 0.3, so the space factor is '+fmt(scale)+'.','compute'],
 ['Set the protection deadline',[
 ['Expected gap',fmt(g)+' s'],['Duration',fmt(g)+' × 2 × '+fmt(scale)+' = '+fmt(life)+' s'],['Expiry','4 + '+fmt(life)+' = '+fmt(end)+' s'],['Effect','Changes eviction priority']],
 'Multiply the estimated tool duration by both factors. Protection expires at '+fmt(end)+' s. Expiry only changes the order in which entries can lose space. The cache manager can still keep the entry.','decision'],
 ['Calculate the return event',[
 ['Recorded gap',fmt(a)+' s, visible only to simulator'],['Return time','4 + '+fmt(a)+' = '+fmt(ret)+' s'],['Space needed',p?'Once at 5.5 s':'No'],['Event order',order]],
 'The simulator now uses the recorded tool duration of '+fmt(a)+' s. Adding it to the first finish time makes A ready to return at '+fmt(ret)+' s. In this example, a return takes priority if both events coincide.','compute'],
 ['Reclaim space only on demand',[
 ['At 5.5 s',order],['Action',recovery],['KV on return',evicted?'Missing':'Available']],
 !p?'No other request needs space. A keeps its prefix even if protection has already expired. Turn on pressure at 5.5 s and leave the other inputs unchanged to see whether eviction occurs.':
 early?'A returns before the request for space or at the same instant. We assume A now uses its prefix, so the cache manager looks elsewhere for an idle entry to reclaim.':
 evicted?'At 5.5 s another job needs space. A has lost protection and the other idle job, B, is still protected. The manager evicts A first. If there were no pressure, it could keep both.':
 'At 5.5 s both A and B are protected. The manager can still evict a protected entry if it has to. Assume keeping B has less value, so the manager evicts B and retains A.','decision'],
 ['Learn from the completed tool',[
 ['Previous guess',fmt(g)+' s'],['Observed gap',fmt(a)+' s'],['Update','0.8 × '+fmt(g)+' + 0.2 × '+fmt(a)],['Next estimate',fmt(nextEst,3)+' s']],
 'Only after the tool returns can the policy observe its duration. The rule in Appendix F gives 80% weight to the old estimate and 20% to this observation. It will use '+fmt(nextEst,3)+' s for the next prediction.','compute'],
 ['Prepare the second call',[
 ['Return',fmt(ret)+' s'],['Prefix',evicted?'Recompute':'Reuse saved KV'],['Extra time',evicted?'Assume 300 ms':'0 ms'],['Prefix ready',fmt(ready)+' s']],
 'Send A back to the same server. '+(evicted?'Assume rebuilding the missing prefix takes 0.3 s. The prefix is ready at '+fmt(ready)+' s.':'The prefix survives. A can reuse it immediately at '+fmt(ready)+' s.')+' Processing the new test output and generating a response still take time.','compute'],
 ['Compare complete jobs',[
 ['Example','Prefix ready at '+fmt(ready)+' s'],['Excluded','Further waiting and generation'],['Paper, Table 2','Fixed 2 s → learned tool gaps'],['Mean job time','2,534.3 s → 2,522.7 s']],
 'The example ends when the prefix is ready. The paper simulated each job through its final model call. In a separate test, changing the retention rule reduced mean job completion time by about 0.5%.','output'],
 ['When does replay break down?',[
 ['Recalculate','Queue delays, returns and hits'],['Hold fixed','Call lengths and tool records'],['New model','Pass tests or retry?'],['Check','Run both models on the same task']],
 'A change in cache policy can shift return times, which the simulator recomputes. But the old trace cannot tell us if a different model would fix the code on its first try. Run the new patch to find out.','limit']
 ];
},
'ShadowSched':function(v,r){
 const [bias,extra]=v,cur=100+bias,real=95+extra,error=Math.abs(bias);
 const valid=error<=8,select=valid&&cur>95,loss=valid?Math.max(0,select?real-100:100-real):null;
 const delta=n=>(n>0?'+':'')+n+' ms',rank=(x,y)=>x<y?'Current policy wins':x===y?'Tie':'Candidate wins';
 return [
 ['Which copy should answer?',[
 ['Input','A long question about a contract'],['Replica A','Matching prefix, long queue'],['Replica B','No prefix match, short queue'],['Metric','Time to first token']],
 'A replica is a server running a copy of the same model. Replica A has read part of the contract but has a long queue. B can start sooner but must read the entire input. Which one returns the first token sooner?','input'],
 ['Record live traffic',[
 ['Gateway','Arrival times and request lengths'],['Prefix matches','Anonymized overlap between inputs'],['Engine','Output lengths and observed delays'],['Example baseline','Current mean of 100 ms']],
 'The gateway records arrivals, lengths and which inputs share a prefix. Time to first token, or TTFT, measures how long a user waits for the reply to begin. Assume the current policy averages 100 milliseconds.','input'],
 ['Shortlist a policy offline',[
 ['Adjust','Weight of prefix hits and load'],['Replay','Same past traffic on CPUs'],['Paper, Fig. 17','212 settings → 1 candidate'],['Next','Check on new arrivals']],
 'A router that values a matching prefix might pick A. A router that penalizes waiting might pick B. In Figure 17 the authors replayed past traffic under 212 settings and kept one candidate for live validation.','compute'],
 ['Send copies to two simulations',[
 ['Live server','Current router serves the user'],['Simulation 1','Current policy'],['Simulation 2','Candidate policy'],['State','Separate queues and cached prefixes']],
 'The live system still answers every user. A copy of each request also enters two simulations. Each simulated router updates its own queue and cache, so different choices today change what the next request sees.','compute'],
 ['Check the current policy first',[
 ['Assumed live','100 ms'],['Simulation bias',delta(bias)],['Simulated',cur+' ms'],['Absolute error',error+' ms']],
 'First check whether the simulator can reproduce the policy already running. It predicts '+cur+' ms for an observed value we set to 100 ms. The absolute error is '+error+' ms. No candidate measurements enter this check.','compute'],
 ['Test six hours of predictions',[
 ['Window','72 intervals of five minutes'],['Each error','Assume '+error+'% throughout'],['Mean threshold','At most 8%'],['Result',valid?'Pass':'Recalibrate']],
 'Average the absolute percentage error of each five-minute mean over six hours. We assume the same '+error+'% error in all 72 intervals. '+(valid?'That meets the 8% limit, so the comparison can proceed.':'That exceeds 8%, so engineers must recalibrate before recommending a change.'),'decision'],
 ['Compare both simulated policies',[
 ['Current',cur+' ms'],['Candidate','95 ms'],['Difference',delta(95-cur)],['Recommendation',!valid?'Withhold':select?'Test the candidate live':'Keep the current policy']],
 !valid?'The estimates are '+cur+' ms for the current policy and 95 ms for the candidate. The accuracy check failed. Withhold the recommendation and use the following comparison only to diagnose the model.':
 'Compare the current estimate of '+cur+' ms with the candidate estimate of 95 ms. '+(select?'The candidate leads by '+(cur-95)+' ms. Recommend a limited trial to verify the gain before moving all live traffic.':'The candidate has no predicted advantage. Keep the current policy, even though this could miss a faster option.'),'decision'],
 ['Reveal the hidden candidate cost',[
 ['Simulated','95 ms'],['Assumed offset',delta(extra)],['Hypothetical','Candidate takes '+real+' ms'],['True ranking',rank(100,real)]],
 'We now reveal a value the router could not see. Suppose the candidate actually takes '+real+' ms. Compare it with the current 100 ms. This is an assumed outcome for the example, separate from the published trial.','compute'],
 ['What did the choice cost?',[
 ['Predicted order',rank(cur,95)],['Assumed order',rank(100,real)],['Decision',!valid?'Withhold':select?'Choose candidate':'Keep current policy'],['Loss vs. best',valid?loss+' ms':'No decision to evaluate']],
 !valid?'The accuracy test blocked a recommendation, so there is no decision loss to report. Set the bias of the current policy to zero and leave the candidate offset unchanged to test its effect alone.':
 'Following the recommendation selects the '+(select?'candidate':'current policy')+'. The gap to the fastest option is '+loss+' ms. '+(loss?'Even a good match for the current router can hide an error in the estimate for the candidate.':'Try a zero bias for the current policy and a candidate offset above 5 ms to reverse the ranking.'),'output'],
 ['A separate live trial',[
 ['Paper, Fig. 17','Qwen-Plus short'],['12 h simulation','Mean down 11%, p90 down 25%'],['24 h trial','Two clusters per policy'],['Live TTFT','Mean down 13%, p90 down 27%']],
 'In a separate live trial, engineers split four similar clusters into two groups. The candidate reduced mean time to first token by 13% and its 90th percentile, the delay met by nine out of ten requests, by 27%.','output'],
 ['Inspect bursts separately',[
 ['Paper, Fig. 21','Different model, Qwen3.8-Max'],['Cache writes','5–17% failed'],['Burst error','48% even after calibration'],['Test','Separate peak and full-window error']],
 'On another model, failed cache writes triggered extra computation and a growing queue. Even after calibration, the simulator missed the size of the spike by 48%. A good average over six hours can hide a short burst.','limit']
 ];
},
'RSI-Scale':function(v,r){
 const [a,b,q]=v,low=Math.min(a,b),score=(low<100?low:Math.sqrt(a*b))/100,pass=low>=100&&score>1;
 const shown=fmt(score,3),change=q-80;
 return [
 ['How should we handle a burst?',[
 ['Example','Generate several code solutions'],['Shared input','Problem and repository notes'],['Later steps','Separate tests and tool calls'],['Goal','Generate more tokens per second']],
 'Several agents try to solve the same coding task. They start with the same long prompt but run different tests and return at different times. How many new jobs can the system admit while keeping room for returning agents?','input'],
 ['Record live decisions',[
 ['Observe','Queue, cache space and server load'],['Place','Session 1 → replica R2'],['Server role','Read prompts or generate tokens'],['Log','Observation, placement, completion']],
 'The current policy picks jobs from a queue and sends each to a replica, a server running a copy of the model. Session 1 goes to R2. The runtime records the actual placement so a future policy can reconstruct its state.','compute'],
 ['Revise code while serving requests',[
 ['Fast control','Adjust concurrency every 4–5 s'],['Policy search','Inspect diagnostic logs'],['Possible change','Short inputs first under pressure'],['Output','New scheduling code to test']],
 'While the current policy serves requests, a separate language model reads diagnostics and revises the code. One candidate favors long prompts when memory is plentiful and short ones when the key and value cache fills up.','compute'],
 ['Replay two arrival orders',[
 ['Fixed','Call dependencies and token counts'],['Changed','Arrival order and policy'],['CPU simulation','Update queues and cached prefixes'],['Baseline','Same order under a fixed policy']],
 'A policy can look fast because it got lucky with the arrival order. Replay the same tasks in two orders. Inside each task, preserve dependencies so the next model call still waits for the test result.','compute'],
 ['Did the policy avoid hard work?',[
 ['Check','Every arrival order'],['Steady state','Ready calls ≥ number of replicas'],['Constraints','Valid decisions and time limits'],['Example','Assume all checks pass']],
 'A policy could look efficient by delaying expensive work. Before scoring it, check that enough runnable calls remain queued and that its decisions respect the execution rules. Here we assume both orders pass.','decision'],
 ['Normalize the two output rates',[
 ['Example baseline','1,000 tokens per second per order'],['Order A',fmt(a*10)+' ÷ 1,000 = '+fmt(a/100)],['Order B',fmt(b*10)+' ÷ 1,000 = '+fmt(b/100)],['Worst ratio',fmt(low/100)]],
 'After warmup, count output tokens over the same time window. Suppose the baseline emits 1,000 tokens per second in each order. The candidate reaches '+a+'% of that rate in order A and '+b+'% in order B.','compute'],
 ['Can a gain hide a slowdown?',[
 ['Minimum',fmt(low/100)],['Equation 1',low<100?'Below 1 → minimum':'Both at least 1 → geometric mean'],['Calculation',low<100?'min('+fmt(a/100)+', '+fmt(b/100)+')':'√('+fmt(a/100)+' × '+fmt(b/100)+')'],['Score',shown]],
 low<100?'At least one order ran slower than the baseline. Equation 1 takes the lower ratio, '+shown+', as the entire score. A large improvement in the other order cannot compensate for this slowdown.':
 'Both orders meet the baseline. Multiply their ratios and take the square root. This gives a geometric mean of about '+shown+', a way to reward gains that hold up across both arrival orders.','decision'],
 ['Validate on unseen orders',[
 ['Fresh data','Orders held out during search'],['Assume ratios',a+'% and '+b+'% again'],['Best seed','Assume a score of 1.000'],['Result',pass?'Candidate passes':'Keep current policy']],
 'Test the frozen candidate on fresh orders for longer. Suppose the ratios stay the same. '+(pass?'Both meet the baseline and the combined score beats 1, so the candidate can prepare for a switch.':low<100?'One order fell below the baseline, so the current policy stays in service.':'A tie is insufficient. The candidate must strictly beat the initial score.'),'decision'],
 ['Rebuild the state from the log',[
 ['Status',pass?'Start an isolated instance':'Rejected. See the pass path below.'],['Replay','Session 1 went to R2'],['Candidate output','Discard its new decisions'],['Live check','Watch for errors and timeouts']],
 (pass?'Start an isolated copy of the candidate.':'The candidate failed. Consider what a passing policy would do.')+' Feed it the real placement on R2 to rebuild its state. Then give it live observations while ignoring its routing decisions.','compute'],
 ['Keep active sessions in place',[
 ['Requirement',pass?'Assume runtime checks pass':'Illustrating a passing policy only'],['Switch','Between policy calls'],['Session 1','Current and next calls stay on R2'],['If it fails','Restore the previous policy']],
 (pass?'Assume the runtime checks also pass.':'Only a passing candidate reaches a live switch.')+' All routers switch together between decisions. An active call finishes on R2. Its next call also stays there to reuse the cached prefix.','decision'],
 ['Does throughput predict quality?',[
 ['Throughput test',pass?'Pass':'Fail'],['Current policy','80 of 100 on time and correct'],['Candidate',q+' of 100 on time and correct'],['Difference',(change>0?'+':'')+change+' tasks']],
 'The throughput test gives a '+(pass?'pass':'failure')+'. Separately, assume 80 timely correct answers for the current policy and '+q+' for the candidate out of 100 arrivals. Move the answer slider. The throughput score stays the same.','output'],
 ['What did the paper measure?',[
 ['Appendix Table 5','Same gateway, 64 nodes'],['Fixed policy','12,437 tokens per second'],['Live updates','18,170 tokens per second'],['Next test','Grade every arrival by its deadline']],
 'In the reported 64-node experiment, live updates raised output tokens per second by 46.1%. That rate alone cannot tell us how many more answers were correct. Grade all arrivals, including late and rejected tasks.','limit']
 ];
}
});
