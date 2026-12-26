// Each method starts with a user, a task, and a reason for the serving decision.
const GUIDE={
 Murakkab:['Where should the tools run?','A video and a problem','Place each tool','A plan within the deadline','A teacher uploads a student’s video solution. The service must read the code, hear the explanation and check both against a reference. Graphics processors (GPUs) are scarce. Can the central processor (CPU) do some of this work in time?'],
 SymbioSys:['How much evidence is enough?','A question about two labs','Select steps and models','Two research dates','A reporter asks which of two labs opened first. The agent must find evidence for both dates before comparing them. A quick answer based on one source can be wrong. We will follow three ways to answer the same question.'],
 CARTA:['Why keep an old error message?','A failed software test','Keep or hide an old log','A shorter or intact prompt','A programmer asks an agent to repair a failing test. Each time the agent asks its model what to do next, it sends earlier tool results again. A long error log costs time to read. Hiding it also has a cost if the model needs it later.'],
 AgentServeSim:['Why wait for a test runner?','A request to repair code','Protect or free memory','The time to finish the job','Recall Alice waiting for a database. Here a developer wants a verified repair. The agent proposes a code change, then a separate program runs tests. While it waits, a competing job needs memory. Can a simulator predict when the developer gets an answer?'],
 OasisKV:['Which history does a token need?','A long math solution','Select stored blocks','A new token and a delay','An agent is solving a long math problem. To write the next piece of text, called a token, it may need an equation from the beginning. Its earlier attention data lives in host memory. Copying everything to the GPU for each token would take time.'],
 Tandem:['Who should resume first?','Two returning coding jobs','Pick a server and order','A queue and a waiting cost','Two coding agents return from tools. Each needs the next model call before it can continue. A router picks a server, then that server decides which call to start first. We will track how much earlier work each server can reuse.'],
 ShadowSched:['Can we test a routing change?','Questions about a contract','Compare two routing rules','A recommendation to test','An employee wants a quick answer about a contract. Two servers run copies of the same model. The operator wants to try a new way to pick a server without delaying users. Simulated copies of the traffic let us compare the two rules first.'],
 'RSI-Scale':['Can we replace a rule safely?','A burst of coding jobs','Evaluate replacement code','Switch or keep the rule','A service launches several agents to solve a coding problem. Requests arrive in bursts as the agents finish tests. The operator wants to change how it admits and places work while earlier requests are still running. What happens to those users during a switch?'],
 'SKILL-DISCO':['What can the browser repeat?','Past successful posts','Learn reusable actions','A callable browser skill','An agent repeatedly fills in the same website form. The message changes each time, but many clicks stay the same. Can prior successful visits teach it to post a new message with fewer model calls?'],
 'Agent workloads':['Why can a GPU wait for a CPU?','Three tools, two cores','Limit concurrent tools','A time for the last result','A server uses CPU cores to run tools that agents call between model requests. A core can work on one computation at a time, yet a tool waiting for data may occupy no core. We compare two mixes of work before setting a limit.'],
 Mosaic:['Where is the useful evidence?','A long document','Split work across devices','One combined result','A reader asks for a number near the start of a long document. The model has several attention heads, parallel computations that look back at earlier tokens. Some need distant evidence, while others use recent text. The server must divide that work.'],
 EvoRoute:['What can past answers teach us?','A new request and history','Choose a model','An answer and feedback','A service can send a request to any of several models. It sees the cost and quality of the selected answer. It usually never sees how the other models would have answered. How should it balance using past successes with trying alternatives?'],
 SHADOWPREFILL:['Can a verifier start early?','A code review in progress','Use spare GPU time','A partly prepared verifier','One model reviews a proposed code change. A second model may check the same text. Each needs its own cached computations. If the second model can start reading early, it may answer sooner, but the service could also waste that work.'],
 'Unified AI Gateway':['Where should a chat resume?','A user changes location','Compare model and site','A route and a startup time','A traveler continues a conversation on a new connection. A nearby server can respond quickly but lacks the saved context. A remote server already has it. The gateway must decide whether to move state, rebuild it or leave the conversation where it is.']
};
const STACK=D.filter(d=>d.key==='Layer map'),opening=TRACES[OVER];
TRACES[OVER]=(...args)=>[...opening(...args),
 ['The five serving layers',[['Read across','Compare decisions at the same layer'],['Read down','Follow one system across layers']],'Start at the top with the work the agent asks for. Control selects requests and servers. The runtime executes the model. The cache holds prior work. Hardware supplies processors and memory. Read down CARTA’s column to see how a text edit reaches the cache.','map'],
 ['Related techniques',[['Decision','The layer a policy changes'],['Signal','The information it reads']],'Read across the KV state row. Mosaic splits stored data across processors. OasisKV fetches selected blocks. ShadowPrefill prepares state before a possible switch. They touch the same resource for different reasons. Select a paper name to follow its example.','map']];
for(const [k,[name,a,b,c,note]] of Object.entries(GUIDE)){
 const previous=TRACES[k];
 TRACES[k]=(...params)=>[[name,[['Input',a],['Decision',b],['Output',c]],note,'context'],...previous(...params)]}
function mapView(n){
 const d=STACK[n];
 return '<div class="stackView"><div class="mapBar">'+STACK.map((m,i)=>'<button class="'+(n===i?'current':'')+'" data-map="'+i+'">'+['Core methods','Related techniques','Background analogies'][i]+'</button>').join('')+'<span>'+(n<2?'Choose a paper name. A dash means no direct decision.':'Proposed links to earlier work.')+'</span></div><table class="mapTable">'+d.rows.map((row,h)=>'<tr>'+row.map((v,q)=>{
 let k=({'Relay R6':'Relay','CPU study':'Agent workloads','ShadowPrefill':'SHADOWPREFILL','Gateway':'Unified AI Gateway'})[v]||v,id=COURSE.findIndex(x=>x[0]===k);
 return '<td class="'+(q===0?'rowName':v==='—'?'empty':'')+'">'+(h===0&&id>=0?'<button data-chapter="'+id+'">'+E(v)+'</button>':E(v))+'</td>'}).join('')+'</tr>').join('')+'</table><div class="mapNote">'+E(d.result)+'</div></div>'}
function evidenceTag(c,z){
 const k=c.key,n=z.n-(GUIDE[k]?1:0);
 if(z.kind==='map')return 'Our analysis · Layer map';
 if(z.kind==='context')return 'Our teaching scenario';
 if(z.kind==='compare')return k==='OasisKV'?'Our comparison · Paper data':'Our teaching example';
 if(k===OVER)return n===7?'Our analysis':'Teaching example · Assumed inputs';
 if(k===ENDING)return 'Our analysis · Proposed tests';
 if(k==='Relay')return ['Our experiment · R6 setup','Our experiment · R6 arithmetic','Our illustration · R6 eviction','Our experiment · R6 GPU','Our experiment · R6 GPU','Our experiment · R14 GPU','Our simulation · R14'][n];
 const codes={CARTA:'EEEEEEEEEEEM',Murakkab:'EEEEEEEEEMEM',SymbioSys:'EMMMPMEEEEEM',AgentServeSim:'EEEEEEEEEESA',ShadowSched:'EMMMEEEEEPP','RSI-Scale':'EMMEEEEEMEEP',OasisKV:'EEEMEEEEMA',Tandem:'EEEEEEEEEM','SKILL-DISCO':'EEEEEM','Agent workloads':'EEEEPA',Mosaic:'EEEEEA',EvoRoute:'EEEEEA',SHADOWPREFILL:'EEEEMP','Unified AI Gateway':'EEEEEE'};
 if(k==='OasisKV'&&[0,1,2,8].includes(n))return 'Our example · Paper data';
 if(codes[k])return ({E:'Our example · Paper method',M:'Paper + our explanation',P:'Paper result',A:'Our analysis',S:'Paper simulation'})[codes[k][n]]||'Our teaching example';
 if(z.kind==='limit')return 'Our analysis · Transfer test';
 return 'Paper + teaching example'
}

// Point to the reference that supports this particular step.
function referencePage(c,z){
 const n=z.n;
 const pages={
  [OVER]:{7:5,9:6,10:7},
  Murakkab:{10:15},
  SymbioSys:{2:18,3:18,4:18,6:18,7:18,8:18,12:20},
  CARTA:{7:11,8:12,9:10,10:10,11:10,12:13},
  AgentServeSim:{2:25,3:25,7:25,9:25,11:23,12:25},
  OasisKV:{1:38,2:38,3:38,9:38,11:38},
  Tandem:{10:42},
  ShadowSched:{11:28,12:45},
  'RSI-Scale':{2:30,3:30,8:30,9:30,10:30,11:32,12:32},
  'SKILL-DISCO':{6:34},
  [ENDING]:{3:47,4:45,5:47,6:48},
  Relay:{3:50,4:51}
 };
 return pages[c.key]?.[n]||c.slide
}
