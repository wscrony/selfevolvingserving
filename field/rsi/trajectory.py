"""Build the cumulative-output plot for the recorded July counterexample."""
from rollback import HERE, switched, decode, emitted
import json
db=json.loads((HERE.parent/'traces.json').read_text())
raw=json.loads((HERE/'rollback.json').read_text())
audit=json.loads((HERE/'audit.json').read_text())
a=next(x for x in raw['records'] if x['block']==7 and x['dataset']=='FreeInference-07')
cut=next(x['first_eligible_index'] for x in audit['records'] if x['block']==7 and x['dataset']==a['dataset'])
rows=db[a['dataset']][cut:cut+32]
policies=[decode(a[k]) for k in ['seed','candidate']]
r=[switched(rows,*policies,t) for t in [float('inf'),a['start']]]
assert r[0]['j']==a['seed_time']
times=sorted({0,a['start'],a['budget'],r[0]['j'][6],r[1]['j'][6]}|{t for walk in r for j,b,s,u,v,o in walk['calls'] for t in [u,v]})
curve=[[t,emitted(r[0],t),emitted(r[1],t)] for t in times]
assert min(y-x for t,x,y in curve)>-1e-6
assert any(int(t)==697 and round(x)==6888 and round(y)==12559 for t,x,y in curve)
(HERE/'trajectory.json').write_text(json.dumps([[round(x,5) for x in r] for r in curve],separators=(',',':')))
print(len(curve),curve[-1])
