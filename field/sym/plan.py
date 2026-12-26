"""A separate controlled ablation of plan timing over the common request traces."""
from collections import OrderedDict, deque
from functools import lru_cache
from heapq import heappop, heappush
import hashlib
import json
import math
from random import Random
from statistics import fmean
import time
from run import HASH, HERE, SRC, source, guards

NAME = 'stage2/serving_state.py'
HASH[NAME]='d8e9e7dba582d61ffe8079c3035997e45e87946473a9d2807b9b8ef83eb28b95'
POOLS=('L','Lp')
REFS={p:dict(ttft_s=.02,s_per_tok=1/80) for p in POOLS}
# Equal capabilities, identical speeds. Isolate staleness without fabricating quality labels.
ANN=dict(template_class='large',movable=True,tokens={'large':{'in':0,'out':512}})


def pricing():
    choose=guards()[1]
    env=source(NAME,['snapshot','band','build'],{'time':time},['DEFAULT_SPEC','POOL_DESC'])
    env['POOLS']=POOLS
    env['POOL_DESC']['Lp']=env['POOL_DESC']['L']
    spec={**env['DEFAULT_SPEC'],'inflight_slope':{p:env['DEFAULT_SPEC']['inflight_slope']['L'] for p in POOLS}}
    @lru_cache(maxsize=4096)
    def price(q0,q1):
        pools={p:dict(replicas=[dict(gw_inflight=min(q,1),waiting=max(q-1,0))])
               for p,q in zip(POOLS,[q0,q1])}
        rows=env['build']({'pools':pools},refs=REFS,spec=spec)
        snap={'slowdown':{r['pool']:r['slowdown_x'] for r in rows}}
        d=choose(ANN,REFS,{'large':'L','large_peer':'Lp'},snap,{},False)
        return int(d['chosen_pool']=='Lp')
    return price


def service(p,o,h):
    return .02+(p-h)/4000+o/80


def replay(jobs,starts,price,policy='once',capacity=128000,fixed=False):
    # For equal timestamps finish all work before releasing new calls.
    events=[]
    queues=[deque(),deque()]
    cache=[OrderedDict(),OrderedDict()]
    sizes=[0,0]
    last={}
    end={}
    served=reused=moved=0
    spent=wait=0.
    for j,t in enumerate(starts):
        heappush(events,(t,1,j,0,-1))

    def begin(t,pool):
        nonlocal wait,spent,reused,served
        j,k,ready=queues[pool][0]
        p,o,_,h=jobs[j]['steps'][k]
        entry=cache[pool].pop(j,None)
        if entry:
            sizes[pool]-=entry[1]
        hit=min(entry[1],p,h) if entry and entry[0]==k-1 else 0
        dur=jobs[j]['observed'][k] if fixed else service(p,o,hit)
        wait+=t-ready
        spent+=dur
        reused+=hit
        served+=1
        heappush(events,(t+dur,0,j,k,pool))

    while events:
        t,arrival,j,k,pool=heappop(events)
        if arrival:
            if policy=='round':
                pool=j%2
            elif k and policy=='once':
                pool=last[j]
            else:
                pool=price(len(queues[0]),len(queues[1]))
            moved+=int(k>0 and last[j]!=pool)
            last[j]=pool
            queues[pool].append((j,k,t))
            if len(queues[pool])==1:
                begin(t,pool)
        else:
            p,o,gap,h=jobs[j]['steps'][k]
            assert queues[pool].popleft()[:2]==(j,k)
            # Whole sessions parked, no cross-task reuse. The earlier replica may retain
            # stale KV until eviction but is never credited for skipped steps.
            if p+o<=capacity:
                cache[pool][j]=(k,p+o)
                sizes[pool]+=p+o
                while sizes[pool]>capacity:
                    _,(_,n)=cache[pool].popitem(last=False)
                    sizes[pool]-=n
            if queues[pool]:
                begin(t,pool)
            if k+1<len(jobs[j]['steps']):
                heappush(events,(t+gap,1,j,k+1,-1))
            else:
                end[j]=t-starts[j]
    assert len(end)==len(jobs) and served==sum(len(x['steps']) for x in jobs)
    assert all(v>0 for v in end.values()) and wait>=0
    gaps=sum(s[2] for x in jobs for s in x['steps'][:-1])
    assert math.isclose(sum(end.values()),wait+spent+gaps,abs_tol=1e-5,rel_tol=1e-7)
    data=dict(mean=round(fmean(end.values()),3),p95=round(sorted(end.values())[math.ceil(.95*len(end))-1],3),
              queue=round(wait/len(jobs),3),service=round(spent/len(jobs),3),migrations=moved,reuse=reused)
    return data,end


def clocks(jobs):
    work=sum(service(p,o,h) for x in jobs for p,o,_,h in x['steps'])
    starts=[x['t']-jobs[0]['t'] for x in jobs]
    yield 'observed',starts,128000,False
    if starts[-1]:
        for label,load in [('low',.65),('high',1.2)]:
            s=[t/starts[-1]*work/(2*load) for t in starts]
            yield label,s,128000,False
        yield 'no_cache',s,0,False
        if all(len(x.get('observed',[]))==len(x['steps']) and min(x['observed'])>0 for x in jobs):
            yield 'fixed_wall',s,128000,True
    for seed in range(5):
        rng=Random(seed)
        s=[0.]
        for _ in jobs[1:]:
            s.append(s[-1]+rng.expovariate(1))
        yield 'poisson'+str(seed),[t/s[-1]*work/(2*1.2) for t in s],128000,False


def main():
    price=pricing()
    assert price(0,0)==0 and price(4,0)==1 and price(0,4)==0
    raw=(HERE.parent/'traces.json').read_bytes()
    results={}
    for key,rows in sorted(json.loads(raw).items()):
        if len(rows)<8:
            continue
        jobs=rows[min(30,len(rows)//4):]
        out=results[key]=dict(n=len(jobs),calls=sum(len(j['steps']) for j in jobs),schedules={})
        for label,starts,capacity,fixed in clocks(jobs):
            m=out['schedules'][label]={}
            for policy in ['once','refresh','round']:
                a,t=replay(jobs,starts,price,policy,capacity,fixed)
                if policy=='once':
                    ref=t
                a['delta_pct']=round(100*(sum(t.values())/sum(ref.values())-1),3)
                a['faster_20']=sum(t[j]<.8*ref[j] for j in t)
                a['slower_20']=sum(t[j]>1.2*ref[j] for j in t)
                m[policy]=a
        print('PLAN',key,len(jobs),{n:v['refresh']['delta_pct'] for n,v in out['schedules'].items()})
    result={'author':SRC,'traces_sha256':hashlib.sha256(raw).hexdigest(),'results':results}
    (HERE/'plan.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    main()
