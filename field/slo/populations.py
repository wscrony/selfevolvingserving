"""Check whether conditioning on promotion changes the matched-rate comparison.
Reuse the exact original time splits. Only the workload population varies.
"""
from sweep import load,rates,Profile,HERE,milliseconds,finish,decode
import json,bisect
from multiprocessing import Pool
from collections import defaultdict
from pathlib import Path
def build():
    data=load('../traces.json')
    isolated={(r['dataset'],r['block']) for r in load('../rsi/audit.json')['records'] if r['isolated']}
    rows=next(x['blocks'] for x in load('blocks.json') if x['trace']=='FI all' and x['clock']=='model' and x['timing']=='recorded')
    out=[]
    for r in rows:
        name,i=r['block'].split('#')
        i=int(i)
        z=data[name]
        ticks=[milliseconds(j['t']) for j in z]
        train=z[i*64:i*64+32]
        t=max(milliseconds(j['t'])+milliseconds(j['wall']) if 'wall' in j else finish(j) for j in train)
        start=bisect.bisect_right(ticks,t,lo=i*64+32)
        jobs=z[start:start+32]
        assert len(jobs)==32 and sum(a[1] for j in jobs for a in j['steps'])==r['tokens']
        a,b=decode(r['seed']),decode(r['winner'])
        assert (a!=b)==r['changed']
        out.append((jobs,a,b,(name,i) in isolated))
    assert len(out)==132 and sum(a!=b for _,a,b,_ in out)==65 and sum(k for *_,k in out)==27
    return out
blocks=build()
def point(gap):
    prof=Profile(empirical=True)
    groups={k:defaultdict(int) for k in ('all','isolated','updates')}
    for rows,a,b,isolated in blocks:
        jobs=[dict(x,t=round(gap*(x['t']-rows[0]['t']),6)) for x in rows]
        first=rates(jobs,a,prof,True)
        second=first if a==b else rates(jobs,b,prof,True)
        for name,c in groups.items():
            if name=='isolated' and not isolated or name=='updates' and a==b:continue
            c['turns']+=len(jobs)
            c['calls']+=len(first[2]['gitlab'])
            for label,(t,x,s) in zip(('seed','winner'),(first,second)):
                c[label+'_seconds']+=t
                c[label+'_tokens']+=x
                for k in ('sync','harness','gitlab','async'):c[label+'_'+k]+=sum(s[k])
    return {k:dict(clock='observed',gap=gap,**v) for k,v in groups.items()}
def frontier(grid,target,label):
    n=grid[0]['calls' if target=='gitlab' else 'turns']
    points=sorted((r[label+'_'+target]/n,r[label+'_seconds'],r['gap']) for r in grid)
    hull=[]
    for acc,t,g in points:
        if hull and hull[-1][0]==acc: continue
        while len(hull)>1:
            a,x,_=hull[-2]
            b,y,_=hull[-1]
            if (y-x)*(acc-b)<(t-y)*(b-a):break
            hull.pop()
        hull.append((acc,t,g))
    def best(q):
        tok=grid[0][label+'_tokens']
        floor=max(((tok/t,a,g) for a,t,g in points if a>=q),default=None)
        for (a,x,g),(b,y,h) in zip(hull,hull[1:]):
            if a<=q<=b:
                w=(b-q)/(b-a)
                return dict(rate=tok/(x*w+y*(1-w)),low_gap=g,high_gap=h,weight_low=w,low_hit=a,high_hit=b),floor
        if len(hull)==1 and q==hull[0][0]:
            a,t,g=hull[0]
            return dict(rate=tok/t,low_gap=g,high_gap=g,weight_low=1,low_hit=a,high_hit=a),floor
        return None,floor
    return best

def compare(grid):
    rows=[]
    for k in ('sync','gitlab','harness','async'):
        funcs=[frontier(grid,k,label) for label in ('seed','winner')]
        for q in (.8,.85,.89,.895,.9,.905,.91,.95,.99):
            (a,f),(b,g)=[fn(q) for fn in funcs]
            rows.append(dict(target=k,goal=q,seed=a,winner=b,matched_pct=100*(b['rate']/a['rate']-1) if a and b else None,grid_maxima=[f,g]))
    return rows
def integer_match(grid,k,q):
    """Best rates at the nearest qualifying identical count on two single loads."""
    n=grid[0]['calls' if k=='gitlab' else 'turns']
    tok=grid[0]['seed_tokens']
    best=[]
    for name in ('seed','winner'):
        d={}
        for r in grid:
            h=r[name+'_'+k]
            if h+1e-8<q*n:continue
            elt=tok/r[name+'_seconds'],r['gap']
            d[h]=max(d.get(h,elt),elt)
        best.append(d)
    a,b=best
    both=a.keys()&b.keys()
    if not both:return None
    # At the smallest common integer count satisfying the target, maximize each
    # rate separately. This avoids picking a count for the sign of the gain.
    h=min(both)
    return dict(count=h,n=n,seed=a[h],winner=b[h],gain=100*(b[h][0]/a[h][0]-1))

def jitter(grid):
    # Same exogenous 29-point distribution over log spacing around each center.
    # The all-simultaneous point is invariant. Avoid extrapolation near endpoints.
    out=[grid[0]]
    for j in range(15,len(grid)-14):
        window=grid[j-14:j+15]
        row=grid[j].copy()
        for key in row:
            if key.startswith(('seed_','winner_')) and not key.endswith('tokens'):
                row[key]=sum(z[key] for z in window)/len(window)
        out.append(row)
    return out
if __name__=='__main__':
    original=[p for p in load('fi_grid.json') if p['clock']=='observed']
    gaps=[0]+[round(2**(i/192),7) for i in range(-960,769)]
    assert gaps[:1]+gaps[1::8]==[z['gap'] for z in original]
    with Pool(4) as pool: result=pool.map(point,gaps,chunksize=6)
    if '--cache-local' in __import__('sys').argv: Path('/tmp/slo1730.json').write_text(json.dumps(result))
    for r,t in zip(original,result[:1]+result[1::8]):
        assert all((abs(r[k]-v)<1.e-5 if type(v)==float else v==r[k]) for k,v in t['updates'].items())
    out={}
    for group in ('all','isolated','updates'):
        grid=[p[group] for p in result]
        out[group]={}
        for stride in (8,4,2,1):
            sample=grid[:1]+grid[1::stride]
            rows=compare(sample)
            out[group][len(sample)]=dict(rows=rows,turns=grid[0]['turns'],calls=grid[0]['calls'],fixed=next(d for d in grid if d['gap']==1.))
            if stride==1:
                jittered=compare(jitter(sample))
                for r,alt in zip(rows,jittered):
                    assert r['target']==alt['target'] and r['goal']==alt['goal']
                    r['integer']=integer_match(sample,r['target'],r['goal'])
                    r['jitter']=alt['matched_pct']
            if stride==8 and group=='updates':
                for v in load('fi_capacity.json'):
                    if v['clock']!='observed':continue
                    z=next(r for r in rows if v['target']==r['target'] and v['goal']==r['goal'])
                    if v['matched_pct'] is None:assert z['matched_pct'] is None
                    else:assert abs(z['matched_pct']-v['matched_pct'])<1.e-7
            print(group,len(sample),[(r['target'],r['goal'],round(r['matched_pct'],4) if r['matched_pct'] is not None else None) for r in rows if (r['goal']==.9 and r['target'] in ('gitlab','sync')) or (r['goal']==.95 and r['target']=='harness')],flush=True)
    (HERE/'populations.json').write_text(json.dumps(out,separators=(',',':')))
