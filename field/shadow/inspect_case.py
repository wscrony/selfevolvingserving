"""Extract a four-way routing decision for the largest new miss in the main replay."""
from engine import Fleet,BASE, BLOCK
from run import HERE, load
from random import Random
import csv,json

def witness(name):
    row=next(r for r in csv.DictReader((HERE/'routing.csv').open())
             if r['trace']==name and r['speed']=='16000' and r['incumbent']==BASE and r['condition']=='matched')
    req=[]
    rng=Random(2612)
    for line in load(name):
        x=json.loads(line)
        req.append((x['timestamp']/1000,x['input_length'],tuple(x['hash_ids'][:x['input_length']//BLOCK]),rng.random()))
    live=Fleet()
    live.drive([r for r in req if r[0]<2400])
    held=[r for r in req if r[0]>=2400]
    index=next(j for j,r in enumerate(held) if r[0]==float(row['case_arrival']) and r[1]==int(row['case_tokens']))
    t,n,ids,_ = held[index]
    def detail(policy):
        f=live.fork()
        f.drive(held[:index],policy)
        routes=[]
        for i,s in enumerate(f.slots):
            s.reveal(t)
            wait=max(0,s.free-t)
            hit=s.hit(ids)
            duration=.02+(n-hit)/f.speed
            routes.append(dict(server=i+1,queued_including_active=len(s.pending),prefix_tokens=hit,
                wait=round(wait,7),prefill=round(duration,7),ttft=round(wait+duration,7)))
        chosen=f.route(held[index],policy,0,1)
        assert abs(chosen[1]-routes[chosen[5]]['ttft'])<1e-6
        return dict(policy=policy,selected=chosen[5]+1,routes=routes)
    old,new=detail(BASE),detail(row['candidate'])
    assert abs(new['routes'][new['selected']-1]['ttft']-float(row['case_after']))<1e-6
    assert abs(old['routes'][old['selected']-1]['ttft']-float(row['case_before']))<1e-6
    return dict(trace=name,arrival_seconds=t,prompt_tokens=n,ttft_budget=round(.8+n/2040,7), 
                held_index_from_zero=index,baseline=old,candidate=new)

if __name__=='__main__':
    (HERE/'witness.json').write_text(json.dumps([witness(n) for n in ['toolagent','conversation']],indent=2)+'\n')
