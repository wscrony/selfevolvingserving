"""Matched attainment, fixed workloads. Search objective held fixed."""
import csv, json, math, sys, random, statistics, bisect
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rsi'))
from audit import decode,finish,milliseconds,run,order,PROFILE,Profile,ref
from run import choose
def load(name):return json.loads((HERE/name).read_text())
def rates(data,p,profile,gaps):
    events=[]
    result=run(data,order(data,0),p,profile,realtime=gaps,trace=events)
    free=[r['t']-data[0]['t'] if gaps else 0 for r in data]
    counts=[0]*len(data)
    lat={}
    for j,_,start,dec,end,o in events:
        k=counts[j];counts[j]+=1
        assert start>=free[j]-.00001
        lat[j,k]=(end-free[j],dec+(end-dec)/o-free[j],(end-dec)/o,o)
        free[j]=end+data[j]['steps'][k][2]
    assert counts==[len(r['steps']) for r in data]
    v=[lat[key] for key in sorted(lat)]
    s={k:[j<=cut for j in result['j']] for k,cut in [('sync',900),('harness',3600),('async',28800)]}
    for k,cut in [('gitlab',30),('fast',2.5),('tol',10),('q2',600),('q3',1800)]:
        s[k]=[z[0]<cut if cut<600 else z[0]<=cut for z in v]
    if not profile.empirical:
        s['xd']=[first<2 and (n==1 or step<=.035) for e,first,step,n in v]
        s['q1']=[first<=6 and (n==1 or step<=.05) for e,first,step,n in v]
    t=result['tok']/result['full']
    if not gaps:s['batch']=[t<=86400]
    return t,result['tok'],s
def diff(l,r):
    assert len(l)==len(r)
    lost=sum(x and not y for x,y in zip(l,r));saved=sum(y and not x for x,y in zip(l,r))
    assert sum(l)+saved==sum(r)+lost
    return dict(n=len(l),old=sum(l),new=sum(r),lost=lost,saved=saved)
def evaluate(dataset,profile,gaps,train,test,d):
    a,b=decode(d['seed']),decode(d['candidate'])
    def pair(data):
        t,x,l=rates(data,a,profile,gaps)
        u,y,r=rates(data,b,profile,gaps) if a!=b else (t,x,l)
        assert x==y
        return t,u,x,l,r
    _,_,_,v,w=pair(train)
    t,u,x,l,r=pair(test)
    row=dict(block=str(dataset)+'#'+str(d['block']),n=len(test),tokens=x,old_s=t,new_s=u,
             seed=d['seed'],winner=d['candidate'],changed=a!=b,eligible=d.get('eligible',True))
    for k in l:row[k]=dict(**diff(l[k],r[k]),train_delta=sum(w[k])-sum(v[k]))
    return row
def prepare():
    data=load('../traces.json')
    decisions=load('../rsi/decisions.json')
    cutoff={(r['dataset'],r['block']):r for r in load('../rsi/audit.json')['records']}
    db=defaultdict(list)
    for name,rows in sorted(data.items()):
        fi=name.startswith('Free')
        frozen={r['block']:r for r in decisions.get(name,[])}
        ticks=[milliseconds(r['t']) for r in rows]
        for i in range(0,len(rows)-63,64):
            train=rows[i:i+32]
            r=frozen.get(i//64)
            if name not in decisions:
                a,b,_,m=choose(train,PROFILE)
                r=dict(block=i//64,seed=a.tag(),candidate=b.tag(),decision=a!=b,eligible=bool(m['validation']))
            if r is None:r=dict(block=i//64,seed=ref.tag(),candidate=ref.tag(),decision=False,eligible=False)
            def until(j):
                z=rows[j]
                return ticks[j]+milliseconds(z['wall']) if 'wall' in z else finish(z)
            first=bisect.bisect_right(ticks,max(map(until,range(i,i+32))),lo=i+32)
            if fi and r['decision']:assert first==cutoff[name,i//64]['first_eligible_index']
            if first+32>len(rows):continue
            test=rows[first:first+32]
            for gaps in [True,False]:
                timing='recorded' if gaps else 'simultaneous'
                row=evaluate(name,PROFILE,gaps,train,test,r)
                db[name,'model',timing].append(row)
                if fi:
                    db['FI all','model',timing].append(row)
                    if r['decision']:
                        db['FI changes','model',timing].append(row)
                        if cutoff[name,i//64]['isolated']:db['FI disjoint','model',timing].append(row)
                        for key,prof in [('observed',Profile(empirical=True)),('fast',Profile(pre=16000,dec=120)),('wide',Profile(replicas=4))]:
                            db['FI changes',key,timing].append(evaluate(name,prof,gaps,train,test,r))
    assert len(db['FI changes','model','recorded'])==65
    return [dict(trace=k,clock=c,timing=t,blocks=b) for (k,c,t),b in db.items()]
def optimize(rows,key):
    # Exact dynamic program for the best retrospective mix. One switch per block.
    dp={0:(0.,())}
    for i,r in enumerate(rows):
        if not r['changed']:continue
        diff=r[key]['new']-r[key]['old']
        saving=r['old_s']-r['new_s']
        tmp=dp.copy()
        for d,(z,s) in dp.items():
            if d+diff not in tmp or z+saving>tmp[d+diff][0]+1.e-10:
                tmp[d+diff]=(z+saving,s+(i,))
        dp=tmp
    return dp[0][1],max(x for d,x in dp.items() if d>=0)[1],max(dp.values())[1]
def report(g,key):
    rows=g['blocks']
    f=sum(r['old_s'] for r in rows)
    tok=sum(r['tokens'] for r in rows)
    old=sum(r[key]['old'] for r in rows)
    total=sum(r[key].get('n',r['n']) for r in rows)
    if total==0:return {}
    def plan(ids):
        use=[rows[i] for i in ids]
        new=f+sum(r['new_s']-r['old_s'] for r in use)
        lost=sum(r[key]['lost'] for r in use)
        saved=sum(r[key]['saved'] for r in use)
        return dict(changes=len(use),hits=old+saved-lost,lost=lost,saved=saved,
                    gain=100*(f/new-1),tps=tok/new)
    ids=[i for i,r in enumerate(rows) if r['changed']]
    eq,ge,mx=optimize(rows,key)
    a=dict(trace=g['trace'],timing=g['timing'],clock=g['clock'],target=key,blocks=len(rows),
           eligible=sum(r['eligible'] for r in rows),n=total,hits=old,base=tok/f,
           raw=plan(ids),gate=plan([i for i in ids if rows[i][key]['train_delta']>=0]),
           lock=plan([i for i in ids if rows[i][key]['train_delta']==0]),
           exact=plan(eq),floor=plan(ge),unconstrained=plan(mx))
    assert a['exact']['hits']==old and a['floor']['hits']>=old
    assert a['floor']['gain']>=a['exact']['gain']-1.e-8 and a['unconstrained']['gain']>=a['floor']['gain']-1.e-8
    if a['raw']['hits']>=old:assert a['floor']['gain']>=a['raw']['gain']-1e-7
    return a
def main():
    if '--collect' in sys.argv:
        raw=prepare()
        (HERE/'blocks.json').write_text(json.dumps(raw,separators=(',',':')))
    else:raw=load('blocks.json')
    for g in load('public_load_all.json'):
        if g['blocks']:raw.append(dict(g,clock='model'))
    summaries=[]
    for g in raw:
        for key in ('xd','gitlab','sync','harness','async','q1','q2','q3','batch','fast','tol'):
            if key not in g['blocks'][0]:continue
            d=report(g,key)
            if d:summaries.append(d)
    with open(HERE/'results.csv','w') as out:
        w=None
        for d in summaries:
            r={k:v for k,v in d.items() if not isinstance(v,dict)}
            for k,v in d.items():
                if isinstance(v,dict):r.update({k+'_'+a:z for a,z in v.items()})
            if not w:w=csv.DictWriter(out,r.keys(),lineterminator='\n');w.writeheader()
            w.writerow(r)
    small=[{k:({a:round(z,6) for a,z in v.items()} if isinstance(v,dict) else v) for k,v in d.items()} for d in summaries]
    (HERE/'summary.json').write_text(json.dumps(small,separators=(',',':')))
    for d in summaries:
        if d['timing']=='recorded' and d['target'] in ('gitlab','xd','sync','harness'):
            print(d['trace'],d['clock'],d['target'],d['blocks'],d['n'],d['hits'],*[f"{d[k]['hits']}/{d[k]['gain']:+.3f}" for k in ['raw','gate','lock','exact','floor','unconstrained']])
if __name__=='__main__':main()
