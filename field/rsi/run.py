"""Prespecified paired tests. Run from the repository root with python field/rsi/run.py."""
from engine import *
from pathlib import Path
from statistics import mean,median
import json,csv,random,math,hashlib
from dataclasses import replace
BASE=Path(__file__).resolve().parent
ref=Policy(12,'fifo','queue')
seeds=[ref,Policy(6,'fifo','stick'),Policy(8,'fifo','hybrid',4)]
def pct(xs,p=.90):return sorted(xs)[math.ceil(p*len(xs))-1]
def order(rows,s):
    seq=list(range(len(rows)))
    if s:random.Random(26881+s).shuffle(seq)
    return seq
def choose(train,prof):
    # Use a common fixed warm-up and scoring clock across all policies / orders.
    control=run(train,order(train,0),ref,prof)
    end=control['tok']/control['full']
    def score(pol,fold):
        outcomes=[]
        for seed in ([1,2] if not fold else [3,4,5,6]):
            sim=run(train,order(train,seed),pol,prof,(.05*end,(.30 if not fold else .50)*end))
            outcomes.append(sim)
        return outcomes
    def evaluate(pool,fold):
        trials={p:score(p,fold) for p in pool}
        result={}
        for p,x in trials.items():
            if not all(y['sustained'] and y['rate']>0 for y in x+trials[ref]):continue
            ratios=[u['rate']/v['rate'] for u,v in zip(x,trials[ref])]
            result[p]=dict(fit=fitness(ratios),ratios=ratios,queue=mean(y['queue'] for y in x),
                           miss=mean(sum(j>threshold for j in y['j'])/len(train) for y in x))
        return result
    threshold=pct(control['j'])
    # Grammar rewrites admission rank, cap and routing using diagnostics.
    routes=['queue','stick','hybrid','tier'] if control['moves'] or control['evicts'] else ['queue','stick']
    grammar=[Policy(limit,kind,placement,4 if placement=='tier' else 99)
       for kind in ['fifo','short','long'] for limit in [4,8,16] for placement in routes]
    a=evaluate(list(dict.fromkeys(seeds+grammar)),False)
    top=sorted([p for p in a if p not in seeds],key=lambda p:-a[p]['fit'])[:6]
    b=evaluate(seeds+top,True)
    seed=max([p for p in seeds if p in b],key=lambda p:b[p]['fit'],default=ref)
    winners=[p for p in top if p in b and min(b[p]['ratios'])>=1 and b[p]['fit']>b[seed]['fit']]
    promoted=max(winners,key=lambda p:b[p]['fit'],default=seed)
    safer=max([p for p in winners if b[p]['miss']<=b[seed]['miss']],key=lambda p:b[p]['fit'],default=seed)
    return seed,promoted,safer,dict(search=len(a),eligible=len(b),window=[.05*end,.50*end],
        validation={p.tag():v for p,v in b.items()},base=seed.tag(),selected=promoted.tag(),guard=safer.tag(),
        thresholds=[pct(control['j'],p) for p in [.5,.75,.90,.95]])
def compare(batches,base,selected,prof,thresholds,seed=0,live=False,swap=False,switch_time=None):
    result=[]
    for block in batches:
        line=order(block,seed if not live else 0)
        l=run(block,line,base,prof,realtime=live)
        r=run(block,line,selected if not swap else base,prof,realtime=live,
              switch=(switch_time,selected) if swap else None)
        assert l['tok']==r['tok'] and l['calls']==r['calls']
        result.append((l,r,block))
    def summarize(which):
        xs=[x[which] for x in result]
        j=[v for x in xs for v in x['j']]
        return dict(mean=mean(j),p95=pct(j,.95),p99=pct(j,.99),
            full=sum(x['tok'] for x in xs)/sum(x['tok']/x['full'] for x in xs),
            t90=sum(x['tok'] for x in xs)/sum(x['tok']/x['t90'] for x in xs),
            reuse=mean(x['reuse'] for x in xs),motion=sum(x['moves'] for x in xs),
            wait=mean(v for x in xs for v in x['start']),queue=mean(x['queue'] for x in xs))
    a,b=map(summarize,[0,1])
    rows=[(i,k,v,w,u,z,job) for i,(l,r,block) in enumerate(result) for k,(v,w,u,z,job) in
          enumerate(zip(l['j'],r['j'],l['start'],r['start'],block))]
    def count(cut):
        return dict(old=sum(v>cut for _,_,v,w,*_ in rows),new=sum(w>cut for _,_,v,w,*_ in rows),
                    lost=sum(v<=cut<w for _,_,v,w,*_ in rows),saved=sum(w<=cut<v for _,_,v,w,*_ in rows))
    def case(row):
        i,k,v,w,u,z,j=row
        return dict(block=i,index=k,before=v,after=w,started=[u,z],turns=len(j['steps']),
                    tokens=sum(s[1] for s in j['steps']),prompt=j['steps'][0][0])
    loss=[row for row in rows if row[2]<=thresholds[2]<row[3]]
    changes=[100*(y['t90']/x['t90']-1) for x,y,_ in result]
    return dict(n=len(rows),calls=sum(x['calls'] for x,y,z in result),a=a,b=b,
        gain=100*(b['t90']/a['t90']-1),full_gain=100*(b['full']/a['full']-1),
        misses=[count(t) for t in thresholds],twice=sum(w>2*v for _,_,v,w,*_ in rows),
        half=sum(v>2*w for _,_,v,w,*_ in rows),slower20=sum(w>1.2*v for _,_,v,w,*_ in rows),
        faster20=sum(v>1.25*w for _,_,v,w,*_ in rows),
        long_wait=sum(w>4*v for _,_,v,w,*_ in rows),by_batch=changes,
        worst=case(max(loss,key=lambda row:row[3]-row[2])) if loss else None)
def experiment(name,rows,prof=Profile(),size=32):
    train=rows[:size]
    test=rows[size:]
    batches=[test[i:i+size] for i in range(0,len(test),size) if i+size<=len(test)]
    seed,p,guard,meta=choose(train,prof)
    def pair(profile=prof,candidate=p,idx=0,live=False,swap=False,base=seed):
        return compare(batches,base,candidate,profile,meta['thresholds'],idx,live,swap,meta['window'][1]/2)
    main=pair()
    scenarios=dict(primary=main,guard=pair(candidate=guard),natural=pair(live=True),
        switch=pair(swap=True),nocache=pair(replace(prof,reuse=False)),
        wide=pair(replace(prof,kv=512000)),parallel=pair(replace(prof,streams=4)),remove_done=pair(replace(prof,remove_done=True)),
        fifo=pair(candidate=p._replace(order='fifo')),ref=pair(base=ref),
        no_gap=pair(replace(prof,gap_scale=0)),longer=pair(replace(prof,dec=40)))
    if 'Free' in name:
        scenarios['observed']=pair(replace(prof,empirical=True))
    perm=[pair(idx=i+10) for i in range(20)]
    fields=['gain','full_gain','slower20','twice','half']
    spread={k:[min(q[k] for q in perm),median(q[k] for q in perm),max(q[k] for q in perm)] for k in fields}
    return dict(meta=meta,n=len(rows),block=size,omitted=len(test)%size,permutation=spread,scenarios=scenarios)

if __name__=='__main__':
    datasets=json.loads((BASE.parent/'traces.json').read_text())
    out={}
    for name,rows in datasets.items():
        if len(rows)<64:continue
        r=out[name]=experiment(name,rows)
        v=r['scenarios']['primary'];m=r['meta']
        print(name,len(rows),m['base'],m['selected'],v['n'],round(v['gain'],2),round(v['full_gain'],2),
              round(100*(v['b']['mean']/v['a']['mean']-1),2),v['misses'][2],v['twice'],v['half'],flush=True)
    (BASE/'summary.json').write_text(json.dumps(out,indent=1))
    with (BASE/'runs.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow('dataset condition baseline candidate tasks calls throughput90_change_pct drain_change_pct mean_before mean_after p95_before p95_after budget_s missed_before missed_after newly_late rescued more_than_twice_as_slow more_than_twice_as_fast'.split())
        for k,r in out.items():
            for s,v in r['scenarios'].items():
                m=r['meta'];p=m['selected']
                if s=='guard':p=m['guard']
                if s=='fifo':p=Policy(*p.split('/'))._replace(order='fifo').tag()
                w.writerow([k,s,m['base'] if s!='ref' else ref.tag(),p,v['n'],v['calls'],v['gain'],v['full_gain'],
                   v['a']['mean'],v['b']['mean'],v['a']['p95'],v['b']['p95'],m['thresholds'][2],*v['misses'][2].values(),v['twice'],v['half']])
