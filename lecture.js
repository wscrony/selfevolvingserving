// Input fields are [caption, unit, minimum, maximum, step, optional labels].
const TRACES={},OVER='One request',ENDING='Open questions';
const COURSE=[
 [OVER,0,2,'What happens while an agent waits?','Follow one request'],
 ['Murakkab',1,11,'Which tool can move to the CPU?','Place tools on devices'],
 ['SymbioSys',1,14,'Which steps need a larger model?','Choose a workflow'],
 ['CARTA',2,6,'Which parts of a tool result can we drop?','Shorten a prompt'],
 ['AgentServeSim',2,18,'Will the cache survive a tool call?','Replay a return'],
 ['OasisKV',2,34,'Which blocks should reach the GPU?','Fetch selected blocks'],
 ['Tandem',2,38,'Which returning task runs first?','Order waiting requests'],
 ['ShadowSched',3,23,'How can we test a router on live traffic?','Test a routing rule'],
 ['RSI-Scale',3,26,'Can we change the policy during service?','Replace scheduling code'],
 ['SKILL-DISCO',4,30,'Can one call replace many browser actions?','Reuse a skill'],
 ['Agent workloads',4,32,'How many tools should run at once?','Share CPU cores'],
 ['Mosaic',4,33,'Which attention heads need older tokens?','Split attention across devices'],
 ['EvoRoute',4,36,'How do past answers affect model choice?','Learn from outcomes'],
 ['SHADOWPREFILL',4,37,'Can a second model prepare in advance?','Anticipate a model switch'],
 ['Unified AI Gateway',4,40,'Where should a conversation resume?','Pick a model and a location'],
 [ENDING,5,41,'Which parts of a run must we repeat?','Design a decisive experiment']
];
const SECTIONS=['One request','Plan the work','Manage state','Revise the policy','Related work','Open questions'];
const DEMO={
 p:['Room to spare','Evict before return','Slower lookup','Longer protection'],
 v:[[4,2,0,1.2,7.1],[4,2,1,1.2,7.1],[4,3,1,1.2,7.1],[4,2,1,2,7.1]],
 fields:[['First model call','s',3,6,.1],['Order lookup','s',1,4,.1],['Bob needs space at 5.5 s','',0,1,1,['No','Yes']],['Protection period','s',.5,3,.1],['End-to-end deadline','s',5,12,.1]],
 ref:'This is a teaching example. Bob’s request can arrive at 5.5 seconds. Only idle state can be reclaimed. A return at that instant takes precedence. Protection ending at that instant no longer applies. Another cache can be used if A is protected.',
 run([t,d,p,l,b]){
 const end=+(t+l).toFixed(1),back=+(t+d).toFixed(1),lost=!!p&&end<=5.5&&back>5.5,ready=+(back+(lost?.3:0)).toFixed(1),finish=+(ready+1).toFixed(1);
 return {end,back,lost,ready,finish,bad:finish>b,out:fmt(finish)+' s total · '+(finish>b?'Correct but late':'Correct and on time'),why:'The agent still finds the $20 mismatch. Rebuilding lost state adds 0.3 seconds and can make the same answer late.'}
 }};
TRACES[OVER]=function([t,d,p,l,b],{end,back,lost,ready,finish,bad}){
 const sec=v=>fmt(v)+' s';
 return [
 ['Why does a tool call matter?',[['Goal','Check invoice against order 42'],['Inputs','$120 invoice and an order ID'],['Success','Correct reply by '+sec(b)]],
 'Alice handles invoices. Before paying $120, she asks an AI assistant to check what the company agreed to pay. The assistant must look up the purchase order. Another user, Bob, may need the same server while it waits. Can that delay Alice’s answer?','input'],
 ['What can Alice’s agent see?',[['User A','Alice, an accounts clerk'],['Invoice','$120, linked to order 42'],['Missing input','The approved order amount'],['Time limit',sec(b)+' from the initial request']],
 'An agent is a program that calls a model, uses tools and then calls the model again. Alice supplied the invoice. The approved amount is still in a database, so a model cannot yet say whether the two match.','input'],
 ['The model asks for a record',[['Model input','Invoice and Alice’s question'],['Model output','Look up purchase order 42'],['Time on GPU','0 to '+sec(t)]],
 'A graphics processor, or GPU, runs the model. At '+fmt(t)+' seconds the model asks the agent to fetch order 42. That output is an instruction to a tool. Alice is still waiting for the answer.','compute'],
 ['The server can serve Bob',[['Tool input','Order ID 42'],['Lookup time',sec(d)],['Return time',sec(t)+' + '+sec(d)+' = '+sec(back)]],
 'While the database looks up order 42, the GPU can work for Bob. It keeps Alice’s earlier calculations in memory, in a key–value or KV cache. We protect this cache for '+fmt(l)+' seconds so the model can reuse its work when the order arrives.','compute'],
 ['Keep or evict Alice’s cache?',[['Protection ends',sec(t)+' + '+sec(l)+' = '+sec(end)],['Bob needs space',p?'At 5.5 s':'No'],['Alice’s cache',lost?'Evicted':'Still available']],
 (!p?'Nobody needs the space. Alice’s cache can stay even after its protection expires.':back<=5.5?'Alice has already returned when Bob needs space. The server keeps her active state.':t>5.5?'Alice’s first call is still running when Bob arrives. Its active cache cannot be reclaimed.':lost?'At 5.5 seconds Alice is still waiting. Her protection has ended, so the server gives the memory to Bob.':'At 5.5 seconds Alice is still protected. We assume the server can reclaim a different cache for Bob.')+' Eviction frees memory. It does not erase the invoice from the agent’s records.','decision'],
 ['The database returns $100',[['Tool output','Order 42 was approved for $100'],['Rebuild cost',lost?'0.3 s':'0 s'],['Model ready',sec(back)+(lost?' + 0.3 s':' + 0 s')+' = '+sec(ready)]],
 'Order 42 is for $100. '+(lost?'The model must process the original invoice again because Bob took the cache space. We assume this adds 0.3 seconds.':'The GPU still holds Alice’s state. It can reuse the earlier work and process just the new result.')+' The final call can proceed at '+fmt(ready)+' seconds.','compute'],
 ['What does Alice receive?',[['Reply','Invoice exceeds order by $20'],['Total time',sec(ready)+' + 1 s = '+sec(finish)],['Deadline',sec(b)+' · '+(bad?'late by '+sec(finish-b):'met')]],
 'The model compares $120 with $100 and reports a $20 discrepancy. We allow one second for this last call. At '+fmt(finish)+' seconds the answer is correct '+(bad?'but arrives after the deadline.':'and meets the deadline.')+' This is why we time the whole task.','output'],
 ['Where do the papers fit?',[['Before execution','Choose steps, models and devices'],['Between calls','Keep, move or rebuild state'],['Across requests','Test and update decisions']],
 'Alice’s request gives us three questions. Which model and device should handle each step? What should happen to cached state while a tool runs? When more logs arrive, should the server change the policy it uses?','limit']
 ]};
TRACES[ENDING]=()=>[
 ['What did the log capture?',[['Chosen model','Requested order 42'],['Alternative','Never tried on this invoice'],['Unknown','Which tool would it call?']],
 'Return to Alice’s invoice. The log records a lookup for order 42. A different model might pick the same record, ask for more detail or even read the wrong order ID. The old log cannot tell those outcomes apart.','input'],
 ['Which times can we reuse?',[['Original call','Ends at 4 s + 2 s lookup = 6 s'],['Slower call','Ends at 7 s + 2 s lookup = 9 s'],['Assumption','Same lookup and duration']],
 'Suppose only the model’s speed changes. A two-second lookup that starts at seven seconds returns at nine. We can reuse its duration, but we must recompute the queue and cache state that Alice sees at her new return time.','compute'],
 ['Which actions must run again?',[['Change','Model, prompt or tool arguments'],['Path A','Correct order, no retry'],['Path B','Wrong order, a second lookup']],
 'A different order ID can create a new tool path. Run both candidates on a sample of the same invoices and compare the predicted change with the observed retries, completion times and verified answers.','decision'],
 ['Who else loses time?',[['New arrivals','One more timely answer'],['Existing users','Two fewer timely answers'],['Net change','1 − 2 = −1']],
 'Suppose admitting Bob helps him meet his deadline but displaces two other users. Counting only Bob suggests a benefit. Across all arrivals the server delivers one fewer timely answer. Compare users who share the resource as a group.','compute'],
 ['Does the simulator rank correctly?',[['Current','Predicted and actual 100 ms'],['Candidate','Predicted 95 ms, actual 105 ms'],['Loss','105 − 100 = 5 ms']],
 'In this constructed example the simulator predicts the current policy perfectly but chooses a slower replacement. Test some rejected candidates at random as well. Otherwise we cannot see good policies the simulator discarded.','compute'],
 ['What counts as success?',[['Denominator','All arrivals, including refusals'],['Numerator','Correct answers by the deadline'],['Also report','Group delays and search cost']],
 'A system can generate more tokens or show the first token faster without solving more tasks. Count timely correct answers over every arrival. Also report the 99th percentile of delays in each user group and the GPU time spent searching.','output'],
 ['Design a fair test',[['Hold fixed','Initial state, arrivals, hardware'],['Change','One policy decision at a time'],['Measure','New paths and wrong rankings']],
 'The open question is where replay remains trustworthy. Separate the effect of changing the work an agent does from the effect of sharing memory. The Limits menu gives a concrete test for each paper.','limit']
];
