"""Sensitivity to assumed routing tie-breaks. Do not re-select after inspecting test outcomes."""
import csv,json
from statistics import median
from engine import Fleet,BASE,BLOCK,summarize
from run import HERE, load

def run(name):
    req=[]
    for line in load(name):
        x=json.loads(line)
        req.append((x['timestamp']/1000,x['input_length'],tuple(x['hash_ids'][:x['input_length']//BLOCK]),1.))
    warm=[r for r in req if r[0]<2400]
    held=[r for r in req if r[0]>=2400]
    for k in range(20):
        f=Fleet(tie_seed=8821+k)
        f.drive(warm)
        before=f.fork().drive(held,BASE)
        after=f.fork().drive(held,'Agent-C3')
        a,b=map(summarize,(before,after))
        fresh=[y for x,y in zip(before,after) if x[1]<=.8+x[4]/2040<y[1]]
        no_route=sum(y[6]>.8+y[4]/2040+1e-8 for y in fresh)
        yield dict(trace=name,seed=8821+k,mean_change_pct=round(100*(b['mean']/a['mean']-1),7),
                   old_misses=a['missed'],new_misses=b['missed'],fresh=len(fresh),no_route=no_route)

if __name__=='__main__':
    rows=[row for n in ['toolagent','conversation'] for row in run(n)]
    with (HERE/'ties.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    for name in ['toolagent','conversation']:
        for field in ('mean_change_pct','fresh','no_route'):
            x=[r[field] for r in rows if r['trace']==name]
            print(name,field,min(x),median(x),max(x))
