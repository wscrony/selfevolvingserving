"""Audit live_gpu.py's per-token clocks and equal-attainment capacity.

python3 field/slo/live_analyze.py field/slo/live_gpu.json -o field/slo/live_summary.json
Use gzip-compressed input if desired. No external packages or paid execution.
Pooled counts are individual measured call executions, with distinct length
records and repetitions shown separately. Thermal order and small-sample
sensitivity can be inspected via the per-repeat curves. The two policies
always process the same output tokens in each matched workload.
"""
import argparse
import gzip
import json
from itertools import combinations
from math import isclose
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ARMS = ('fifo','candidate')
TESTS = ('xd','gitlab30','gitlab10','gitlab2.5','ttft','tpot','q1')
TARGETS = (90,95,99,100)


def passes(c):
    a,b = c['ttft']<2,c['tpot']<=.035
    end = c['finish']
    return dict(zip(TESTS,(a and b,end<30,end<10,end<2.5,a,b,c['q1_slack']>=0)))


def verify(result, sizes, release, policy):
    """Rebuild dispatch and token clocks independently from raw GPU steps."""
    now = idle = 0.
    todo = list(range(16))
    assert len(result['batches'])==4 and len(result['calls'])==16
    for k,b in enumerate(result['batches']):
        at = max(now,release[todo[3]])
        idle += at-now
        ready = [i for i in todo if release[i]<=at]
        if policy!='fifo':
            ready.sort(key=lambda j:sizes[j][0],reverse=policy=='long')
        ids = ready[:4]
        assert b['ids']==ids and b['ready']==len(ready) and isclose(b['at'],at)
        steps=b['steps']
        assert len(steps)==max(sizes[i][1] for i in ids)
        assert steps[0]>0 and all(x<y for x,y in zip(steps,steps[1:]))
        for j in ids:
            todo.remove(j)
            c=result['calls'][j]
            m=sizes[j][1]
            wait=at-release[j]
            assert c['batch']==k+1 and isclose(c['wait'],wait)
            assert isclose(c['ttft'],wait+steps[0])
            assert isclose(c['finish'],wait+steps[m-1])
            assert isclose(c['tpot'],(steps[m-1]-steps[0])/(m-1))
            deadline_slack=min(6+.05*t-(wait+steps[t]) for t in range(m))
            assert isclose(c['q1_slack'],deadline_slack,abs_tol=1e-9)
        now=at+steps[-1]
    assert not todo and isclose(result['wall'],now) and isclose(result['idle'],idle)
    assert result['tokens']==sum(t for x,t in sizes)
    assert isclose(result['tps'],result['tokens']/now)


def curve_point(pairs,policy,average=False):
    by_block={}
    for p in pairs:
        by_block.setdefault(p['block'],[]).append(p)
    hits={k:dict(fifo=0,candidate=0,lost=0,saved=0) for k in TESTS}
    arms={}
    flags=[]
    for name,rule in zip(ARMS,['fifo',policy]):
        wall=idle=0.
        calls=[]
        for block,group in sorted(by_block.items()):
            runs=[row['results'][rule] for row in group]
            if average:
                wall+=mean(r['wall'] for r in runs)
                idle+=mean(r['idle'] for r in runs)
                # For the sensitivity view Q1 uses the average minimum slack.
                for column in zip(*(r['calls'] for r in runs)):
                    calls.append({k:mean(c[k] for c in column)
                                  for k in ['ttft','finish','wait','tpot','q1_slack']})
            else:
                wall+=sum(r['wall'] for r in runs)
                idle+=sum(r['idle'] for r in runs)
                calls.extend(c for r in runs for c in r['calls'])
        tokens=sum(p['results'][rule]['tokens'] for p in pairs)
        if average:
            tokens=sum(g[0]['results'][rule]['tokens'] for g in by_block.values())
        arms[name]=dict(wall_s=wall,idle_s=idle,rate=tokens/wall,
                        mean_ttft_s=mean(x['ttft'] for x in calls),
                        mean_tpot_ms=1000*mean(x['tpot'] for x in calls),
                        mean_end_s=mean(x['finish'] for x in calls))
        flags.append([passes(c) for c in calls])
    assert len(flags[0])==len(flags[1])
    for a,b in zip(*flags):
        for k,h in hits.items():
            h['fifo']+=a[k]
            h['candidate']+=b[k]
            h['lost']+=a[k] and not b[k]
            h['saved']+=b[k] and not a[k]
    assert all(h['fifo']-h['lost']+h['saved']==h['candidate'] for h in hits.values())
    return dict(scale=pairs[0]['scale'],n=len(flags[0]),tokens=tokens,
                gain_pct=100*(arms['candidate']['rate']/arms['fifo']['rate']-1),
                **arms,hits=hits)


def operating(points,k,target,arm,exact):
    """Minimize expected elapsed time at exactly target hits or a floor.

    Every schedule sees the entire workload. A random choice between at most
    two full replay loads suffices for the exact expectation. A single-load
    floor forbids mixing. Never average the two rates themselves.
    """
    candidates=[]
    for r in points:
        h=r['hits'][k][arm]
        if abs(h-target)<1e-9 or (not exact and h>target):
            candidates.append((r[arm]['wall_s'],h,[[r['scale'],1.]]))
    if exact:
        for x,y in combinations(points,2):
            a,b=sorted((x,y),key=lambda r:r['hits'][k][arm])
            l,h=a['hits'][k][arm],b['hits'][k][arm]
            if l<target<h:
                w=(h-target)/(h-l)
                candidates.append((w*a[arm]['wall_s']+(1-w)*b[arm]['wall_s'],
                                   target,[[a['scale'],w],[b['scale'],1-w]]))
    if not candidates:
        return None
    t,count,weights=min(candidates)
    ref={r['scale']:r for r in points}
    assert isclose(sum(w for _,w in weights),1)
    assert isclose(sum(w*ref[s]['hits'][k][arm] for s,w in weights),count,abs_tol=1.e-8)
    return dict(rate=points[0]['tokens']/t,expected_hits=count,
                share=count/points[0]['n'],scale_weights=weights)


def summary(points):
    assert len({(r['tokens'],r['n']) for r in points})==1
    n=points[0]['n']
    limits={}
    for k in TESTS[:4]:
        bounds=[[min(r['hits'][k][a] for r in points),max(r['hits'][k][a] for r in points)] for a in ARMS]
        low=max(b[0] for b in bounds)
        high=min(b[1] for b in bounds)
        def both(target,exact):
            a,b=[operating(points,k,target,arm,exact) for arm in ARMS]
            return dict(fifo=a,candidate=b,gain_pct=100*(b['rate']/a['rate']-1) if a and b else None)
        # Descriptive only. Highest common attainable fraction can be very low.
        overlap=None if low>high else dict(low=low,high=high,highest_exact=both(high,True))
        targets={str(q):dict(exact=both(n*q/100,True),floor=both(n*q/100,False)) for q in TARGETS}
        limits[k]=dict(bounds=bounds,overlap=overlap,targets=targets)
    return dict(points=points,capacity=limits)


def analyze(data,sizes,partial=False):
    assert not data['meta'].get('check') and data['meta']['model']=='Qwen/Qwen3-0.6B'
    assert data['policy']==dict(FreeInference='short',nl2bash='long',tau2_airline='long')
    if not partial:
        assert data['completed'] and len(data['pairs'])==data['goal'], 'Incomplete trial. Use --partial only for inspection.'
    cohorts={}
    for name,dev in data['calibration'].items():
        assert dev['sizes']==sizes[name][:16]
        verify(dev['result'],dev['sizes'],[0.]*16,'fifo')
    for p in data['pairs']:
        name,block,gap,rep=p['name'],p['block'],p['scale'],p['rep']
        assert block>=1 and p['sizes']==sizes[name][block*16:block*16+16]
        t=data['calibration'][name]['result']['wall']
        assert p['release']==[t*gap*(i//4)/4 for i in range(16)]
        assert set(p['results'])=={'fifo',data['policy'][name]}
        for rule,r in p['results'].items():
            verify(r,p['sizes'],p['release'],rule)
        table=cohorts.setdefault(name,{}).setdefault(gap,{})
        assert (block,rep) not in table
        table[block,rep]=p
    out={}
    for name,grid in cohorts.items():
        policy=data['policy'][name]
        common=set.intersection(*(set(v) for v in grid.values()))
        if not partial:assert all(set(table)==common for table in grid.values())
        blocks=sorted({i for i,j in common})
        reps=sorted({j for i,j in common})
        blocks=[b for b in blocks if all((b,r) in common for r in reps)]
        if not blocks:continue
        def curve(ids,avg=False):
            return summary([curve_point([table[b,r] for b in blocks for r in ids],policy,avg)
                            for gap,table in sorted(grid.items())])
        out[name]=dict(policy=policy,distinct_calls=16*len(blocks),repeats=len(reps),
                       pooled=curve(reps),paired_mean=curve(reps,True),
                       each_repeat=[curve([r]) for r in reps])
    assert out
    return out


def main():
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument('path',type=Path,nargs='?',default=HERE/'live_gpu.json')
    opts.add_argument('-o','--out',type=Path)
    opts.add_argument('--partial',action='store_true',help='Incomplete interim data. Never publish as final.')
    args=opts.parse_args()
    raw=args.path.read_bytes()
    data=json.loads(gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw)
    sizes=json.loads((HERE.parent/'gpu'/'all_sizes.json').read_text())
    out=analyze(data,sizes,args.partial)
    for name,d in out.items():
        print(name,d['policy'],d['distinct_calls'],'calls ×',d['repeats'],'passes')
        for r in d['pooled']['points']:
            count=lambda k:[r['hits'][k][a] for a in ARMS]
            print('scale',r['scale'],'n',r['n'],'tok/s',*(round(r[a]['rate'],3) for a in ARMS),
                  'delta %',round(r['gain_pct'],3),'xd,30s,10s,2.5s,ttft,tpot',*[count(k) for k in TESTS[:6]])
        for k,v in d['pooled']['capacity'].items():
            cells=[]
            for q,t in v['targets'].items():
                cells.append([q]+[round(m['gain_pct'],3) if m['gain_pct'] is not None else '-' for m in t.values()])
            print(k,'observed ranges',v['bounds'],'target,exact%,floor%',cells)
    if args.out:
        args.out.write_text(json.dumps(dict(complete=data['completed'],meta=data['meta'],cohorts=out),
                                       separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
