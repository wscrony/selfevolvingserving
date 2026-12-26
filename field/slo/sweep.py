"""Profile the previously selected 65 FreeInference switches at controlled arrival gaps."""
from study import *
from multiprocessing import Pool
def one(task):
    clock,gap=task
    prof=Profile(empirical=True) if clock=='observed' else PROFILE
    counts=defaultdict(int)
    for r,rows,pair in intervals:
        data=[dict(v,t=round(gap*(v['t']-rows[0]['t']),6)) for v in rows]
        for label,p in zip(('seed','winner'),pair):
            t,x,s=rates(data,p,prof,True)
            counts[label+'_seconds']+=t
            counts[label+'_tokens']+=x
            for k in ('sync','harness','gitlab','async'):
                counts[label+'_'+k]+=sum(s[k])
        counts['turns']+=len(data)
        counts['calls']+=len(s['gitlab'])
    assert counts['seed_tokens']==counts['winner_tokens']
    return dict(clock=clock,gap=gap,**counts)
def inputs():
    data=load('../traces.json')
    dec=load('../rsi/decisions.json')
    for r in load('../rsi/audit.json')['records']:
        i=r['first_eligible_index']
        k=r['dataset']
        d=next(x for x in dec[k] if x['block']==r['block'])
        yield r,data[k][i:i+32],(decode(d['seed']),decode(d['candidate']))
intervals=list(inputs())
def operating(grid,key,goal,name):
    # Minimum elapsed time in a convex mixture of at most two points.
    # Thought experiment repeats the entire workload equally under each clock.
    ns=grid[0]['calls' if key=='gitlab' else 'turns']
    bits=grid[0][name+'_tokens']
    pt=[(v[name+'_'+key]/ns,v[name+'_seconds'],v['gap']) for v in grid]
    best=None
    for a,s,i in pt:
        for b,t,j in pt:
            if not a<=goal<=b:continue
            w=(b-goal)/(b-a) if b>a else 1.
            assert abs(w*a+(1-w)*b-goal)<1.e-9
            value=bits/(s*w+t*(1-w))
            if not best or value>best['rate']:
                best=dict(rate=value,low_gap=i,high_gap=j,weight_low=w,low_hit=a,high_hit=b)
    return best
def summarize(data):
    records=[]
    for clock in ['observed','model']:
        grid=[r for r in data if r['clock']==clock]
        for key in ['sync','harness','gitlab','async']:
            denom=grid[0]['calls' if key=='gitlab' else 'turns']
            for goal in [.8,.85,.9,.95,.99]:
                x,y=[operating(grid,key,goal,k) for k in ['seed','winner']]
                maxima=[max((v[k+'_tokens']/v[k+'_seconds'],v[k+'_'+key]/denom,v['gap']) for v in grid if v[k+'_'+key]>=goal*denom) if any(v[k+'_'+key]>=goal*denom for v in grid) else None for k in ('seed','winner')]
                gain=100*(y['rate']/x['rate']-1) if x and y else None
                records.append(dict(clock=clock,target=key,goal=goal,seed=x,winner=y,matched_pct=gain,grid_maxima=maxima))
    return records
if __name__=='__main__':
    factors=[0]+[round(2**(i/24),7) for i in range(-120,97)]
    if '--collect' in sys.argv:
        with Pool(4) as pool:grid=pool.map(one,[(m,f) for m in ('observed','model') for f in (factors if m=='observed' else [0]+factors[1::4])])
        (HERE/'fi_grid.json').write_text(json.dumps(grid,separators=(',',':')))
    else:grid=load('fi_grid.json')
    records=summarize(grid)
    (HERE/'fi_capacity.json').write_text(json.dumps(records,indent=2))
    for d in records:
        if d['matched_pct'] is not None:print(d['clock'],d['target'],d['goal'],round(d['matched_pct'],3), d['grid_maxima'])
