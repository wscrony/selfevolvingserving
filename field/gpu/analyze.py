from pathlib import Path
import json,math,csv
from statistics import mean,median
base=Path(__file__).resolve().parent
def q(x,f):return sorted(x)[math.ceil(f*len(x))-1]
def analyze(k,v):
    p=v['probe']
    limits=[q([d for r in v['dev'] for d in r['fifo']['done']],f) for f in [.50,.75,.90,.95]]
    A=[];B=[];batches=[]
    for i in range(0,len(v['eval']),2):
        t=v['eval'][i:i+2]
        def agg(choice):
            return dict(done=list(map(mean,zip(*(row[choice]['done'] for row in t)))),
                 full=mean(r[choice]['full'] for r in t),t90=mean(r[choice]['t90'] for r in t))
        a,b=agg('fifo'),agg(p);A+=a['done'];B+=b['done']
        for choice,details in [('fifo',a),(p,b)]:
            assert t[0][choice]['order']==t[1][choice]['order']
            details['rank']=list(map(t[0][choice]['order'].index,range(16)))
            details['ends']=list(map(mean,zip(*(v[choice]['batch'] for v in t))))
            details['padded']=[v[0] for v in t[0][choice]['sizes']]
        batches.append(dict(i=i//2,before=a,after=b))
    def counts(cut):
        return dict(seconds=cut,before=sum(x>cut for x in A),after=sum(x>cut for x in B),
        late=sum(x<=cut<y for x,y in zip(A,B)),rescued=sum(y<=cut<x for x,y in zip(A,B)))
    def throughput(choice,key):
        # same work within pair, total useful tokens divided by total time
        lengths=json.loads((base/'all_sizes.json').read_text())[k]
        work=[sum(y for x,y in lengths[i*16+16:i*16+32]) for i in range(len(batches))]
        return sum(work)/sum(w/r[choice][key] for r,w in zip(batches,work))
    out=dict(n=len(A),probe=p,gate=v['choice'],clock=v['clock'],before=mean(A),after=mean(B),
          p95=[q(A,.95),q(B,.95)],windows=[r[p]['rate']/r['fifo']['rate'] if r['fifo']['rate'] else None for r in v['validation']],
          misses=list(map(counts,limits)),twice=sum(y>2*x for x,y in zip(A,B)),
          half=sum(x>2*y for x,y in zip(A,B)),batches=batches)
    for key in ['t90','full']:
        out[key]=[throughput(ch,key) for ch in ['before','after']]
        out[key+'_pct']=100*(out[key][1]/out[key][0]-1)
    out['sizes']=json.loads((base/'all_sizes.json').read_text())[k][16:16+len(A)]
    return out
res={}
for f in sorted(base.glob('raw*.json')):
 for k,v in json.loads(f.read_text())['results'].items():
    r=analyze(k,v);res[k]=r
    print(k,r['n'],r['probe'],r['gate'],[round(t or 0,3) for t in r['windows']],round(r['t90_pct'],2),round(r['full_pct'],2),
          round(100*(r['after']/r['before']-1),1),r['twice'],r['half'],r['misses'][2])
(base/'summary.json').write_text(json.dumps(res,indent=1))
