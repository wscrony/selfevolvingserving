"""Counterfactual output alarms with one pinned turn across each policy change."""
from collections import OrderedDict,deque
from heapq import heappush,heappop
import json
from statistics import median,mean
from audit import HERE, PROFILE, N, decode, run, reference_clock, milliseconds, finish

def switched(rows,seed,chosen,start,revert=None):
    """Replay simultaneous arrivals with time-triggered policy changes.

    Same call model, tie order, KV accounting, and queues as engine.run.
    Dispatch decisions already issued are never revoked. Each active job
    keeps its last assigned server at its next new dispatch after a switch.
    """
    prof=PROFILE
    n,R=len(rows),prof.replicas
    active=set()
    pinned=set()
    waiting=list(range(n))
    owner=[-1]*n
    turn=[0]*n
    prompts=[x['steps'][0][0] for x in rows]
    cache=[OrderedDict() for _ in range(R)]
    used=[0]*R
    queues=[deque() for _ in range(R)]
    busy=[0]*R
    finish=[None]*n
    events=[(0.,2,0,0,0)]
    heappush(events,(start,3,0,0,0))
    if revert is not None:
        assert revert>start
        heappush(events,(revert,4,0,0,0))
    policy=seed
    calls=[]
    pins=0
    while events:
        t=events[0][0]
        ready=[]
        while events and events[0][0]==t:
            _,kind,_,j,b=heappop(events)
            if kind>=3:
                pinned=set(active)
                policy=chosen if kind==3 else seed
            elif kind==1:
                ready.append(j)
            elif kind==0:
                assert busy[b]==1 and owner[j]==b
                busy[b]=0
                steps=rows[j]['steps']
                p,o,g,_=steps[turn[j]]
                if p+o<=prof.kv:
                    cache[b][j]=p+o
                    used[b]+=p+o
                    while used[b]>prof.kv:
                        used[b]-=cache[b].popitem(last=False)[1]
                turn[j]+=1
                if turn[j]==len(steps):
                    finish[j]=t
                    active.remove(j)
                elif g<=0:
                    ready.append(j)
                else:
                    heappush(events,(t+g,1,j,j,-1))
        while len(active)<policy.limit and waiting:
            j=waiting.pop(policy.pick(waiting,t,prompts,[0]*n))
            active.add(j)
            ready.append(j)
        for j in ready:
            p,o,g,h=rows[j]['steps'][turn[j]]
            if j in pinned:
                assert owner[j]>=0
                b=owner[j]
                pinned.remove(j)
                pins+=1
            else:
                hs=[min(cache[b].get(j,0),h) if owner[j]==b else 0 for b in range(R)]
                b=policy.route([busy[i]+len(queues[i]) for i in range(R)],hs,owner[j])
            queues[b].append(j)
        for b in range(R):
            if queues[b] and not busy[b]:
                j=queues[b].popleft()
                k=turn[j]
                p,o,g,h=rows[j]['steps'][k]
                old=owner[j]
                kept=cache[old].pop(j,0) if old>=0 else 0
                if old>=0:
                    used[old]-=kept
                hit=min(kept,h) if old==b else 0
                owner[j]=b
                pf,dc=prof.service(rows[j],k,hit)
                end=t+pf+dc
                calls.append((j,b,t,t+pf,end,o))
                busy[b]=1
                heappush(events,(end,0,j,j,b))
        if not active and not waiting:
            break
    assert all(finish) and len(calls)==sum(len(r['steps']) for r in rows)
    return dict(j=finish,calls=calls,pins=pins)

def emitted(traj,t):
    """Query only output already observed at t. Decode rate is constant."""
    return sum(min(o,max(0.,t-d)*PROFILE.dec) for _,_,_,d,_,o in traj['calls'] if d<t)

def prefix(traj,t):
    return [c for c in traj['calls'] if c[2]<t]

def alarm(base,live,start,interval):
    t=start+interval
    while t<max(live['j']):
        ref,out=emitted(base,t),emitted(live,t)
        if out+1.e-6<ref:
            return t
        t+=interval
    return None

def result(base,live,budget):
    a,b=base['j'],live['j']
    pairs=list(zip(a,b))
    return dict(full=100*(max(a)/max(b)-1),jct=100*(mean(b)/mean(a)-1),
                old=sum(x>budget for x in a),new=sum(x>budget for x in b),
                late=sum(x<=budget<y for x,y in pairs),rescue=sum(y<=budget<x for x,y in pairs),
                twice=[i for i,(x,y) in enumerate(pairs) if y>2*x],
                half=sum(x>2*y for x,y in pairs),relative=[y/x for x,y in pairs],
                pins=live['pins'])

def checks(rows,seed,chosen):
    for p,s in ((seed,float('inf')),(chosen,0)):
        trace=[]
        canonical=run(rows,list(range(N)),p,PROFILE,trace=trace)
        sim=switched(rows,seed,chosen,s)
        assert trace==sim['calls'] and canonical['j']==sim['j']
        if p==seed:
            base=sim
    return base

def evaluate(db,r,rec,start_frac,interval_frac):
    name=r['dataset']
    i=r['block']*N*2
    train=db[name][i:i+N]
    ix=r['first_eligible_index']
    rows=db[name][ix:ix+N]
    assert max(map(finish,train))<min(milliseconds(x['t']) for x in rows)
    budget=rec['budget']
    seed,chosen=map(decode,[rec['seed'],rec['candidate']])
    end=reference_clock(train)
    base=checks(rows,seed,chosen)
    start=end*start_frac
    open_loop=switched(rows,seed,chosen,start)
    assert prefix(base,start)==prefix(open_loop,start)
    alarm_time=alarm(base,open_loop,start,interval_frac*end)
    guarded=open_loop
    if alarm_time is not None:
        guarded=switched(rows,seed,chosen,start,alarm_time)
        assert prefix(guarded,alarm_time)==prefix(open_loop,alarm_time)
        assert abs(emitted(guarded,alarm_time)-emitted(open_loop,alarm_time))<1.e-5
    a=result(base,open_loop,budget)
    b=result(base,guarded,budget)
    assert a['old']==r['embargo']['old']
    return dict(dataset=name,block=r['block'],isolated=r.get('isolated',False),
                start=start,active=start<max(base['j']),alarm=alarm_time,
                seed=seed.tag(),candidate=chosen.tag(),budget=budget,seed_time=base['j'],
                unguarded=a,guarded=b)

def summary(records):
    def stats(mode):
        vals=[r[mode] for r in records]
        return dict(**{k:sum(x[k] for x in vals) for k in ['old','new','late','rescue','half','pins']},
                    twice=sum(len(x['twice']) for x in vals),
                    twice_full_nonloss=sum(len(x['twice']) for x in vals if x['full']>=-1.e-8),
                    mean_full_pct=mean(x['full'] for x in vals),mean_jct_pct=mean(x['jct'] for x in vals),
                    median_ratio=median(x for v in vals for x in v['relative']))
    def affected(mode):return {(i,j) for i,r in enumerate(records) for j in r[mode]['twice']}
    A,B=map(affected,['unguarded','guarded'])
    return dict(groups=len(records),jobs=N*len(records),switched=sum(r['active'] for r in records),
                alarms=sum(r['alarm'] is not None for r in records),
                unguarded=stats('unguarded'),guarded=stats('guarded'),
                prevented=len(A-B),created=len(B-A),persisted=len(A&B),
                never_alarm_twice=sum(len(r['guarded']['twice']) for r in records if r['alarm'] is None),
                never_alarm_new_late=sum(r['guarded']['late'] for r in records if r['alarm'] is None))

def continuous(db,records):
    """Exact breakpoint audit in the fluid decode model, performed post hoc."""
    audit=json.loads((HERE/'audit.json').read_text())
    groups=[]
    for r in records:
        if r['alarm'] is not None:
            continue
        p=next(p for p in audit['records'] if p['dataset']==r['dataset'] and p['block']==r['block'])
        x=p['first_eligible_index']
        rows=db[r['dataset']][x:x+N]
        a,b=decode(r['seed']),decode(r['candidate'])
        base=switched(rows,a,b,float('inf'))
        live=switched(rows,a,b,r['start'])
        assert prefix(base,r['start'])==prefix(live,r['start'])
        tm=sorted({r['start']}|{t for v in [base,live] for j,server,s,d,e,o in v['calls'] for t in (d,e) if t>r['start']})
        def compare(t):
            return [t,emitted(base,t),emitted(live,t)]
        curve=[compare(t) for t in tm]
        low,at=min((z-y,t) for t,y,z in curve)
        assert abs(curve[-1][2]-curve[-1][1])<1.e-5
        k=1
        points=[compare(r['start'])]
        while (k+1)*r['start']<max(live['j']):
            k+=1
            points.append(compare(k*r['start']))
        assert all(z+1.e-6>=y for t,y,z in points)
        item=dict(dataset=r['dataset'],block=r['block'],minimum_lead=low,first_minimum=at,
                  never_behind=low>=-1.e-6,breakpoints=len(curve)-1,checkpoints=points,
                  full_pct=r['guarded']['full'],severe=len(r['guarded']['twice']),
                  late=r['guarded']['late'],rescue=r['guarded']['rescue'],start=r['start'],budget=r['budget'])
        if item['never_behind']:
            item['jobs']=[]
            fifo=switched(rows,a,b._replace(order='fifo'),r['start'])
            item['fifo_full_pct']=result(base,fifo,r['budget'])['full']
            for j in r['guarded']['twice']:
                begin=[next(c[2] for c in z['calls'] if c[0]==j) for z in [base,live]]
                times=[z['j'][j] for z in [base,live]]
                item['jobs'].append(dict(job=j,prompt=rows[j]['steps'][0][0],calls=len(rows[j]['steps']),
                      begin=begin,finish=times,ratio=times[1]/times[0],at_seed_finish=compare(times[0]),
                      fifo_begin=next(c[2] for c in fifo['calls'] if c[0]==j),fifo_finish=fifo['j'][j],
                      at_budget=compare(r['budget'])))
        groups.append(item)
    still=[p for p in groups if p['never_behind']]
    return dict(columns=['time','seed_output','switched_output'],groups=groups,
                no_alarm_count=len(groups),dominant_count=len(still),
                severe=sum(p['severe'] for p in still),newly_late=sum(p['late'] for p in still),
                rescued=sum(p['rescue'] for p in still))

if __name__=='__main__':
    db=json.loads((HERE.parent/'traces.json').read_text())
    decisions=json.loads((HERE/'decisions.json').read_text())
    audit=json.loads((HERE/'audit.json').read_text())
    mapping={(key,z['block']):z for key,values in decisions.items() for z in values if z['decision']}
    table={}
    for switch,period in [(.05,.05),(.05,.01),(.05,.10),(.01,.05),(.10,.05),(.25,.05)]:
        records=[evaluate(db,r,mapping[r['dataset'],r['block']],switch,period) for r in audit['records']]
        k='%g/%g'%(switch,period)
        table[k]=summary(records)
        if k=='0.05/0.05':
            main=records
            isolated=summary([r for r in records if r['isolated']])
        print(k,table[k],flush=True)
    (HERE/'rollback.json').write_text(json.dumps(dict(summary=table,isolated=isolated,records=main,continuous=continuous(db,main)),indent=1))
