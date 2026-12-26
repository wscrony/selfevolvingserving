"""Diagnose the sign change. Keep the original data and choice fixed."""
from sweep import *
import numpy as np
from itertools import combinations
def detail(rows,p,gap):
    data=[dict(v,t=round(gap*(v['t']-rows[0]['t']),6)) for v in rows]
    tr=[]
    result=run(data,order(data,0),p,Profile(empirical=True),realtime=True,trace=tr)
    free=[v['t']-data[0]['t'] for v in data]
    wait=[0.]*len(data)
    steps=[0]*len(data)
    hits=0
    for j,_,start,_,end,_ in tr:
        assert start>=free[j]-1e-6
        wait[j]+=start-free[j]
        hits+=end-free[j]<30
        free[j]=end+data[j]['steps'][steps[j]][2]
        steps[j]+=1
    for j,v in enumerate(data):
        assert abs(sum(v['observed'])+sum(x[2] for x in v['steps'])+wait[j]-result['j'][j])<.01
    return [result['tok'],result['tok']/result['full'],len(data),len(tr),hits,sum(x<=900 for x in result['j']),sum(x<=3600 for x in result['j']),sum(result['start']),sum(wait),sum(x*y for x,y in zip(wait,steps))]
def summary(x):
    a,s,n,c,g,z,h,start,total,weighted=x
    return dict(tokens=int(a),seconds=s,tps=a/s,jobs=int(n),calls=int(c),call30=int(g),turn900=int(z),turn3600=int(h),start=start/n,wait=total/n,more=(total-start)/n,weighted=weighted/c)
def audit():
    out={}
    raw=[]
    for r,rows,(a,b) in intervals:
        raw.append([detail(rows,p,1.) for p in [a,b,b._replace(order=a.order),b._replace(limit=a.limit),b._replace(placement=a.placement,cap=a.cap)]])
    data=np.array(raw,dtype=float)
    out['at_recorded_gaps']={k:summary(x) for k,x in zip(['seed','winner','restore_order','restore_limit','restore_route'],data.sum(axis=0))}
    fresh=[i for i,(r,_,_) in enumerate(intervals) if r['isolated']]
    out['disjoint']={k:summary(x) for k,x in zip(['seed','winner'],data[fresh].sum(axis=0))}
    b=np.random.default_rng(2601).integers(65,size=(2000,65))
    samples=data[b].sum(1)
    out['sensitivity']={k:np.percentile(vals,[2.5,50,97.5]).tolist() for k,vals in
        [('full_pct',100*(samples[:,0,1]/samples[:,1,1]-1)),
         ('call_delta',100*(samples[:,1,4]-samples[:,0,4])/samples[:,0,3]),
         ('turn_delta',100*(samples[:,1,5]-samples[:,0,5])/samples[:,0,2])]}
    return out
def other():
    out=[]
    for d in load('capacity.json'):
        for target in ('gitlab','xd'):
            grid=[]
            for r in d['curve']:
                v=dict(calls=d['n'],gap=r['gap'])
                for name,k in [('seed','old'),('winner','new')]:
                    v[name+'_tokens']=d['tokens']
                    v[name+'_seconds']=r[k+'_s']
                    v[name+'_gitlab']=r[target][k]
                grid.append(v)
            for goal in [.90,.95,.99]:
                a,b=[operating(grid,'gitlab',goal,k) for k in ('seed','winner')]
                out.append(dict(trace=d['trace'],target=target,goal=goal,seed=a,winner=b,
                         matched_pct=100*(b['rate']/a['rate']-1) if a and b else None))
    return out
def tests():
    rows=load('blocks.json')
    for g in rows:
        for r in g['blocks']:
            for k,v in r.items():
                if isinstance(v,dict):
                    assert 0<=v['new']==v['old']+v['saved']-v['lost']<=v['n']
    for g in [next(d for d in rows if d['trace']=='FI changes' and d['clock']==c) for c in ['observed','model']]:
        for k in ('sync','gitlab'):
            r=g['blocks'][:12]
            eq,ge,m=optimize(r,k)
            def score(ids):return sum(r[i]['old_s']-r[i]['new_s'] for i in ids)
            a=[(sum(r[i][k]['new']-r[i][k]['old'] for i in ids),score(ids)) for n in range(13) for ids in combinations(range(12),n)]
            assert abs(score(eq)-max(z for d,z in a if d==0))<1e-7
            assert abs(score(ge)-max(z for d,z in a if d>=0))<1e-7
            assert abs(score(m)-max(z for d,z in a))<1e-7
if __name__=='__main__':
    tests()
    d=audit()
    d['external']=other()
    (HERE/'diagnosis.json').write_text(json.dumps(d,indent=2))
    print(d['at_recorded_gaps'],d['sensitivity'])
    print([(r['target'],r['goal'],r['matched_pct']) for r in d['external'] if r['seed'] and r['winner']])
