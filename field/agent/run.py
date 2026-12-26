"""Policy transfer under causal multistep replay. See README for assumptions."""
from __future__ import annotations
from dataclasses import dataclass
from heapq import heappop, heappush, heapify
from math import sqrt, ceil, isfinite
from pathlib import Path
from statistics import fmean, median
from time import perf_counter
from random import Random
import json, csv
from itertools import product

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Rule:
    # Only passed the program's current observable state at release.
    power: float = .5
    size: float = .03
    credit: float = .10
    mode: str = 'protected'

    def priority(self, service, context, protected, resident):
        if self.mode == 'fcfs':
            return 0
        if self.mode == 'plas':
            return round(1000 * service)
        value = sqrt(service) if self.power == .5 else service ** self.power
        credited = resident if self.mode == 'resident' else protected
        return round(1000 * value + self.size * context -
                     (self.credit * context if credited else 0))


PLAS = Rule(1, 0, 0, 'plas')
EIGHT = Rule()
BASE = dict(PLAS=PLAS, Eq8=EIGHT, FCFS=Rule(mode='fcfs'),
            NoBonus=Rule(credit=0), NoSize=Rule(size=0), Linear=Rule(power=1),
            Resident=Rule(mode='resident'))


def cost(prompt, output, reused):
    return .02 + (prompt - reused)/4000 + output/80


class Memory:
    """Parked KV between calls, measured in tokens. LRU within each tier."""
    def __init__(self, capacity):
        self.capacity = capacity
        self.used = self.evictions = 0
        self.entries = {}
        self.deadlines = []
        self.cold, self.hot = [], []

    def pop(self, key):
        entry = self.entries.pop(key, None)
        if entry:
            self.used -= entry[0]
            return entry[0]
        return 0

    def release(self,p,now):
        # The request was scored on the pre-release state. Relinquish protection.
        if p in self.entries:
            size,until,k = self.entries[p]
            self.entries[p] = (size,min(now,until),k)
            heappush(self.cold, (now,p,k))

    def park(self, p, turn, size, now, lifetime):
        if size > self.capacity:
            return
        while self.deadlines and self.deadlines[0][0] <= now:
            until, age, owner, k = heappop(self.deadlines)
            if owner in self.entries and self.entries[owner][1:] == (until,k):
                heappush(self.cold, (age, owner, k))
        while self.used + size > self.capacity:
            heap = self.cold or self.hot
            _, owner, k = heappop(heap)
            if owner in self.entries and self.entries[owner][2] == k:
                self.pop(owner)
                self.evictions += 1
        self.entries[p] = (size, now+lifetime, turn)
        self.used += size
        heappush(self.deadlines, (now+lifetime, now, p, turn))
        heappush(self.hot, (now, p, turn))


def replay(programs, arrivals, rule=EIGHT, *, slots=1, capacity=128000, adaptive=False, log=None, wall=None, audit=None, swap=None):
    """Continuous admissions, serial prefill, one decode stream per slot.

    A one-slot run serves one complete turn without any interruption.
    At the same timestamp, process completions first and then releases.
    """
    n = len(programs)
    assert n == len(arrivals) and n and slots > 0
    memory = Memory(capacity)
    service, elapsed = [0.]*n, [0.]*n
    ready = [(t,p,0) for p,t in enumerate(arrivals)]
    heapify(ready)
    queue, active = [], {}
    audit_queue, waiting_turns = [], set()
    gap_ema = None
    misses = hits = bonus = stale = total = turns = 0
    prefill_until = 0.
    now = 0.
    while active or ready or queue:
        next_release = ready[0][0] if ready else float('inf')
        next_completion = min((a[0] for a in active.values()),default=float('inf'))
        next_admission = max(now,prefill_until) if queue and len(active)<slots else float('inf')
        now = min(next_release,next_completion,next_admission)
        if next_completion == now:
            for p in [p for p,v in active.items() if v[0] == now]:
                _,k,started = active.pop(p)
                service[p] += now-started
                prompt,out,gap,_ = programs[p][k]
                if k+1 == len(programs[p]):
                    elapsed[p] = now-arrivals[p]
                    continue
                ttl = 2.0
                if adaptive:
                    estimate = gap_ema if gap_ema is not None else 2.
                    utilization = min(1., (memory.used + prompt + out) / max(capacity,1))
                    ttl = estimate * max(.5, prompt/20000) * max(.3,1.-utilization)
                memory.park(p,k,prompt+out,now,ttl)
                heappush(ready, (now+gap,p,k+1))
        while ready and ready[0][0] == now:
            _,p,k = heappop(ready)
            prompt,_,_,prefix = programs[p][k]
            if adaptive and k:
                gap = programs[p][k-1][2]
                gap_ema = gap if gap_ema is None else .8 * gap_ema + .2 * gap
            entry = memory.entries.get(p)
            resident = bool(entry and prefix)
            protected = bool(resident and entry[1] > now)
            key = rule.priority(service[p], prompt, protected, resident)
            memory.release(p,now)
            item = (key,now,p,k,protected)
            heappush(queue, item)
            if audit is not None:
                heappush(audit_queue, (round(service[p]*1000),now,p,k,item))
                waiting_turns.add((p,k))
        if len(active) < slots and queue and now >= prefill_until:
            key,released,p,k,protected = heappop(queue)
            if swap and (p,k)==swap[:2]:
                # Offline intervention. Change exactly one action, then resume Eq8.
                alternative = next(v for v in queue if v[2:4]==swap[2:])
                queue.remove(alternative)
                heapify(queue)
                heappush(queue, (key,released,p,k,protected))
                key,released,p,k,protected = alternative
                swap = None
            if audit is not None:
                waiting_turns.remove((p,k))
            # Read-only diagnostics. Compare the chosen job with the PLAS alternative
            # in this same queue, after the priority decision has been made.
            if audit is not None and queue:
                audit['contested'] += 1
                def alt_key(v):
                    return (round(service[v[2]]*1000),v[1],v[2])
                while audit_queue[0][2:4] not in waiting_turns:
                    heappop(audit_queue)
                opponent = audit_queue[0][-1]
                if alt_key(opponent)<(round(service[p]*1000),released,p):
                    ok,_,op,oi,oh = opponent
                    audit['overrides'] += 1
                    sel = programs[p][k]
                    alt = programs[op][oi]
                    audit['longer_out'] += int(sel[1]>alt[1])
                    audit['double_out'] += int(sel[1]>=2*alt[1])
                    def duration_if_next(j,s):
                        return cost(s[0],s[1],min(s[0],s[3],memory.entries.get(j,(0,))[0]))
                    terminal = oi+1==len(programs[op]) and k+1<len(programs[p])
                    blocked = terminal and duration_if_next(p,sel)>duration_if_next(op,alt)
                    audit['blocked_terminal']=audit.get('blocked_terminal',0)+int(blocked)
                    first_double = sel[1]>=2*alt[1] and 'example' not in audit
                    first_blocked = blocked and 'terminal' not in audit
                    if first_double or first_blocked:
                        def row(j,i,kf,h):
                            v,output,_,h0=programs[j][i]
                            reuse_now=min(v,h0,memory.entries.get(j,(0,))[0])
                            return dict(session=j,turn=i,attained=round(service[j],6),
                                        reused_now=reuse_now,cost_if_next=round(cost(v,output,reuse_now),6),
                                        prompt=programs[j][i][0],protected=h,
                                        score=kf,output=programs[j][i][1])
                        if first_double:
                            audit['example'] = [row(p,k,key,protected),row(op,oi,ok,oh)]
                        if first_blocked:
                            audit['terminal'] = [row(p,k,key,protected),row(op,oi,ok,oh)]
            prompt,out,_,prefix = programs[p][k]
            reused = min(memory.pop(p),prefix,prompt)
            if k and prefix:
                hits += int(reused > 0)
                misses += int(not reused)
            stale += int(protected and not reused)
            bonus += int(protected)
            turns += 1
            total += reused
            duration = cost(prompt,out,reused) if wall is None else wall[p][k]
            if log is not None:
                log.append((p,k,released,now,key,reused,duration,protected))
            prefill = cost(prompt,0,reused) if wall is None else 0.
            prefill_until = now+prefill
            for a in active.values():
                a[0] += prefill
            active[p] = [now+duration, k, now]
    assert swap is None
    assert min(elapsed)>0 and turns == sum(map(len,programs))
    return elapsed, dict(reused=total, hits=hits, misses=misses, protected=bonus,
                         stale=stale, evictions=memory.evictions)

def schedules(data):
    work = sum(cost(s[0],s[1],min(s[3],s[0])) for x in data for s in x['steps'])
    starts = [float(x['t'])-float(data[0]['t']) for x in data]
    assert starts[0] == 0 and all(a<=b for a,b in zip(starts, starts[1:]))
    def scale(times, load):
        return [t / times[-1] * (work/load) for t in times]
    result = {'observed': starts}
    if starts[-1] > 0:
        result.update(low=scale(starts,.65), high=scale(starts,1.20),
                      four=scale(starts,1.20), tight=scale(starts,1.20), wide=scale(starts,1.20))
    for seed in range(5):
        rng = Random(seed)
        times = [0.]
        for _ in starts[1:]:
            times.append(times[-1]+rng.expovariate(1))
        result['poisson'+str(seed)] = scale(times,1.2)
    return result


def fit(programs, arrivals):
    """Independent bounded mutation search. Only the two published anchors come from the paper."""
    rng = Random(42)
    best = float('inf')
    tried = set()
    choices = []
    axes = ([.25,.5,.75,1.],[0,.015,.03,.06,.12],[0,.025,.05,.10,.20])
    catalog = list(product(*axes))
    attempts = 0
    while len(tried)<50:
        attempts += 1
        if len(tried)<2:
            r = [PLAS,EIGHT][len(tried)]
        elif attempts>=150:
            r = Rule(*rng.choice([row for row in catalog if row not in tried]))
        else:
            parent = rng.choice(sorted(choices,key=lambda x:x[0])[:5])[1]
            c = [parent.power,parent.size,parent.credit]
            i = rng.randrange(3)
            c[i] = rng.choice(axes[i])
            r = Rule(*c)
        key = (r.power, r.size, r.credit)
        if key in tried:
            continue
        tried.add(key)
        value = fmean(replay(programs,arrivals,r)[0])
        choices.append((value,r))
        if value < best:
            best, winner = value,r
    return winner, [round(x[0],5) for x in choices]


def quantile(a,q):
    return sorted(a)[ceil(q*len(a))-1]


def stats(values, source, diag):
    return dict(mean=round(fmean(values),5), p95=round(quantile(values,.95),5),
        median=round(median(values),5), delta_pct=round(100*(fmean(values)/fmean(source)-1),4),
        slower_20pct=sum(v>1.20*b+1.e-8 for v,b in zip(values,source)),
        faster_20pct=sum(v<.80*b-1.e-8 for v,b in zip(values,source)), **diag)


def evaluate(name,data):
    n = len(data)
    if n < 8:
        raise ValueError('At least 8 programs needed')
    cut = min(30,n//4)
    train,test = data[:cut], data[cut:]
    for x in data:
        assert isfinite(x['t']) and x['steps'] and x['steps'][0][3]==0
        for a,b,g,h in x['steps']:
            assert a>0 and b>0 and g>=0 and 0<=h<=a
    tstarts = schedules(train)
    selected,curve = fit([x['steps'] for x in train],tstarts.get('high',tstarts['poisson0']))
    jobs = [x['steps'] for x in test]
    traces = schedules(test)
    result = dict(train=cut,n=len(jobs),calls=sum(map(len,jobs)),train_mean_s=curve[:2]+[min(curve)],
                  winner=vars(selected),results={})
    measured = [x.get('observed',[]) for x in test]
    if 'high' in traces and all(len(x)==len(y) and min(x)>0 for x,y in zip(measured,jobs)):
        traces['fixed_wall'] = traces['high']
    rows = []
    for scenario, starts in traces.items():
        timings = {}
        rules = dict(BASE,Tuned=selected, EMA=PLAS)
        for label,rule in rules.items():
            if (scenario.startswith('poisson') or scenario in ('four','tight','wide')) and label not in ('PLAS','Eq8','NoBonus','Tuned'):
                continue
            audit = None
            if label=='Eq8' and scenario in ('observed','high','low'):
                audit = dict(contested=0,overrides=0,longer_out=0,double_out=0)
                result.setdefault('audits',{})[scenario] = audit
            elapsed,diag = replay(jobs,starts,rule,adaptive=label=='EMA',
                wall=measured if scenario=='fixed_wall' else None,audit=audit,
                slots=4 if scenario=='four' else 1,
                capacity={'tight':32000,'wide':512000}.get(scenario,128000))
            for which in ('example','terminal'):
                if audit is None or which not in audit:
                    continue
                a,b=audit[which]
                override=(a['session'],a['turn'],b['session'],b['turn'])
                changed,_=replay(jobs,starts,rule,swap=override)
                for v in (a,b):
                    v['jct_s'] = round(elapsed[v['session']],6)
                    v['jct_s_if_swapped'] = round(changed[v['session']],6)
                audit[which+'_swap_mean_change_s'] = round(fmean(changed)-fmean(elapsed),6)
            if label=='PLAS':
                source = elapsed
            metrics = stats(elapsed,source,diag)
            rows.append(dict(dataset=name,scenario=scenario,policy=label,span_s=round(starts[-1],5),**metrics))
            timings[label] = metrics
        if scenario.startswith('poisson'):
            result.setdefault('poisson_delta_pct',[]).append(timings['Eq8']['delta_pct'])
        else:
            result['results'][scenario]=timings
    return result,rows


def transfer(data,results):
    """Apply each frozen training winner to every target without retuning."""
    rows=[]
    for target,rec in results.items():
        if 'results' not in rec or 'high' not in rec['results']:
            continue
        test=data[target][rec['train']:]
        jobs=[x['steps'] for x in test]
        starts=schedules(test)['high']
        seed=replay(jobs,starts,PLAS)[0]
        for origin,other in results.items():
            if 'winner' not in other:
                continue
            elapsed,_=replay(jobs,starts,Rule(**other['winner']))
            metrics=stats(elapsed,seed,{})
            if origin==target:
                assert metrics['mean']==rec['results']['high']['Tuned']['mean']
            rows.append(dict(origin=origin,target=target,n=len(test),**metrics))
    if rows:
        with (HERE/'transfer.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def published_rates(data,results):
    """Appendix A arrival rates, independent of the workload-normalized stress cells."""
    rows=[]
    pressure=[]
    for name,rec in results.items():
        if 'results' not in rec:
            continue
        jobs=[x['steps'] for x in data[name][rec['train']:]]
        for rate in (.02,.04,.06,.08,.10):
            for seed in range(5):
                rng=Random(seed)
                times=[0.]
                for _ in jobs[1:]:
                    times.append(times[-1]+rng.expovariate(rate))
                for size in ([128000,32000,512000] if rate==.02 else [128000]):
                    base,bdiag=replay(jobs,times,PLAS,capacity=size)
                    winner,wdiag=replay(jobs,times,EIGHT,capacity=size)
                    row=dict(dataset=name,n=len(jobs),jps=rate,seed=seed,
                             plas_mean=round(fmean(base),5),**stats(winner,base,{}))
                    if size==128000:
                        rows.append(row)
                    if rate==.02:
                        delta_service=(bdiag['reused']-wdiag['reused'])/4000/len(jobs)
                        delta_wait=fmean(winner)-fmean(base)-delta_service
                        pressure.append(dict(**row,capacity=size,
                            plas_evictions=bdiag['evictions'],eq8_evictions=wdiag['evictions'],
                            plas_reused=bdiag['reused'],eq8_reused=wdiag['reused'],
                            mean_service_change_s=round(delta_service,6),
                            mean_wait_change_s=round(delta_wait,6)))
    if pressure:
        with (HERE/'pressure.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(pressure[0]))
            w.writeheader()
            w.writerows(pressure)
    if rows:
        with (HERE/'rates.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def main():
    started = perf_counter()
    data=json.loads((HERE.parent/'traces.json').read_text())
    results, rows = {}, []
    for name,sessions in data.items():
        if len(sessions)<8:
            results[name] = {'excluded_n_lt_8':len(sessions)}
            continue
        r,rr = evaluate(name,sessions)
        rows.extend(rr)
        results[name] = r
        brief = {k:[v['PLAS']['mean'],v['Eq8']['mean'],v['Eq8']['delta_pct'],v['NoBonus']['delta_pct'],
                     v['Eq8']['slower_20pct'],v['Tuned']['delta_pct']] for k,v in r['results'].items()}
        print('AGENT',name,r['train'],r['n'],r['calls'],brief,r['poisson_delta_pct'],flush=True)
    assert rows
    transfer(data,results)
    published_rates(data,results)
    with (HERE/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (HERE/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
    print('AGENT seconds',round(perf_counter()-started,3))


if __name__ == '__main__':
    main()
