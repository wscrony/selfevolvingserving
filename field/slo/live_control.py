"""Group-matched clock sensitivity check for the one-GPU trace, without a GPU.

The same four IDs in a given held-out block share their mean cumulative step
times across policies, spacings and repeats. This also suppresses real effects
of row order, surrounding batches or temperature. It cannot identify their cause.
Repeated arrivals collapse to a single replay per block. If any required group
was never timed, omit BOTH arms at that spacing from the workload's comparison.
Slot counts include padding. Decode slots count the first output token too.
IDs start at zero. The list of changed batch positions starts at one.
"""
import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean

from live_analyze import analyze, curve_point, summary
from live_gpu import HERE, schedule


def groups(run):
    return [tuple(sorted(b['ids'])) for b in run['batches']]


def details(pair, rule):
    sizes = pair['sizes']
    result = {}
    for key in ('fifo', rule):
        run = pair['results'][key]
        ids = groups(run)
        slots = [sum(len(g)*max(sizes[i][k] for i in g) for g in ids) for k in (0,1)]
        result[key] = dict(ids=ids, ready=[b['ready'] for b in run['batches']],
                           prefill_slots=slots[0], decode_slots=slots[1], rate=run['tps'])
    a,b = result['fifo']['ids'], result[rule]['ids']
    return dict(input_tokens=sum(x for x,y in sizes), useful_output=sum(y for x,y in sizes),
                changed_batches=[i+1 for i,(x,y) in enumerate(zip(a,b)) if x!=y],
                moved_calls=sum(len(set(x)-set(y)) for x,y in zip(a,b)), **result)


def control(pairs, rule):
    samples = defaultdict(list)
    grid = defaultdict(lambda: defaultdict(list))
    observed = []
    for p in pairs:
        block = p['block']
        grid[p['scale']][block].append(p)
        observed.append(dict(scale=p['scale'], block=block, rep=p['rep'], **details(p,rule)))
        for run in p['results'].values():
            for ids,b in zip(groups(run),run['batches']):
                samples[block,ids].append(b['steps'])
    assert len({tuple(sorted((b,p['rep']) for b,rows in blocks.items() for p in rows))
                for blocks in grid.values()})==1
    clock = {key:list(map(mean,zip(*v,strict=True))) for key,v in samples.items()}
    frozen, matched, missing, repeated, checks = [], [], [], [], 0
    for gap,blocks in sorted(grid.items()):
        replays = []
        for block,repeats in sorted(blocks.items()):
            p = repeats[0]
            assert all(q['release']==p['release'] and q['sizes']==p['sizes'] for q in repeats)
            def service(rows,ids,stop):
                return clock[block,tuple(sorted(ids))]
            result = {}
            for arm in ('fifo',rule):
                try:
                    result[arm] = schedule(p['sizes'],p['release'],arm,service,float('inf'))
                except KeyError as e:
                    missing.append(dict(scale=gap,block=block,arm=arm,ids=e.args[0][1]))
            if len(result)!=2:
                continue
            a,b = result['fifo'], result[rule]
            if groups(a)==groups(b):
                assert a['wall']==b['wall'] and a['calls']==b['calls'] and a['tps']==b['tps']
                checks += 1
            replays.append(dict(p,results=result))
        if len(replays)==len(blocks):
            frozen.append(curve_point(replays,rule))
            matched.append(curve_point([p for group in blocks.values() for p in group],rule))
            repeated.extend(dict(scale=gap,block=p['block'],**details(p,rule)) for p in replays)
    return dict(policy=rule, observed=observed, replay=repeated, group_count=len(clock), tested=len(grid),
                covered=len(frozen), excluded_scales=sorted({r['scale'] for r in missing}),
                missing_groups=missing, identical_checks=checks,
                shared=summary(frozen) if frozen else None,
                measured_same_scales=summary(matched) if matched else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',nargs='?',type=Path,default=HERE/'live_gpu.json')
    parser.add_argument('-o','--out',type=Path)
    args = parser.parse_args()
    raw = args.path.read_bytes()
    data = json.loads(gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw)
    sizes = json.loads((HERE.parent/'gpu/all_sizes.json').read_text())
    names = analyze(data,sizes)  # Refuse incomplete traces and verify timings first.
    result = {}
    for name in names:
        r = control([p for p in data['pairs'] if p['name']==name],data['policy'][name])
        result[name] = r
        print(name, 'covered',r['covered'],'of',r['tested'],'excluded',r['excluded_scales'],
              'identical checks',r['identical_checks'])
        for p in (r['shared'] or {}).get('points',[]):
            print(' gap',p['scale'],'shared tok/s',round(p['fifo']['rate'],3),
                  round(p['candidate']['rate'],3),'gain %',round(p['gain_pct'],3))
    if args.out:
        args.out.write_text(json.dumps(result,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
