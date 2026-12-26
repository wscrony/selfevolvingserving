"""Re-implement Lan et al. §§4.1,5.2 for co-located workers.
Order scoring uses a common clock and verifies sustained runnable demand.
The candidate grammar, service model and deadline probes are ours.
"""
from heapq import heappop,heappush
from statistics import geometric_mean
from collections import OrderedDict,deque
from dataclasses import dataclass
from typing import NamedTuple

class Policy(NamedTuple):
    limit:int
    order:str
    placement:str
    cap:int=99
    def tag(self):return f'{self.limit}/{self.order}/{self.placement}/{self.cap}'
    def pick(self,waiting,t,prompts,arrivals):
        if self.order=='fifo':return 0
        sign=-1 if self.order=='long' else 1
        if self.order=='age':
            return min(range(len(waiting)),key=lambda k:prompts[waiting[k]]-500*(t-arrivals[waiting[k]]))
        return min(range(len(waiting)),key=lambda k:sign*prompts[waiting[k]])
    def route(self,sizes,hits,owner):
        options=[i for i,n in enumerate(sizes) if n<self.cap] or range(len(sizes))
        def score(i):
            if self.placement=='stick':return (int(i!=owner),sizes[i],i)
            if self.placement=='queue':return (sizes[i],-hits[i],i)
            if self.placement=='hybrid':return (sizes[i]-hits[i]/16000,-hits[i],i)
            if self.placement=='tier':return (sizes[i]-min(3,hits[i]//4000),-hits[i],i)
            raise KeyError(self.placement)
        return min(options,key=score)

@dataclass(frozen=True)
class Profile:
    replicas:int=2
    kv:int=128000
    pre:float=4000
    dec:float=80
    gap_scale:float=1
    reuse:bool=True
    empirical:bool=False
    streams:int=1
    remove_done:bool=False
    def service(self,row,k,hit):
        p,o,gap,_=row['steps'][k]
        if self.empirical:
            return 0., max(.001,row['observed'][k])
        return .02+(p-hit)/self.pre,o/self.dec
    def alone(self,r):
        total=0.
        for k,(p,o,g,h) in enumerate(r['steps']):
            hit=h if self.reuse and k and sum(r['steps'][k-1][:2])<=self.kv else 0
            total+=sum(self.service(r,k,hit))+g*self.gap_scale
        return total

def fitness(ratios):
    return min(ratios) if min(ratios)<1 else geometric_mean(ratios)

def run(rows,order,policy,prof,window=None,realtime=False,switch=None,trace=None):
    n=len(rows);R=prof.replicas;S=prof.streams
    arrival=[r['t']-rows[0]['t'] if realtime else 0. for r in rows]
    first=[r['steps'][0][0] for r in rows];turn=[0]*n;finish=[None]*n
    owner=[-1]*n;begin=[None]*n
    cache=[OrderedDict() for _ in range(R)];used=[0]*R
    queues=[deque() for _ in range(R)];busy=[0]*R
    calls=active=tok=hits=prompt=moves=evicts=0
    events=[];waiting=[];ready=[];emits=[];qtime=0.;clock=0.;sustain=True
    epoch=0
    for i,j in enumerate(order):heappush(events,(arrival[j],2,i,j,-1))
    while events:
        t=events[0][0]
        if window and min(t,window[1])>max(clock,window[0]) and len(waiting)+sum(map(len,queues))<R:
            sustain=False
        clock=t
        if switch and t>=switch[0] and epoch==0:policy=switch[1];epoch=1
        while events and events[0][0]==t:
            _,kind,_,j,b=heappop(events)
            if kind==2:waiting.append(j)
            elif kind==1:ready.append(j)
            else:
                busy[b]-=1
                k=turn[j];steps=rows[j]['steps'];p,o,g,_=steps[k]
                if p+o<=prof.kv and not (prof.remove_done and k+1==len(steps)):
                    cache[b][j]=p+o;used[b]+=p+o
                    while used[b]>prof.kv:
                        used[b]-=cache[b].popitem(last=False)[1];evicts+=1
                turn[j]+=1
                if turn[j]==len(steps):finish[j]=t;active-=1
                elif g<=0 or prof.gap_scale==0:ready.append(j)
                else:heappush(events,(t+g*prof.gap_scale,1,j,j,-1))
        while active<policy.limit and waiting:
            j=waiting.pop(policy.pick(waiting,t,first,arrival));active+=1;ready.append(j)
        for j in ready:
            p,o,g,h=rows[j]['steps'][turn[j]]
            hs=[min(cache[b].get(j,0),h) if prof.reuse and owner[j]==b else 0 for b in range(R)]
            b=policy.route([busy[r]+len(queues[r]) for r in range(R)],hs,owner[j])
            if owner[j] not in (-1,b):moves+=1
            queues[b].append((j,t))
        ready.clear()
        for b in range(R):
            while queues[b] and busy[b]<S:
                j,a=queues[b].popleft();qtime+=t-a
                k=turn[j];p,o,g,h=rows[j]['steps'][k]
                old=owner[j]
                keep=cache[old].pop(j,0) if old>=0 else 0
                if old>=0:used[old]-=keep
                hit=min(h,keep) if prof.reuse and old==b else 0
                if begin[j] is None:begin[j]=t
                owner[j]=b
                pf,dc=prof.service(rows[j],k,hit)
                end=t+pf+dc
                if trace is not None: trace.append((j,b,t,t+pf,end,o))
                emits.append((t+pf,end,o))
                tok+=o;calls+=1;prompt+=p;hits+=hit
                busy[b]+=1
                heappush(events,(end,0,j,j,b))
    assert all(x is not None for x in finish) and active==0 and calls==sum(len(r['steps']) for r in rows)
    def tokens(a,b):
        return sum(max(0,min(b,y)-max(a,x))*o/(y-x) for x,y,o in emits)
    ok=sustain and (not window or clock>=window[1])
    J=[x-a for x,a in zip(finish,arrival)]
    rate=tokens(*window)/(window[1]-window[0]) if window else tok/clock
    last=total=slope=0.
    for edge,delta in sorted((e,z*o/(y-x)) for x,y,o in emits for e,z in ((x,1),(y,-1))):
        if slope>0 and total+(edge-last)*slope>=.9*tok:
            t90=last+(.9*tok-total)/slope;break
        total+=(edge-last)*slope;last=edge;slope+=delta
    return dict(rate=rate,sustained=ok,j=J,start=[x-a for x,a in zip(begin,arrival)],tok=tok,calls=calls,
                full=tok/clock,t90=.9*tok/t90,reuse=hits/prompt,moves=moves,evicts=evicts,queue=qtime/calls)
