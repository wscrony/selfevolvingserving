"""What changed in the policy score? Vary one indicator from the chosen score."""
import csv,json
from pathlib import Path
from random import Random
from engine import Fleet,BASE,WEIGHTS,summarize, BLOCK
from run import HERE, load

def run(name):
    req=[]
    rng=Random(2612)
    for line in load(name):
        x=json.loads(line)
        req.append((x['timestamp']/1000,x['input_length'],tuple(x['hash_ids'][:x['input_length']//BLOCK]),rng.random()))
    live=Fleet()
    live.drive([r for r in req if r[0]<2400])
    held=[r for r in req if r[0]>=2400]
    # No tuning after observing holdout results. These are explanatory comparisons only.
    runs={BASE:WEIGHTS[BASE], 'Agent-C3':WEIGHTS['Agent-C3'],
          'remove_work':(30,0,0,30),'remove_busy':(30,0,20,0),
          'remove_prefix':(0,0,20,30),'restore_queue_count':(30,20,20,30)}
    baseline=live.fork().drive(held,BASE)
    for policy,weights in runs.items():
        WEIGHTS[policy]=weights
        rows=live.fork().drive(held,policy)
        fresh=[y for x,y in zip(baseline,rows) if x[1]<=.8+x[4]/2040<y[1]]
        no_route=sum(r[6]>.8+r[4]/2040+1e-8 for r in fresh)
        result=summarize(rows)
        yield dict(trace=name,setting=policy,weights='|'.join(map(str,weights)),
                   new_misses=len(fresh),new_no_route=no_route,**result)

if __name__=='__main__':
    rows=[row for key in ['toolagent','conversation'] for row in run(key)]
    with (HERE/'ablation.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in r.items()})
