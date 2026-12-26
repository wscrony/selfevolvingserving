"""Two-stage stress test. Add a simulated queue in front of fixed gateway timings.

The trace's own wait, model work and network time cannot be decomposed.
The resulting latencies test incremental scheduling effects, not production forecasts.
"""
from identity import (HERE, Profile, decode, order, projected, read, run, status,
                      counts, expected, Counter, defaultdict, json, sys, Path)

def shadow(batch, policy):
    trace=[]
    out=run(batch, order(batch,0),policy,Profile(empirical=True),realtime=True,trace=trace)
    free=[r['t']-batch[0]['t'] for r in batch]
    queues=[[] for r in batch]
    for j,_,t,_,end,_ in trace:
        idx=len(queues[j])
        gap=batch[j]['steps'][idx][2]
        q=round((t-free[j])*1000)
        assert q>=0 and abs(t-free[j]-q/1000)<.000001
        queues[j].append(q)
        free[j]=end+gap
    for j,r in enumerate(batch):
        assert len(queues[j])==len(r['steps'])
        raw=sum(r['observed'])+sum(x[2] for x in r['steps'])
        assert abs(out['j'][j]-raw-sum(queues[j])/1000)<.000001
    return queues

def passes(f,t,o,wait=0):
    return f+wait<2000 and t-f<=35*(o-1)

def select(data):
    audit=read(HERE.parent/'rsi'/'audit.json')
    frozen=read(HERE.parent/'rsi'/'decisions.json')
    turns=set()
    for block,rec in enumerate(sorted(audit['records'],key=lambda r:(r['dataset'],r['block']))):
        month,offset=rec['dataset'],rec['first_eligible_index']
        rules=next(r for r in frozen[month] if r['block']==rec['block'])
        assert rules['decision']
        batch=data[month][offset:offset+32]
        old,new=[shadow(batch,decode(rules[k])) for k in ('seed','candidate')]
        rank=sorted(range(len(batch)),key=lambda j:(batch[j]['steps'][0][0],j))
        for j,r in enumerate(batch):
            if (month,offset+j) in turns:continue
            turns.add((month,offset+j))
            for k,((p,o,_,_),dt,f,s) in enumerate(zip(r['steps'],r['observed'],r['ttft'],r['stream'])):
                t=round(dt*1000)
                if s!=1 or f is None or not 0<=f<=t or o<2:continue
                measured=passes(f,t,o)
                a=passes(f,t,o,old[j][k])
                b=passes(f,t,o,new[j][k])
                assert measured or not (a or b)
                yield dict(account=r['account'],session=r['session'],quartile=rank.index(j)//8,
                           block=block,before=a,after=b,raw=measured,first=k==0,within64=p<=65536)
    assert len(turns)==2069

def summarize(rows):
    d=status(rows)
    d['met_gateway']=sum(r['raw'] for r in rows)
    d['by_length']=[status([r for r in rows if r['quartile']==i]) for i in range(4)]
    for k in ['account','session']:
        d[k]=counts(rows,k)
        d[k].update(expected_within_window=expected(rows,k,False),
                    expected_within_window_quartile=expected(rows,k,True))
    return d

def main(path):
    data=projected(path)
    rows=list(select(data))
    gateway=defaultdict(Counter)
    for turns in data.values():
        for r in turns:
            for k,((p,o,_,_),dt,f,s) in enumerate(zip(r['steps'],r['observed'],r['ttft'],r['stream'])):
                t=round(dt*1000)
                if s!=1 or f is None or not 0<=f<=t or o<2:continue
                for key in ('all','first' if k==0 else 'later'):
                    c=gateway[key]
                    c['eligible']+=1
                    c['joint']+=int(passes(f,t,o))
                    if p<=65536:
                        c['eligible64']+=1
                        c['joint64']+=int(passes(f,t,o))
                        c['ttft64']+=int(f<2000)
                        c['tpot64']+=int(t-f<=35*(o-1))
    out=dict(gateway=gateway)
    for s in ['all','first','later']:
        group=[r for r in rows if s=='all' or r['first']==(s=='first')]
        out[s]=summarize(group)
        out[s+'_64k']=summarize([r for r in group if r['within64']])
    if (HERE/'identity.json').is_file():
        check=read(HERE/'identity.json')
        for key in ('all','first','later'):
            c=check['source_matched']['calls'][key]
            assert out[key]['n']==c['eligible'] and out[key]['met_gateway']==c['joint']
            assert gateway[key]['joint']==check['source_all']['calls'][key]['joint']
    (HERE/'identity_stress.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Verified all incremental waits. Published aggregate counts only.')

if __name__=='__main__':
    main(Path(sys.argv[1]))
