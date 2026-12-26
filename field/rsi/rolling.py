"""Rolling disjoint calibration and transfer blocks with fixed policy controls."""
from run import *
import numpy as np
def evaluate(name,rows):
    records=[]
    for i in range(0,len(rows)-63,64):
        train=rows[i:i+32];test=rows[i+32:i+64]
        prof=Profile()
        seed,p,guard,meta=choose(train,prof)
        diag=meta['validation']
        if not diag:continue
        def call(cand,profile=prof,natural=False):
            return compare([test],seed,cand,profile,meta['thresholds'],live=natural)
        controls={'default':call(p),'guard':call(guard),'natural':call(p,prof,True),
               'no_rank':call(p._replace(order='fifo')),
               'no_route':call(p._replace(placement=seed.placement,cap=seed.cap)),
               'no_limit':call(p._replace(limit=seed.limit)),
               'wide':call(p,replace(prof,kv=512000)),'no_cache':call(p,replace(prof,reuse=False))}
        if name.startswith('Free'):
            controls['fixed_api_times']=call(p,replace(prof,empirical=True))
            controls['fixed_api_natural']=call(p,replace(prof,empirical=True),True)
        records.append(dict(block=i//64,seed=seed.tag(),candidate=p.tag(),guard=guard.tag(),decision=p!=seed,
              reference=[round(v,6) for v in diag[p.tag()]['ratios']],valid_pct=100*(diag[p.tag()]['fit']/diag[seed.tag()]['fit']-1),
              budget=meta['thresholds'][2],controls=controls))
    return records

def summary(recs,scenario):
    n=len(recs)
    if not n:return {}
    vals=[r['controls'][scenario] for r in recs]
    def get(x):
        m=x['misses'][2]
        return [x['gain'],x['full_gain'],100*(x['b']['mean']/x['a']['mean']-1),
                100*(x['b']['p95']/x['a']['p95']-1),100*(m['new']-m['old'])/x['n'],100*m['lost']/x['n']]
    mat=np.array(list(map(get,vals)))
    lo,hi=np.percentile(mat[np.random.default_rng(26).integers(n,size=(2000,n))].mean(1),[2.5,97.5],axis=0)
    cols=dict(zip(['t90','full','mean','p95','miss_pp','new_late_pct'],zip(mat.mean(0),lo,hi)))
    return dict(blocks=n,jobs=n*32,calls=sum(v['calls'] for v in vals),negative=int(sum(mat[:,0]<-1e-8)),
            worse5=int(sum(mat[:,0]<-5)),gain_hurt=int(sum((mat[:,0]>1e-8)&(mat[:,2]>1e-8))),
            gain_miss=int(sum((mat[:,0]>1e-8)&(mat[:,4]>1e-8))),
            slower20=sum(x['slower20'] for x in vals),faster20=sum(x['faster20'] for x in vals),
            twice=sum(x['twice'] for x in vals),half=sum(x['half'] for x in vals),
            deadlines=[{k:sum(x['misses'][a][k] for x in vals) for k in ['old','new','lost','saved']} for a in range(4)],
            stats=cols)
def compact(name,records):
    yes=[x for x in records if x['decision']]
    res={k:summary(yes,k) for k in records[0]['controls']}
    res['all']=summary(records,'default')
    print(name,len(yes),len(records),res['default'].get('negative'),res['default'].get('gain_hurt'),res['default'].get('twice'),flush=True)
    return res
if __name__=='__main__':
    db=json.loads((BASE.parent/'traces.json').read_text())
    src={k:evaluate(k,v) for k,v in db.items() if k.startswith(('Free','mbpp','nl2bash'))}
    table={k:compact(k,r) for k,r in src.items() if r}
    for label,prefix in [('production','Free'),('lab',('mbpp','nl2bash'))]:
        table[label]=compact(label,[x for k,r in src.items() if k.startswith(prefix) for x in r])
    (BASE/'rolling.json').write_text(json.dumps(table,indent=1))
    with (BASE/'pairs.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow('cohort block condition base winner guard promoted validation_gain_vs_seed_pct threshold_seconds tasks calls gain_t90_pct gain_full_pct JCT_before JCT_after p95_before p95_after missed_before missed_after lost rescued slower20 faster20 double half'.split())
        for k,rs in src.items():
            for x in rs:
                for c,v in x['controls'].items():
                    w.writerow([k,x['block'],c,x['seed'],x['candidate'],x['guard'],int(x['decision']),x['valid_pct'],x['budget'],v['n'],v['calls'],v['gain'],v['full_gain'],v['a']['mean'],v['b']['mean'],v['a']['p95'],v['b']['p95'],*v['misses'][2].values(),v['slower20'],v['faster20'],v['twice'],v['half']])
    (BASE/'decisions.json').write_text(json.dumps({k:[{j:s for j,s in r.items() if j!='controls'} for r in v] for k,v in src.items()}))
