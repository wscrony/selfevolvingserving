"""A bounded ShadowSched reconstruction. All clocks below are seconds."""
from collections import OrderedDict, deque
from copy import deepcopy
from math import ceil
from random import Random
from statistics import fmean

# Wang et al., Table 1 & Apps. A/B. Four indicators. Normalization is ours.
BASE = 'Chat-C1'
WEIGHTS = {
    BASE: (10,20,0,0), 'Chat-C2':(10,50,0,0), 'Chat-C3':(10,10,50,0),
    'Chat-C4':(50,25,0,30), 'Agent-C1':(80,10,20,0), 'Agent-C2':(80,10,30,0),
    'Agent-C3':(30,0,20,30), 'Agent-C4':(50,10,30,20),
    'Load':(0,50,0,0), 'Tokens':(0,0,20,0)
}
TRIALS = list(WEIGHTS) + ['Astra']
CONTROLS = ['Dynamo', 'LMetric', 'RoundRobin']
BLOCK = 512

class Slot:
    def __init__(self, capacity):
        self.cap = capacity // BLOCK
        self.cache = OrderedDict()
        self.pending = deque()
        self.free = self.virtual = 0.
        self.snap, self.queue, self.sent = -1, 0, 0

    def reveal(self, t):
        while self.pending and self.pending[0][0] <= t:
            end, prefix, save = self.pending.popleft()
            if save:
                if len(prefix) >= self.cap:
                    # Distinct full blocks displace the whole previous cache.
                    self.cache = OrderedDict.fromkeys(prefix[-self.cap:]) if self.cap else OrderedDict()
                    continue
                for b in prefix:
                    self.cache[b] = None
                    self.cache.move_to_end(b)
                while len(self.cache) > self.cap:
                    self.cache.popitem(last=False)
        tick = int(t * 20)
        if self.snap != tick:
            self.snap, self.queue, self.sent = tick, max(len(self.pending)-1, 0), 0

    def hit(self, prefix):
        for pos, block in enumerate(prefix):
            if block not in self.cache:
                return pos * BLOCK
        return len(prefix) * BLOCK

class Fleet:
    def __init__(self, speed=16000, width=4, capacity=128*1024, tie_seed=None):
        self.slots = [Slot(capacity) for _ in range(width)]
        self.speed, self.rr = speed, 0
        self.rng = Random(2626)
        self.tie = Random(tie_seed) if tie_seed is not None else None

    def fork(self):
        return deepcopy(self)

    def route(self, request, policy, loss, scale):
        t, n, prefix, u = request
        speed = self.speed
        weights = WEIGHTS.get(policy, WEIGHTS[BASE])
        scores, detached = [], []
        for i,s in enumerate(self.slots):
            s.reveal(t)
            h = s.hit(prefix)
            wait = max(0.,s.free - t)
            dur = .020 + (n-h)/speed
            load = len(s.pending)
            # Normalization and ties are explicit assumptions, not vendor details.
            a,b,c,d = weights
            score = a*h/n - b*load - c*wait*speed/8192 - d*(load>0)
            if policy == 'Astra':
                # Wang et al., App. D's Qwen-Plus short adjustments.
                score -= 16*(max(s.virtual-t,0.) + dur)/.05 + 4*s.queue + 16*s.sent
            elif policy == 'Dynamo':
                score = -(wait*speed + n-h)
            elif policy == 'LMetric':
                score = -(wait*speed + n-h)*(load+1)
            elif policy == 'RoundRobin':
                score = -abs(i-self.rr)
            scores.append(score)
            detached.append((wait,h,dur))
        if policy == 'Astra':
            a,b = sorted(range(len(scores)),key=scores.__getitem__,reverse=True)[:2]
            i = b if self.rng.random() > 1/(1+2**(scores[b]-scores[a])) else a
        elif self.tie is not None:
            draw = self.tie.random()
            best = max(scores)
            ties = [j for j,value in enumerate(scores) if value==best]
            i = ties[int(draw*len(ties))]
        else:
            i = max(range(len(scores)),key=scores.__getitem__)
        self.rr = (self.rr+1) % len(self.slots)
        s = self.slots[i]
        wait, h, dur = detached[i]
        s.sent += 1
        s.virtual = max(t,s.virtual)+dur
        # Prefix hit determined and reserved at dispatch. Save becomes visible at completion.
        s.free = t + wait + .020 + (n-h)/(speed*scale)
        s.pending.append((s.free,prefix,u>=loss))
        best_now = min(w+.020+(n-hit)/(speed*scale) for w,hit,_ in detached)
        return (t, s.free-t, wait, h, n, i, best_now)

    def drive(self, requests, policy=BASE, loss=0., scale=1.):
        return [self.route(r,policy,loss,scale) for r in requests]

def summarize(rows):
    t,ttft,wait,hit,n,slot,best_now = zip(*rows)
    x = sorted(ttft)
    return dict(count=len(x), mean=fmean(x), p90=x[ceil(.90*len(x))-1],
                p99=x[ceil(.99*len(x))-1], delay=fmean(wait),
                reuse=100*sum(hit)/sum(n),
                all_routes_late=sum(a > .8+b/2040+1e-8 for a,b in zip(best_now,n)),
                tight_missed=sum(a > .4+b/4100 for a,b in zip(ttft,n)),
                missed=sum(a > .8+b/2040 for a,b in zip(ttft,n)))

def gate(pred,ref,start,bins):
    """Evaluate the incumbent only. Ref must be a paired independent execution."""
    accum = [[0.,0.] for _ in range(bins)]
    assert len(pred) == len(ref)
    for p,r in zip(pred,ref):
        assert p[0]==r[0] and p[4]==r[4]
        pair = accum[int((p[0]-start)//300)]
        pair[0] += p[1]
        pair[1] += r[1]
    err = [abs(p/r-1)*100 for p,r in accum if r]
    mape = fmean(err)
    return dict(bins=len(err), mape=mape, worst=max(err),
                passes=len(err)==bins and mape<=8.+1e-9, full_span=bins==72 and len(err)==72)

def trial(name, requests, layout, speed=16000, width=4, k=3, incumbent=BASE, conditions=(('matched',0,1),)):
    search_start, valid_start, test_start, stop = layout
    warm, train, valid, test = [[r for r in requests if lo<=r[0]<hi] for lo,hi in
        [(0,search_start),(search_start,valid_start),(valid_start,test_start),(test_start,stop)]]
    assert train and valid and test and (test_start-valid_start)%300==0
    shadow = Fleet(speed, width)
    shadow.drive(warm,incumbent)
    search = {p:summarize(shadow.fork().drive(train,p))['mean'] for p in dict.fromkeys(TRIALS+[incumbent])}
    picks = sorted([p for p in TRIALS if p!=incumbent], key=search.get)[:k]
    shadow.drive(train,incumbent)
    predicted = {p:shadow.fork().drive(valid,p) for p in [incumbent]+picks}
    sim = {p:summarize(rows) for p,rows in predicted.items()}
    chosen = min(sim,key=lambda p:sim[p]['mean'])
    result=[]
    for label,loss,scale in conditions:
        # Physical side is a *second simulation*, never production ground truth.
        reference = Fleet(speed,width)
        reference.drive(warm,incumbent,loss,scale)
        reference.drive(train,incumbent,loss,scale)
        actual = {p:reference.fork().drive(valid,p,loss,scale) for p in [incumbent]+picks}
        fit = gate(predicted[incumbent],actual[incumbent],valid_start,(test_start-valid_start)//300)
        recommendation = chosen if fit['passes'] else incumbent
        reference.drive(valid,incumbent,loss,scale)
        held = {p:reference.fork().drive(test,p,loss,scale) for p in dict.fromkeys([incumbent,chosen]+CONTROLS)}
        report = {p:summarize(v) for p,v in held.items()}
        true = {p:summarize(v) for p,v in actual.items()}
        vs = report[incumbent]
        picked = report[chosen]
        def pct(new,old): return 100*(new/old-1)
        # One-to-one paired outcomes on the held-out window, preserving request order.
        common = fresh = saved = wait_caused = no_route = 0
        worst = None
        for before, after in zip(held[incumbent],held[chosen]):
            bound = .8 + before[4]/2040
            if before[1] > bound:
                saved += after[1] <= bound
                common += after[1] > bound
            elif after[1] > bound:
                fresh += 1
                no_route += after[6] > bound + 1e-8
                wait_caused += after[1] - after[2] <= bound
                if not worst or after[1]-bound > worst['late']:
                    worst = dict(arrival=before[0], tokens=before[4], bound=bound, before=before[1],
                                 after=after[1], wait=after[2], prior_wait=before[2],
                                 oldhit=before[3], newhit=after[3], best_now=after[6], late=after[1]-bound)
        assert common + saved == vs['missed'] and common + fresh == picked['missed']
        result.append(dict(trace=name,incumbent=incumbent, speed=speed, servers=width, condition=label,
            new_misses=fresh, new_no_route=no_route, rescued=saved, still_late=common, cleared_without_wait=wait_caused,
            **{'case_'+k:v for k,v in (worst or {}).items()},
            train=len(train), validation=len(valid), test=len(test), top='|'.join(picks),
            candidate=chosen, mape=fit['mape'], windows=fit['bins'], peak_error=fit['worst'],
            full_duration=fit['full_span'], check=fit['passes'], selected=recommendation,
            predicted_change=pct(sim[chosen]['mean'],sim[incumbent]['mean']),
            paired_change=pct(true[chosen]['mean'],true[incumbent]['mean']),
            held_change=pct(picked['mean'],vs['mean']),
            held_p99_change=pct(picked['p99'],vs['p99']),
            accepted_change=pct(report[recommendation]['mean'],vs['mean']),
            accepted_p99_change=pct(report[recommendation]['p99'],vs['p99']),
            **{role+'_'+key:value for role,s in [('baseline',vs),('candidate',picked),
             ('chosen_valid',true[chosen]),('base_valid',true[incumbent]),
             ('chosen_pred',sim[chosen]),('base_pred',sim[incumbent])] for key,value in s.items() if key!='count'},
            **{p:report[p]['mean'] for p in CONTROLS},
            **{'search_'+p:s for p,s in search.items()},
            **{'val_'+p:sim[p]['mean'] for p in sim}))
    return result
