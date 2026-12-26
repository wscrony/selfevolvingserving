"""Validate paired timing files without requiring a GPU."""
from pathlib import Path
from statistics import geometric_mean,mean
import math, json
here=Path(__file__).resolve().parent
def load(name):return json.loads((here/name).read_text())
index=load('all_sizes.json'); summary=load('summary.json');seen=set()
for f in sorted(here.glob('raw_*.json')):
 raw=load(f)
 assert raw['commit']=='c1899de289a04d12100db370d81485cdf75e47ca'
 for name,r in raw['results'].items():
    assert name not in seen
    seen.add(name)
    d=summary[name]
    p=r['probe']
    def score(stage,choice):
        z=[(a[choice]['rate']/a['fifo']['rate'] if a['fifo']['rate'] else 0.) for a in r[stage]]
        return min(z) if min(z)<1 else geometric_mean(z)
    assert d['n']==8*len(r['eval'])==16*(len(index[name])//16-1)
    if r['choice']=='transfer':
        assert name=='mbpp' and p==summary[r['source']]['gate']=='short'
        assert len(r['dev'])==2 and r['validation']==[]
    else:
        train=sorted(['short','long'],key=lambda x:-score('dev',x))
        promoted=[x for x in train if score('dev',x)>0 and score('validation',x)>1]
        assert d['gate']==r['choice']==max(promoted,key=lambda x:score('validation',x),default='fifo')
        assert p==(r['choice'] if promoted else train[0])
        assert len(r['validation'])==3 and len(r['dev'])==2
    for split in ('dev','validation','eval'):
        for i,pair in enumerate(r[split]):
            n=16*(i//2+1) if split=='eval' else 0
            sizes=index[name][n:n+16]
            for policy,v in pair.items():
                order=v['order']
                assert sorted(order)==list(range(16))
                seq=range(16) if split=='eval' else pair['fifo']['order']
                expected=list(seq) if policy=='fifo' else sorted(seq,key=lambda j:sizes[j][0],reverse=policy=='long')
                assert order==expected
                assert len(v['done'])==16 and min(v['done'])>0
                assert math.isclose(sum(x[1] for x in sizes)/max(v['done']),v['full'])
                for j in range(4):
                    group=order[4*j:4*j+4]
                    assert v['sizes'][j]==[max(sizes[k][a] for k in group) for a in [0,1]]
                    assert max(v['done'][k] for k in group)==v['batch'][j]
                    if j:assert min(v['done'][k] for k in group)>v['batch'][j-1]
    for m in d['misses']:assert m['before']+m['late']==m['after']+m['rescued']
    print(name,d['n'],'OK')
assert seen==set(summary)
