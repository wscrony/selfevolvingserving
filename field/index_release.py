"""Write the chapter index only from the verified, muxed lecture timing."""
from pathlib import Path
import json, re, sys
home=Path(__file__).resolve().parent.parent
test='--test' in sys.argv
timeline=home/('release5/timeline.json' if test else 'cinema/v5-timeline.json')
tl=json.loads(timeline.read_text())
def clock(x):
    t=int(x)
    return (str(t//3600)+':' if t>=3600 else '')+f'{t//60%60:02d}:{t%60:02d}'
study=[r for r in tl if len(r)==13 and r[11]==-4]
assert len(study)==99 and len(tl)==1145
start=study[0][2]
duration=study[-1][3]-start
site='https://selfserving.streamlit.app/'
release='https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v5/'
s=(home/'README.md').read_text()
s=re.sub('msra26-ko-v4/(?=MSRA26|timeline)','msra26-ko-v5/',s)
s=s.replace('**2:14:18**',f'**{clock(tl[-1][3])}**').replace('1,046 captions','1,145 captions')
s=s.replace('The new comparison adds 27 animated scenes','Chapter 46 adds 27 comparison scenes and 33 experiment scenes')
for k in (49,53):
 t=next(r[2] for r in tl if r[0]==k)
 s=re.sub(r'\[[0-9:]+\](?=\(https://selfserving.streamlit.app/\?slide='+str(k)+r'\))','['+clock(t)+']',s)
targets=[
 ('field','Experimental design','overview'),
 ('field-symbio','SymbioSys and held-out grades','symbio'),
 ('field-agent','AgentServeSim and scheduling pressure','agent'),
 ('field-shadow','ShadowSched and infeasible routes','shadow'),
 ('field-rsi','RSI-Scale and later workloads','rsi'),
 ('field-lengths','Initial prompt length and waiting','lengths'),
 ('field-audit','Five failures under the same test','transfer'),
 ('field-rollback','A 6.86× slowdown without an aggregate alarm','rollback'),
 ('field-gpu','RTX 4090 measurements','gpu'),
 ('field-close','Research question','overview')]
table='''## Experiments on recorded workloads

**[Watch the '''+clock(duration)+''' study]('''+site+'''?compare=field)** · [Experiment MP4]('''+release+'''Trace-study-ko.mp4) · [Inspect the results]('''+site+'''?view=study&tab=overview) · [Protocols](field/) · [Code and results ZIP]('''+release+'''Trace-study-code-and-results.zip) · [Paired GPU calls](field/gpu/calls.csv)

Our tests use pinned author functions for SymbioSys, independent implementations of key decisions for the other three papers, and a separate one-GPU timing study. These measurements do not reproduce four complete production deployments. The deadline budgets and cumulative rollback test are ours.

| Segment | Lecture | Short film | Results |
|---|---:|---:|---|
'''
for key,name,tab in targets:
 t=next(r[2] for r in study if r[12]==key)
 print(key,clock(t),clock(t-start))
 table+=f'| {name} | [{clock(t)}]({site}?compare={key}) | {clock(t-start)} | [Explore]({site}?view=study&tab={tab}) |\n'
table+='\n## Controlled example\n\n'
if '## Experiments on recorded workloads' not in s:s=s.replace('**[Play the 12:21 comparison]',table+'**[Play the 12:21 comparison]')
print('LENGTH',clock(duration),clock(tl[-1][3]))
(home/('release5/readme-test.md' if test else 'README.md')).write_text(s)
