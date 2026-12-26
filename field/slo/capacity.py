"""Sweep a fixed grid of arrivals on every external held-out block.

Run after public_load.py --all. The only data accessed are public request
lengths/times verified by the pinned loader, and the frozen calibration choices.
No admission rule is selected from test outcomes. The operating-point envelope
is a descriptive, held-out capacity calculation, not an online policy.
"""
from pathlib import Path
from math import isclose, log2
from itertools import accumulate, groupby
from time import monotonic
import json

from public_load import inputs, scores, slices, N, PROFILE, METRICS, TRACES
from engine import Policy

HERE = Path(__file__).resolve().parent
FLOORS = (90,95,99)
ARMS = ('old','new')
# Six samples per octave. Zero is the one separate burst control.
GRID = [0.] + [2.**(i/6) for i in range(-72,97)]
LABELS = {'conversation':'Mooncake Conversation','toolagent':'Mooncake ToolAgent','burst':'BurstGPT'}
TARGETS = {'xd':'First token <2 s and TPOT ≤35 ms', 'gitlab':'Completion <30 s'}


def decode(tag):
    n,order,route,cap = tag.split('/')
    return Policy(int(n),order,route,int(cap))


def freeze(cohort):
    source,coverage = inputs(cohort['trace'])
    assert all(cohort['coverage'][k]==v for k,v in coverage.items())
    blocks = cohort['blocks']
    runs = list(slices(source))
    assert len(runs)==len(blocks)==cohort['coverage']['complete_blocks']
    frozen=[]
    possible=dict.fromkeys(METRICS,0)
    ties=single=0
    for k,((i,j,cut),b) in enumerate(zip(runs,blocks)):
        assert k==b['block'] and i==b['train_start'] and j==b['test_start']
        assert isclose(cut,b['cutoff_s']) and b['n']==N
        batch=source[j:j+N]
        assert batch[0]['t']>cut and sum(r['steps'][0][1] for r in batch)==b['tokens']
        times=tuple(r['t']-batch[0]['t'] for r in batch)
        ties+=N-len(set(times))
        for r in batch:
            first=PROFILE.service(r,0,0)[0]+1/PROFILE.dec
            possible['xd']+=int(first<2 and 1/PROFILE.dec<=.035)
            possible['gitlab']+=int(PROFILE.alone(r)<30)
            single+=int(r['steps'][0][1]==1)
        frozen.append((tuple(r['steps'] for r in batch),times,decode(b['seed']),decode(b['winner'])))
    return frozen,possible,ties,single


def tied_ceiling(frozen):
    """A necessary work bound, in integer ticks of 1/4000 second."""
    assert PROFILE.pre==4000 and PROFILE.dec==80 and PROFILE.streams==1
    limit={'xd':2*4000,'gitlab':30*4000}
    upper=dict.fromkeys(METRICS,0)
    for steps,times,_,_ in frozen:
        for _,group in groupby(zip(times,steps),key=lambda z:z[0]):
            jobs=[s[0] for _,s in group]
            for m in METRICS:
                ticks=[80+i+(o if m=='gitlab' else 1)*50 for i,o,_,_ in jobs]
                costs=sorted(w for w in ticks if w<limit[m])
                upper[m]+=sum(w<limit[m]*PROFILE.replicas for w in accumulate(costs))
    return upper


def gridpoint(frozen,scale,tokens):
    paired={m:dict(old=0,new=0,lost=0,saved=0) for m in METRICS}
    old_s=new_s=0.
    for steps,times,seed,winner in frozen:
        batch=[dict(steps=s,t=t*scale) for s,t in zip(steps,times)]
        a=scores(batch,seed,True)
        b=a if seed==winner else scores(batch,winner,True)
        old_s+=a['seconds']
        new_s+=b['seconds']
        for m in METRICS:
            ao,bo=sum(a[m]),sum(b[m])
            lost=sum(x and not y for x,y in zip(a[m],b[m]))
            paired[m]['old']+=ao
            paired[m]['new']+=bo
            paired[m]['lost']+=lost
            paired[m]['saved']+=bo-ao+lost
    return dict(gap=scale,old_tps=tokens/old_s,new_tps=tokens/new_s,
                old_s=old_s,new_s=new_s,**paired)


def check(row,summary):
    for arm in ARMS:
        assert isclose(row[arm+'_s'],summary[arm+'_s'],rel_tol=1e-10)
        assert isclose(row[arm+'_tps'],summary[arm+'_tps'],rel_tol=1e-10)
    for m in METRICS:
        assert row[m]==summary[m], (m,row[m],summary[m])


def peak(points,arm,m,n,need):
    feasible=[r for r in points if r[m][arm]>=need]
    if not feasible:
        return None
    rate=arm+'_tps'
    best=max(feasible,key=lambda r:(r[rate],r[m][arm],r['gap']))
    unrestricted=max(r[rate] for r in points)
    return dict(gap=best['gap'],tps=best[rate],seconds=best[arm+'_s'],
                hits=best[m][arm],misses=n-best[m][arm],
                pct=100*best[m][arm]/n,qualifying_points=len(feasible),
                nonbinding=isclose(best[rate],unrestricted,rel_tol=1e-10))


def envelope(points,m,n,pct):
    need=(n*pct+99)//100
    old,new=(peak(points,arm,m,n,need) for arm in ARMS)
    gain=100*(new['tps']/old['tps']-1) if old and new else None
    # Also report the best shared grid point by achieved seed throughput.
    common=[r for r in points if min(r[m]['old'],r[m]['new'])>=need]
    same=None
    if common:
        r=max(common,key=lambda r:r['old_tps'])
        same=dict(gap=r['gap'],old_tps=r['old_tps'],new_tps=r['new_tps'],
                  gain_pct=100*(r['new_tps']/r['old_tps']-1),**r[m])
    return dict(floor=pct,required=need,old=old,new=new,gain_pct=gain,same_gap=same)


def refine(points,frozen,tokens,n,step):
    """Expand a shared grid at either arm's best feasible rates, including ties."""
    centers=set()
    for m in METRICS:
        for q in FLOORS:
            choice=envelope(points,m,n,q)
            for a in ARMS:
                if choice[a] and choice[a]['gap']:
                    centers.add(round(log2(choice[a]['gap'])*step))
    old={round(log2(r['gap'])*step*16) for r in points if r['gap']}
    add={16*c+d for c in centers for d in range(-15,16)}-old
    for j in sorted(add):
        if -12*step*16<=j<=16*step*16:
            points.append(gridpoint(frozen,2.**(j/(step*16)),tokens))
    points.sort(key=lambda r:r['gap'])


def sweep(cohort,burst):
    frozen,possible,ties,single=freeze(cohort)
    n=N*len(frozen)
    tokens=cohort['summary']['tokens']
    points=[gridpoint(frozen,x,tokens) for x in GRID]
    check(points[GRID.index(1.)],cohort['summary'])
    check(points[0],burst['summary'])
    coarse={m:[envelope(points,m,n,q)['gain_pct'] for q in FLOORS] for m in METRICS}
    levels=[len(points)]
    for step in [6,96]:
        refine(points,frozen,tokens,n,step)
        levels.append(len(points))
    upper=tied_ceiling(frozen)
    targets={}
    for m in METRICS:
        best={a:max(r[m][a] for r in points) for a in ARMS}
        assert all(v<=upper[m]<=possible[m] for v in best.values())
        for r in points:
            d=r[m]
            assert d['old']+d['saved']==d['new']+d['lost']
            assert d['old']>=d['lost']>=0 and d['new']>=d['saved']>=0
        targets[m]=dict(no_wait_ceiling=possible[m],tied_ceiling=upper[m],best_hits=best,coarse_gains=coarse[m],
                        thresholds=[envelope(points,m,n,q) for q in FLOORS])
    return dict(trace=cohort['trace'],n=n,tokens=tokens,blocks=len(frozen),
                changed=cohort['summary']['changed'],ties=ties,single_token=single,
                targets=targets,grid_counts=levels,curve=points)


def cell(row,n):
    if row is None:
        return 'Infeasible'
    mark=' *' if row['nonbinding'] else ''
    return f"{row['tps']:.3f} · {row['hits']:,}/{n:,} ({row['pct']:.2f}%) · ×{row['gap']:.5g}{mark}"


def gain(value):
    if value is None:return '—'
    return f"{value:+.3f}%" if abs(value)>=.0005 or value==0 else 'within 0.0005%'


def report(data):
    lines=['# How many tokens per second survive a common service target?', '',
           'Our independent CPU replay changes only the spacing between arrivals. We measure the highest completed output rate on the tested grid for each arm at a common minimum share of timely calls. Their realized shares can differ. This is an offline capacity sweep. The baseline and candidate for each block were frozen before this sweep.', '',
           'Read each rate cell as useful output tokens/s, timely calls divided by all calls, and the multiplier on recorded gaps. Smaller multipliers offer work faster. A star means the unconstrained peak already qualifies. “Infeasible” means no tested load met the floor. A dash means the gain cannot be calculated. The final column compares both rules at the same eligible load that maximizes the seed rate, with newly late and rescued calls in that order.', '']
    for group in data:
        n=group['n']
        lines.extend(['## '+LABELS[group['trace']], '',
            f"{group['blocks']} blocks, {group['changed']} policy changes, {n:,} held-out requests and {group['tokens']:,} output tokens. The trace has {group['ties']} repeated release timestamps within blocks and {group['single_token']} one-token responses.",''])
        lines.extend([f"The starting grid and the two refined grids have {', '.join(str(x) for x in group['grid_counts'])} points.",''])
        for m in METRICS:
            t=group['targets'][m]
            lines.extend(['### '+TARGETS[m], '',
                          f"Even with zero waiting, at most {t['no_wait_ceiling']:,}/{n:,} ({100*t['no_wait_ceiling']/n:.2f}%) can qualify in this model. Original ties bound this count at {t['tied_ceiling']:,}/{n:,} ({100*t['tied_ceiling']/n:.2f}%) or fewer. Across the grid the most timely calls were {t['best_hits']['old']:,} for the seed and {t['best_hits']['new']:,} for the selected policy.", '',
                          '| Required share | Seed | Selected policy | Peak change | Same load change · lost / saved |',
                          '|---|---|---|---|---|'])
            for r in t['thresholds']:
                same=r['same_gap']
                matched='—' if not same else f"{gain(same['gain_pct'])} · {same['lost']} / {same['saved']}"
                lines.append(f"| {r['floor']}% | {cell(r['old'],n)} | {cell(r['new'],n)} | {gain(r['gain_pct'])} | {matched} |")
            lines.append('')
            if any(x is not None for x in t['coarse_gains']):
                changes=', '.join(gain(x) for x in t['coarse_gains'])
                lines.extend([f"Before refinement, changes at the three floors were {changes}, respectively. Differences between grids show the sensitivity of a threshold crossing to the tested loads.",''])
    lines.extend(['## How to interpret the sweep','',
        '- The starting grid contains simultaneous release plus 169 multiples of the original gaps, 2^(k/6) for integer k from −72 through 96. For every feasible floor we refine both intervals adjacent to each positive peak with 16 subintervals, twice. Each arm and target is evaluated on the same union of points, down to 1/1,536 of an octave locally. Equal timestamps stay tied. We use one multiplier across every tested block of a workload. Search is exhaustive on that grid. A finer grid may change the apparent optimum.',
        '- We use every 32-request holdout in [the external controls](public_load_all.json). The first 32 requests in each block trained and validated the choice. Testing begins after that calibration replay finishes. Every policy choice remains fixed at every load. Applying a new spacing to held-out calls is an intervention, so the new load levels are simulated. The two Mooncake files can overlap, so their results stay separate.',
        '- Two independent workers each execute one request at a time with no reuse across jobs. Each takes 20 ms plus input length divided by 4,000 for prefill, then decodes 80 tokens per second. We include admission and queue wait, one decode step before the first token, and all idle time within a block. Each block starts empty. There is no padding, dropping, truncation, dynamic rescaling or cross-block queue. We divide all output tokens by summed times to the last completion, not by the sum of request latencies. This measures finite-block capacity, with independent queues per block.',
        '- The [GitLab Duo code generation target](https://runbooks.gitlab.com/ai-gateway/code-suggestions/) applies to non-streaming generation. We transfer its response-time limit to single requests. The [xDeepServe-style test](https://arxiv.org/pdf/2508.02520#page=28) applies a first-token threshold and a mean subsequent token interval limit. At the fixed modeled 12.5 ms interval the second condition never binds. A single token has no later interval. The 90%, 95% and 99% floors are our experimental requirements. These calculations do not estimate actual provider compliance.',
        '- Why spacing alone can fail on Mooncake. For a group released at one timestamp, each timely request must individually fit its deadline D. For k such requests, even the k smallest required service times among these must sum to less than 2D on two workers. We count only work through the first token for the streaming test. Summing group bounds assumes no interference from other groups and is therefore optimistic. Scaling the gaps cannot break an original tie. This argument is specific to the modeled workers and the recorded timestamp precision.',
        '- Grid curves and paired transitions for each load are in [capacity.json](capacity.json). The reported peak compares separately optimized load levels. The same-load comparison uses exactly the same individual requests and times for both arms. Rates are measured after policy selection and omit controller overhead.',
        '', 'Run `python3 field/slo/public_load.py --all` then `python3 field/slo/capacity.py`. The script verifies the input digests, split boundaries, and all hit, transition and duration totals against the separate simultaneous and recorded controls.', ''])
    return '\n'.join(lines)


if __name__=='__main__':
    started=monotonic()
    source=json.loads((HERE/'public_load_all.json').read_text())
    table={(g['trace'],g['timing']):g for g in source}
    data=[]
    for name in TRACES:
        data.append(sweep(table[name,'recorded'],table[name,'simultaneous']))
        print(name,round(monotonic()-started,2),'seconds elapsed',flush=True)
    (HERE/'capacity.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
    (HERE/'capacity.md').write_text(report(data))
