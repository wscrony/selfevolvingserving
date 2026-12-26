"""Repeated effects in FreeInference, with one vote per turn and no IDs in the result.
Use the throwaway input from identity_fetch.py. See identity.md for interpretation.
"""
from collections import defaultdict, Counter
from pathlib import Path
from math import ceil
import sys
import json
import hashlib

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rsi'))
from run import Profile
from audit import PROFILE, decode, order, run

def read(path):
    return json.loads(path.read_text())

def projected(path):
    data={k:v for k,v in read(HERE.parent/'traces.json').items() if k.startswith('FreeInference')}
    digest=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert digest=='72f84bb73273b4d42a958a8e3d70713928343ff841caf5c1cd61bdb7ac354cc2'
    meta=read(path)
    assert set(data)==set(meta)
    for k,rows in data.items():
        assert len(rows)==len(meta[k])
        for row,(acct,sess,ttft,stream) in zip(rows,meta[k]):
            assert len(row['steps'])==len(ttft)==len(stream)
            assert acct is not None and sess is not None
            row.update(account=acct,session=sess,ttft=ttft,stream=stream)
    return data

def measured(rows):
    """Raw observed gateway latencies. No policy is attributed to the source."""
    groups=defaultdict(Counter)
    for rank,r in enumerate(sorted(rows,key=lambda r:r['steps'][0][0])):
        q='q'+str(1+rank*4//len(rows))
        for i,(f,dt,s,step) in enumerate(zip(r['ttft'],r['observed'],r['stream'],r['steps'])):
            o=step[1]
            t=round(dt*1000)
            section='first' if i==0 else 'later'
            for key in ('all',section,q,q+'_'+section):
                c=groups[key]
                c['n']+=1
                c['ttlt_le_600s']+=int(t<=600000)
                if s!=1:continue
                c['streamed']+=1
                if f is None or not 0<=f<=t:continue
                c['valid']+=1
                c['ttft_le_6s']+=int(f<=6000)
                if o<2:continue
                c['eligible']+=1
                first=f<2000
                speed=t-f<=35*(o-1)
                c['ttft_lt_2s']+=int(first)
                c['tpot_le_35ms']+=int(speed)
                c['joint']+=int(first and speed)
    delays=[sum(r['observed'])+sum(c[2] for c in r['steps']) for r in rows]
    return dict(turns=len(rows),accounts=len(set(r['account'] for r in rows)),
                sessions=len(set(r['session'] for r in rows)),calls=groups,
                jct_le_900s=sum(round(t,3)<=900 for t in delays),
                jct_le_3600s=sum(round(t,3)<=3600 for t in delays))

def recalc(batch,policy,prof):
    trace=[]
    res=run(batch,order(batch,0),policy,prof,realtime=True,trace=trace)
    first={}
    for j,worker,t,x,end,out in trace:
        if j not in first:
            release=batch[j]['t']-batch[0]['t']
            first[j]=(x+(end-x)/out-release,end-release)
    return [(duration,*first[j]) for j,duration in enumerate(res['j'])]

def metrics(a,b,p90):
    return {'turn_p90':(a[0],b[0],p90),'turn_900s':(a[0],b[0],900),
            'turn_3600s':(a[0],b[0],3600),'first_ttft_6s':(a[1],b[1],6),
            'first_ttlt_600s':(a[2],b[2],600),'turn_over_2x':(a[0],b[0],2*a[0])}

def observations(data,prof):
    audit=read(HERE.parent/'rsi'/'audit.json')
    frozen=read(HERE.parent/'rsi'/'decisions.json')
    events={}
    for block,rec in enumerate(sorted(audit['records'],key=lambda r:(r['dataset'],r['block']))):
        month,offset=rec['dataset'],rec['first_eligible_index']
        rules=next(r for r in frozen[month] if r['block']==rec['block'])
        assert rules['decision']
        batch=data[month][offset:offset+32]
        old,new=[recalc(batch,decode(rules[k]),prof) for k in ('seed','candidate')]
        if prof==PROFILE:
            assert sum(x[0]<=rules['budget']<y[0] for x,y in zip(old,new))==rec['embargo_natural']['lost']
            assert sum(y[0]>2*x[0] for x,y in zip(old,new))==rec['embargo_natural']['twice']
        rank=sorted(range(len(batch)),key=lambda j:(batch[j]['steps'][0][0],j))
        for j,(r,x,y) in enumerate(zip(batch,old,new)):
            events.setdefault((month,offset+j),
                              dict(block=block,quartile=rank.index(j)//8,
                                   account=r['account'],session=r['session'],row=r,
                                   length=r['steps'][0][0],
                                   outcomes=metrics(x,y,rules['budget'])))
    assert len(events)==2069
    return list(events.values())

def status(rows):
    c=Counter((r['before'],r['after']) for r in rows)
    return dict(n=len(rows),met_before=c[1,1]+c[1,0],met_after=c[1,1]+c[0,1],
                lost=c[1,0],rescued=c[0,1],late_both=c[0,0])

def counts(rows,unit):
    eligible=Counter(r[unit] for r in rows if r['before'])
    lost=Counter(r[unit] for r in rows if r['before'] and not r['after'])
    saved=Counter(r[unit] for r in rows if not r['before'] and r['after'])
    missed=Counter(r[unit] for r in rows if not r['after'])
    exposed=set(r[unit] for r in rows)
    windows=defaultdict(set)
    windows_lost=defaultdict(set)
    for r in rows:
        if r['before']:
            windows[r[unit]].add(r['block'])
            if not r['after']:
                windows_lost[r[unit]].add(r['block'])
    return dict(total=len(exposed),eligible=len(eligible),
                eligible_twice=sum(n>=2 for n in eligible.values()),
                eligible_multi_window=sum(len(b)>=2 for b in windows.values()),
                newly_late=len(lost),newly_late_twice=sum(n>=2 for n in lost.values()),
                multi_window=sum(len(b)>=2 for b in windows_lost.values()),
                events_in_repeated=sum(n for n in lost.values() if n>=2),
                post_missed_twice=sum(n>=2 for n in missed.values()),
                more_misses=sum(lost[i]>saved[i] for i in exposed),
                fewer_misses=sum(lost[i]<saved[i] for i in exposed),
                same_unit_pairs=sum(n*(n-1)//2 for n in lost.values()))

def expected(rows,unit,within_length):
    """Expected unordered co-affected pairs, fixing #new misses in each cell."""
    strata=defaultdict(list)
    for r in rows:
        if r['before']:
            strata[r['block'],r['quartile'] if within_length else 0].append(r)
    pairs=0.
    previous=defaultdict(float)
    for cell in strata.values():
        n=len(cell)
        m=sum(not r['after'] for r in cell)
        for key,count in Counter(r[unit] for r in cell).items():
            if n>=2:
                pairs+=count*(count-1)/2 * (m*(m-1)/(n*(n-1)))
            pairs+=previous[key]*count*m/n
            previous[key]+=count*m/n
    return round(pairs,3)

def summarize(events,metric):
    rows=[]
    for rec in events:
        x,y,b=rec['outcomes'][metric]
        rows.append(dict(before=x<=b,after=y<=b,**{k:rec[k] for k in ['account','session','block','quartile']}))
    d=status(rows)
    d['by_length']=[status([r for r in rows if r['quartile']==i]) for i in range(4)]
    for unit in ('account','session'):
        d[unit]=counts(rows,unit)
        d[unit].update(expected_within_window=expected(rows,unit,False),
                       expected_within_window_quartile=expected(rows,unit,True))
    return d

def main(path):
    data=projected(path)
    events=observations(data,PROFILE)
    fixed=observations(data,Profile(empirical=True))
    out=dict(source_all=measured([r for values in data.values() for r in values]),
             source_matched=measured([e['row'] for e in events]),
             tests={metric:summarize(events,metric) for metric in events[0]['outcomes']},
             observed_clock={metric:summarize(fixed,metric) for metric in ['turn_900s','turn_3600s']})
    assert out['tests']['turn_p90']['lost']==77 and out['tests']['turn_over_2x']['lost']==201
    (HERE/'identity.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Aggregated',len(events),'unique turns. No account or session identifiers in the aggregate file.')

if __name__=='__main__':
    main(Path(sys.argv[1]))
