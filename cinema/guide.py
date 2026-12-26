"""Generate the English policy notes and link to both versions of every decision."""
from pathlib import Path
import json,re,sys
from edition import panels,papers
base=Path(__file__).resolve().parent
url="https://selfserving.streamlit.app/"
phases=['Log','Diagnose','Propose','Edit','Replay','Validate','Deploy','Observe','Repeat']
bounds={
 2:'The composer uses offline lessons to produce a plan per task. Held-out GPU tests measure the result. The paper does not report continuous online retraining.',
 4:'The searched priority rule was evaluated in simulation. The hardware comparisons cover the starting policies. The rollout and rejection tests in this walkthrough are proposals.',
 7:'Tuned weights reached a live canary. The new code in Algorithm 1 was evaluated in simulation. The two comparisons use different baselines and percentiles.',
 8:'The authors switched running policies on a synthesis cluster and measured recovery. The numbers for the two waiting jobs in our example are illustrative.'}
def clean(x):return str(x).replace('|','&#124;').replace('<','&lt;').replace('>','&gt;').replace('*','&#42;')
def clock(x):
 s=int(x);return (str(s//3600)+':' if s>=3600 else '')+f'{s//60%60:02}:{s%60:02}'
def write(ts):
 lines=['# Four ways to change a serving policy','', '[One shared failure case](failure-cases.md) · [Play the comparison](https://selfserving.streamlit.app/?compare=overview) · [Try both orders](https://selfserving.streamlit.app/?view=compare)', '',
 'Choose **Film** for Korean narration and English captions. Choose **Animation** to step through a decision without sound. In the animation, **Video here** resumes the narrated version at the same point.','',
 'The nine steps are a comparison framework for this seminar. When a paper stops before deployment, the example identifies where reported evidence ends. An example prompt illustrates inputs to the generator. It should be read as a reconstruction unless marked as a paper excerpt.','',
 '| Decision | '+' | '.join(papers[id]['name'] for id in bounds)+' |',
 '| --- | --- | --- | --- | --- |']
 for k in [-2,*range(9)]:
  row=['Citation' if k==-2 else phases[k]]
  for id in bounds:
   t=next(v[2] for v in ts if len(v)>10 and v[6]==id and v[11]==k)
   row.append(f'[{clock(t)}]({url}?loop={id}'+(f'&phase={k}' if k>=0 else '')+')')
  lines.append('| '+' | '.join(row)+' |')
 for id,statement in bounds.items():
  p=papers[id]
  lines+=['','## '+p['name'],'',f"**{p['by']}** · [{p['title']}]({p['url']})",'',statement,'']
  for phase,name in enumerate(phases):
   lines += [f'### {phase+1}. {name}','', f'[Film]({url}?loop={id}&phase={phase}) · [Animation]({url}?view=animated&loop={id}&phase={phase})','']
   for key,v in panels.items():
    if key.startswith(str(id)+':') and v['phase']==phase:
     lines += ['**'+v['title']+'**','',v['source']+' · '+v['ref'],'','| Step | State or decision |','| --- | --- |']
     lines+=['| '+clean(a)+' | '+clean(b)+' |' for a,b in v['rows']]
     lines+=['',' '.join(q[1] for q in v['say']),'']
 lines+=['## Sources in lecture order','','| Film | Citation | Paper |','| --- | --- | --- |']
 for v in ts:
  if v[7]=='cite':
   id=v[6];p=papers[id]
   lines+=[f"| [{clock(v[2])}]({url}?cite={id}) | {p['by']} | [{p['title']}]({p['url']}) |"]
 (base.parent/'policy-guide.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
 ts=json.loads((Path(sys.argv[1]) if len(sys.argv)>1 else base/'v4-timeline.json').read_text())
 assert len(ts) in (965,1046) and len(papers)==25
 write(ts)
