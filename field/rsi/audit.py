"""Post-selection audits of frozen policy pairs. No policy selection on test jobs."""
from collections import Counter
from pathlib import Path
from statistics import mean
from bisect import bisect_right
import hashlib
import json
from run import Policy, Profile, run, fitness, order, ref

HERE = Path(__file__).resolve().parent
PROFILE = Profile()
N = 32
VALIDATION = (3, 4, 5, 6)
HELD_OUT = (7, 8, 9, 10)


def decode(tag):
    limit, order_name, routing, cap = tag.split('/')
    return Policy(int(limit), order_name, routing, int(cap))


class Recorder:
    """Forward decisions unchanged, and record actual first admissions by job ID."""
    def __init__(self, policy, labels):
        self.limit, self.route = policy.limit, policy.route
        self.policy, self.labels, self.actual = policy, labels, []

    def pick(self, waiting, t, prompts, arrivals):
        choice = self.policy.pick(waiting, t, prompts, arrivals)
        self.actual.append(self.labels[waiting[choice]])
        return choice


def reference_clock(rows):
    result = run(rows, order(rows, 0), ref, PROFILE)
    return result['tok'] / result['full']


def gate(rows, policies, shuffles, end, waves=False, expected=None):
    """Exact scoring for the frozen reference, selected seed and promoted policy."""
    common = (.05*end, .50*end)
    rates, valid, actual = [[], [], []], [True]*3, [[], [], []]
    for number in shuffles:
        sequence = order(rows, number)
        # Assign the same ordered jobs to four waves of eight, retaining identities.
        # The engine takes the first row as the time origin, so reindex for waves.
        if waves:
            batch = [dict(rows[j], t=(k//8)*.01*end) for k,j in enumerate(sequence)]
            labels = sequence
            dispatch = list(range(N))
        else:
            batch, labels, dispatch = rows, list(range(N)), sequence
        for i, policy in enumerate(policies):
            recorder = Recorder(policy, labels)
            result = run(batch, dispatch, recorder, PROFILE, common, realtime=waves)
            assert sorted(recorder.actual) == list(range(N))
            actual[i].append(tuple(recorder.actual))
            rates[i].append(result['rate'])
            valid[i] &= result['sustained'] and result['rate'] > 0
            if expected is not None:
                # The reindexing itself must not account for an observed difference.
                identity = [dict(rows[j], t=0.) for j in sequence]
                control = run(identity, list(range(N)), policy, PROFILE, common, realtime=True)
                assert abs(control['rate'] - result['rate']) < 1.e-8
                assert control['sustained'] == result['sustained']
    result = dict(valid=valid, orders=[len(set(x)) for x in actual],
                  rates=[len(set(round(v,9) for v in x)) for x in rates])
    if all(valid):
        a,b = [[value/r for value,r in zip(x,rates[0])] for x in rates[1:]]
        seed, winner = fitness(a), fitness(b)
        result.update(min_ref_ratio=round(min(b),7), score_delta_pct=round(100*(winner/seed-1),6),
                      below_ref=min(b)<1, below_seed=winner<seed, passes=min(b)>=1 and winner>seed)
        if expected is not None:
            assert result['passes']
            assert [round(x,6) for x in b]==expected['reference']
            assert abs(result['score_delta_pct']-expected['valid_pct'])<1.e-5
    elif expected is not None:
        raise AssertionError('An original promotion failed the replay')
    return result


def probe(rows, policies, budget, natural=False):
    a,b = [run(rows,order(rows,0),p,PROFILE,realtime=natural) for p in policies[1:]]
    assert a['calls']==b['calls'] and a['tok']==b['tok']
    pairs = list(zip(a['j'],b['j']))
    return dict(t90=round(100*(b['t90']/a['t90']-1),7),
                drain=round(100*(b['full']/a['full']-1),7),
                jct=round(100*(mean(b['j'])/mean(a['j'])-1),7),
                twice=sum(y>2*x for x,y in pairs),half=sum(x>2*y for x,y in pairs),
                old=sum(x>budget for x,y in pairs),new=sum(y>budget for x,y in pairs),
                lost=sum(x<=budget<y for x,y in pairs),saved=sum(y<=budget<x for x,y in pairs))


def milliseconds(seconds):
    return round(1000*seconds)


def finish(job):
    assert len(job['observed']) == len(job['steps'])
    return milliseconds(job['t']) + sum(map(milliseconds,job['observed'])) + sum(
        milliseconds(step[2]) for step in job['steps'])


def evaluate(name,data,records):
    starts = [milliseconds(x['t']) for x in data]
    assert starts == sorted(starts)
    out = []
    prior_end = -1
    for rec in records:
        if not rec['decision']:
            continue
        i=rec['block']*2*N
        train, test = data[i:i+N], data[i+N:i+2*N]
        assert len(train)==len(test)==N
        policy = (ref,decode(rec['seed']),decode(rec['candidate']))
        budget = rec['budget']
        end=reference_clock(train)
        test_end=reference_clock(test)
        cutoff=max(map(finish,train))
        first=bisect_right(starts,cutoff,lo=i+N)
        fresh=data[first:first+N]
        r=dict(dataset=name,block=rec['block'],rank=policy[2].order,
               overlap=sum(milliseconds(x['t'])<cutoff for x in test),
               tie=sum(milliseconds(x['t'])==cutoff for x in test),
               cutoff_ms=cutoff,first_eligible_index=first,
               original=probe(test,policy,budget),
               original_natural=probe(test,policy,budget,True),
               validation=gate(train,policy,VALIDATION,end,expected=rec),
               waves=gate(train,policy,VALIDATION,end,True),
               single=gate(test,policy,[0],test_end),
               four=gate(test,policy,HELD_OUT,test_end),
               four_waves=gate(test,policy,HELD_OUT,test_end,True))
        if len(fresh)==N:
            assert all(milliseconds(x['t'])>cutoff for x in fresh)
            r.update(embargo=probe(fresh,policy,budget),
                     embargo_natural=probe(fresh,policy,budget,True),
                     embargo_single=gate(fresh,policy,[0],reference_clock(fresh)),
                     embargo_four=gate(fresh,policy,HELD_OUT,reference_clock(fresh)),
                     embargo_waves=gate(fresh,policy,HELD_OUT,reference_clock(fresh),True),
                     isolated=starts[i]>prior_end)
            if r['isolated']:
                prior_end=max(map(finish,fresh))
        out.append(r)
    return out


def gate_summary(records,key):
    pairs=[x[key] for x in records if key in x]
    usable=[x for x in pairs if all(x['valid'])]
    def distribution(field,i):
        return {str(k):v for k,v in sorted(Counter(x[field][i] for x in pairs).items())}
    return dict(blocks=len(pairs),all_eligible=len(usable),
        valid_by_policy=[sum(x['valid'][i] for x in pairs) for i in range(3)],
        order_counts=[distribution('orders',i) for i in range(3)],
        rate_counts=[distribution('rates',i) for i in range(3)],
        below_ref=sum(x['below_ref'] for x in usable),
        below_seed=sum(x['below_seed'] for x in usable),
        pass_count=sum(x['passes'] for x in usable))


def outcomes(records,key):
    selected=[r for r in records if key in r]
    pairs=[r[key] for r in selected]
    if not pairs:
        return dict(blocks=0)
    jobs={(r['dataset'],j) for r in selected for j in range(
        r['first_eligible_index'] if key.startswith('embargo') else r['block']*64+32,
        (r['first_eligible_index'] if key.startswith('embargo') else r['block']*64+32)+N)}
    a={k:sum(x[k] for x in pairs) for k in ('twice','half','old','new','lost','saved')}
    assert a['old']+a['lost']==a['new']+a['saved']
    return dict(blocks=len(pairs),jobs=N*len(pairs),unique=len(jobs),
                negative=sum(x['t90']<0 for x in pairs),**a,
                mean_pct={k:round(mean(x[k] for x in pairs),5) for k in ('t90','drain','jct')})


def main():
    files=[HERE.parent/'traces.json',HERE/'decisions.json',HERE/'rolling.json']
    data, decisions, rolling = [json.loads(f.read_text()) for f in files]
    cohorts=sorted(k for k in decisions if k.startswith('FreeInference'))
    rows=[r for k in cohorts for r in evaluate(k,data[k],decisions[k])]
    gates={k:gate_summary(rows,k) for k in ('validation','waves','single','four','four_waves','embargo_single','embargo_four','embargo_waves')}
    gates['isolated_waves']=gate_summary([x for x in rows if x.get('isolated')],'embargo_waves')
    tests={k:outcomes(rows,k) for k in ('original','embargo','original_natural','embargo_natural')}
    tests['isolated']=outcomes([x for x in rows if x.get('isolated')],'embargo')
    same=set()
    for r in rows:
        if r.get('isolated'):
            covered={(r['dataset'],j) for j in range(r['block']*64,r['first_eligible_index']+N)}
            assert not (same & covered)
            same |= covered
    c=rolling['production']['default']
    assert all(tests['original'][k]==c[k] for k in ['negative','twice','half','blocks','jobs'])
    assert all(tests['original'][k]==v for k,v in c['deadlines'][2].items())
    assert all(tests['original_natural'][k]==rolling['production']['natural'][k]
               for k in ['negative','twice','half'])
    a=dict(funnel=dict(complete=sum(len(data[k])//64 for k in cohorts),
                       eligible=sum(len(decisions[k]) for k in cohorts),promoted=len(rows)),
           temporal=dict(overlap_blocks=sum(r['overlap']>0 for r in rows),
                         overlap_jobs=sum(r['overlap'] for r in rows),ties=sum(r['tie'] for r in rows)),
           ranks=dict(Counter(r['rank'] for r in rows)),
           gates=gates,tests=tests,
           sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
    print(json.dumps(a,indent=1))
    (HERE/'audit.json').write_text(json.dumps(dict(**a,records=rows),separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
