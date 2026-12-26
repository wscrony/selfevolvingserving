"""External, independent-request controls for the restricted RSI-Scale replay.

Run python3 field/slo/public_load.py from the project root. This writes
public_load.json. --all instead writes public_load_all.json. The shadow loader
verifies each input digest before use and fetches from pinned revisions if its
cache is empty. BurstGPT uses the same first 50,000 rows, the first nine days,
positive ChatGPT lengths and second-resolution arrivals as the router study.

Each request is one job. This tests dispatch and queueing without cross-job
prefix reuse, tool delays or workflow state. It cannot establish production
rates. The two Mooncake files have overlapping event signatures, so never pool
them as independent evidence. Every replay drains its entire subset with cold
workers. The recorded timing includes idle gaps within each subset, not gaps
between subsets. The simultaneous timing imposes a burst on the same requests.

Use the first 32 consecutive calls at each cursor for search and validation.
Advance past the final completion of those 32 in a recorded-arrival reference
replay, then hold out the next 32. Start the next block after the held-out
records. Records are disjoint, but simulated periods can overlap. This is a
cutoff experiment, not a single continuous production clock. It does not
charge search or installation time. Select evenly spaced complete blocks before
looking at any policy change, metric or held-out outcome. Include every selected
block even if its validation window is unusable or it keeps the seed.

xd requires first token <2s and TPOT <=35ms. A one-token output has no
subsequent gap to violate. The modeled token interval is fixed at 12.5ms, so
only the former is binding. gitlab is a separate single-response <30s probe.
Both transfer external limits, not the original customers' own service terms.
For each, old and new count successes. lost and saved are paired transitions.
train_delta is the change in successes on the unshuffled calibration set.
"""
import argparse
from bisect import bisect_right
from collections import Counter
import csv
import json
from math import isfinite
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
# Both standalone studies import an adjacent module named engine.
sys.path.insert(0, str(HERE.parent / 'shadow'))
from run import load, SHA
sys.path.pop(0)
del sys.modules['engine'], sys.modules['run']
sys.path.insert(0, str(HERE.parent / 'rsi'))
from run import choose, run, Profile, ref
sys.path.pop(0)

N = 32
PROFILE = Profile()
METRICS = ('xd', 'gitlab')
TRACES = ('conversation', 'toolagent', 'burst')


def inputs(name):
    raw = load(name)
    if name == 'burst':
        rows = list(csv.DictReader(raw))
        assert len(rows)==50000 and max(float(r['Timestamp']) for r in rows)>=9*86400
        valid = [(float(r['Timestamp']), int(r['Request tokens']), int(r['Response tokens']))
                 for r in rows if r['Model']=='ChatGPT' and float(r['Timestamp'])<9*86400
                 and int(r['Request tokens'])>0 and int(r['Response tokens'])>0]
    else:
        rows = list(map(json.loads,raw))
        valid = [(r['timestamp']/1000, r['input_length'], r['output_length']) for r in rows]
        assert len(rows)=={'conversation':12031,'toolagent':23608}[name]
    valid.sort(key=lambda x:x[0])  # stable, keeping original order within timestamp
    assert all(t>=0 and isfinite(t) and i>0 and o>0 for t,i,o in valid)
    items = [dict(t=t,steps=[(i,o,0,0)]) for t,i,o in valid]
    return items, dict(input_sha256=SHA[name], source_rows=len(rows), usable=len(valid),
                       excluded=len(rows)-len(valid), one_token=sum(o==1 for t,i,o in valid))


def slices(items):
    times = [r['t'] for r in items]
    i = 0
    while i+2*N<=len(items):
        train = items[i:i+N]
        r = run(train,range(N),ref,PROFILE,realtime=True)
        cutoff = times[i]+r['tok']/r['full']
        j = bisect_right(times,cutoff,lo=i+N)
        if j+N>len(items):
            break
        assert times[i+N-1] <= cutoff < times[j]
        yield (i,j,cutoff)
        i = j+N


def scores(items, policy, recorded):
    replay = run(items,range(N),policy,PROFILE,realtime=recorded)
    times = replay['j']
    assert replay['calls']==N and replay['tok']==sum(r['steps'][0][1] for r in items)
    # Job starts are relative to release and include all admission and queue wait.
    first = [s + PROFILE.service(r,0,0)[0] + 1/PROFILE.dec
             for r,s in zip(items,replay['start'])]
    assert all(abs(end-t-(r['steps'][0][1]-1)/PROFILE.dec)<1e-6
               for r,t,end in zip(items,first,times))
    return dict(seconds=replay['tok']/replay['full'], tokens=replay['tok'],
                xd=[t<2 and (r['steps'][0][1]==1 or 1/PROFILE.dec<=.035)
                    for t,r in zip(first,items)],
                gitlab=[t<30 for t in times])


def match(first, second, calibration_change):
    lost=sum(a and not b for a,b in zip(first,second))
    saved=sum(b and not a for a,b in zip(first,second))
    assert sum(first)-lost+saved==sum(second)
    return dict(old=sum(first),new=sum(second),lost=lost,saved=saved,
                train_delta=calibration_change)


def summarize(blocks):
    sums = {k:sum(r[k] for r in blocks) for k in
            ('n','tokens','old_s','new_s','changed','eligible')}
    for m in METRICS:
        sums[m] = {k:sum(r[m][k] for r in blocks) for k in ('old','new','lost','saved')}
    sums.update(blocks=len(blocks),old_tps=sums['tokens']/sums['old_s'],
                new_tps=sums['tokens']/sums['new_s'],
                gain_pct=100*(sums['old_s']/sums['new_s']-1))
    return sums


def audit(name,full=False):
    items,coverage = inputs(name)
    groups = list(slices(items))
    k = len(groups)
    assert k>0 and all(a[1]+N==b[0] for a,b in zip(groups,groups[1:]))
    picks = list(range(k)) if full or k<=24 else [i*(k-1)//23 for i in range(24)]
    assert len(set(picks))==len(picks)
    skipped = sum(j-i-N for i,j,c in groups)
    tail = len(items)-groups[-1][1]-N
    assert 2*k*N+skipped+tail==len(items)
    coverage.update(complete_blocks=k, cutoff_skipped=skipped, tail=tail,
                    selected_blocks=len(picks), evaluated_requests=N*len(picks),
                    train_requests=N*len(picks),unselected_blocks=k-len(picks))
    results = {'recorded':[],'simultaneous':[]}
    for number in picks:
        i,j,c = groups[number]
        train,held = items[i:i+N],items[j:j+N]
        seed,winner,_,meta = choose(train,PROFILE)
        ready = seed.tag() in meta['validation']
        assert ready or seed==winner
        for timing,blocks in results.items():
            live = timing=='recorded'
            left,right = (scores(train,p,live) for p in (seed,winner))
            a,b = (scores(held,p,live) for p in (seed,winner))
            assert b['tokens']==a['tokens']
            block = dict(block=number, train_start=i, test_start=j, cutoff_s=c,
                         n=N, tokens=a['tokens'], old_s=a['seconds'], new_s=b['seconds'],
                         seed=seed.tag(),winner=winner.tag(),changed=seed!=winner,eligible=ready)
            for m in METRICS:
                block[m]=match(a[m],b[m],sum(right[m])-sum(left[m]))
                if seed==winner:
                    assert a==b and left==right
            blocks.append(block)
    for timing,blocks in results.items():
        summary=summarize(blocks)
        assert summary['n']==coverage['evaluated_requests']
        print(name,timing,coverage,summary,flush=True)
        yield dict(trace=name,timing=timing,coverage=coverage,blocks=blocks,summary=summary)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all',action='store_true')
    full=parser.parse_args().all
    data=[d for name in TRACES for d in audit(name,full)]
    path=HERE/('public_load_all.json' if full else 'public_load.json')
    path.write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
