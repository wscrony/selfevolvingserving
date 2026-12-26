"""Paired GPU service-budget audit. Run with python3 field/slo/gpu_slo.py.

Reads existing raw observations. No network, GPU, policy tuning or test-set
selection. The interactive screen is necessary, not sufficient. See gpu_slo.md.
"""
from pathlib import Path
from statistics import mean
from math import isclose
import csv
import json

HERE = Path(__file__).resolve().parent
GPU = HERE.parent / 'gpu'
Q1 = 'Q1_final_only'
Q2 = 'Q2_600s'
Q3 = 'Q3_1800s'
GENERATE = 'GitLab_generation_lt30s'
TARGET = 'GitLab_completion_lt2.5s'
TOLERATE = 'GitLab_completion_lt10s'
RULES = (GENERATE, TARGET, TOLERATE, Q1, Q2, Q3)
MODELS = ('fifo','candidate')


def due(position):
    return 6 + (position-1)*.05


def recover(logs, lengths):
    """Bound compliance with every token deadline using only observed positions.

    Each synchronous step emits all still-needed tokens in the batch. A
    member's end time is thus an observed position on the same trajectory.
    The mean of two monotone trajectories is also monotone.
    """
    order = logs[0]['order']
    assert all(v['order']==order for v in logs) and sorted(order)==list(range(16))
    times = [mean(v['done'][j] for v in logs) for j in range(16)]
    # T90 in the source logs is a rate based on a synchronized step. With
    # fixed lengths and order, the first step reaching 90% is identifiable.
    mark = .9*sum(lengths)
    mark_time = mean(mark/v['t90'] for v in logs)
    count = 0
    out = {}
    for batch in range(4):
        members = order[4*batch:4*(batch+1)]
        seen = {lengths[j]:times[j] for j in members}
        for pos in range(1,1+max(seen)):
            emitted = sum(lengths[j]>=pos for j in members)
            if count < mark <= count+emitted:
                if pos in seen:
                    assert isclose(mark_time,seen[pos])
                else:
                    seen[pos] = mark_time
            count += emitted
        points = sorted(seen.items())
        start = 0 if not batch else mean(row['batch'][batch-1] for row in logs)
        assert all(seen[lengths[j]]==times[j] for j in members)
        assert start < points[0][1] and all(u[1]<v[1] for u,v in zip(points,points[1:]))
        assert points[-1][1] == mean(row['batch'][batch] for row in logs)
        # An observed violation is certain. An entire segment is safe if even
        # its last timestamp meets the first, strictest deadline in the segment.
        for j in members:
            prior = 0
            lower = upper = True
            for pos,t in points:
                if pos > lengths[j]:
                    break
                lower &= t <= due(prior+1)
                upper &= t <= due(pos)
                prior = pos
            assert prior==lengths[j]
            end = times[j]
            out[j] = {'finish_s':end,'batch':batch+1,'ttft_lo_s':start,
                      'ttft_hi_s':points[0][1], 'all_tokens_lo':int(lower),
                      'all_tokens_hi':int(upper), Q1:int(end<=due(lengths[j])),
                      GENERATE:int(end<30), TARGET:int(end<2.5),
                      TOLERATE:int(end<10), Q2:int(end<=600), Q3:int(end<=1800)}
            assert out[j][TARGET] <= out[j][TOLERATE] <= out[j][GENERATE]
            assert lower <= upper <= out[j][Q1]
    assert count==sum(lengths)
    return [out[j] for j in range(16)]


def stats(rows,blocks):
    totals = {arm:sum(b[arm] for b in blocks) for arm in MODELS}
    tokens = sum(r['output'] for r in rows)
    values = {'n':len(rows),'tokens':tokens,'blocks':len(blocks)}
    for arm in MODELS:
        values[arm+'_seconds'] = totals[arm]
        values[arm+'_tps'] = tokens/totals[arm]
        values[arm+'_all_tokens_bounds'] = [sum(r[arm][k] for r in rows)
            for k in ['all_tokens_lo','all_tokens_hi']]
    values['gain_pct'] = 100*(totals['fifo']/totals['candidate']-1)
    values['scores'] = {}
    for rule in RULES:
        a,b = [[r[arm][rule] for r in rows] for arm in MODELS]
        lost = sum(x>y for x,y in zip(a,b))
        rescued = sum(x<y for x,y in zip(a,b))
        assert sum(a)-lost+rescued == sum(b)
        state = 'equal' if sum(a)==sum(b) else 'higher' if sum(b)>sum(a) else 'lower'
        values['scores'][rule] = {'fifo_met':sum(a),'candidate_met':sum(b),
           'newly_late':lost,'rescued':rescued,'attainment':state,
           'equal_gain_pct':values['gain_pct'] if state=='equal' else None,
           'no_worse_gain_pct':values['gain_pct'] if state!='lower' else None}
    return values


def evaluate(name, archive, sizes):
    chosen = archive['choice']
    probe = archive['probe']
    status = {'transfer':'external transfer','fifo':'rejected diagnostic'}.get(chosen,'selected')
    assert chosen in (probe,'transfer','fifo')
    metadata = {'dataset':name, 'status':status,'probe':probe}
    tests = archive['eval']
    assert len(tests)%2==0 and len(tests)>=4
    info = {}
    labels = ('paired_mean','first','second')
    call_rows = []
    for label in labels:
        rows,blocks = [],[]
        for offset in range(0,len(tests),2):
            pair = tests[offset:offset+2]
            assert list(pair[0]) == list(reversed(list(pair[1])))
            use = pair if label=='paired_mean' else [pair[int(label=='second')]]
            local = offset//2
            inputs = sizes[16*(1+local):16*(2+local)]
            assert len(inputs)==16 and all(y>0 for x,y in inputs)
            lengths = [y for x,y in inputs]
            block = {}
            current = [{**metadata,'observation':label,'block':1+local,'call':1+16*local+j,
                        'input':x,'output':y,'final_budget_s':due(y)}
                       for j,(x,y) in enumerate(inputs)]
            for arm,policy in zip(MODELS,('fifo',probe)):
                logs = [r[policy] for r in use]
                assert all(isclose(v['full']*max(v['done']),sum(lengths)) for v in logs)
                trajectory = recover(logs,lengths)
                block[arm] = max(t['finish_s'] for t in trajectory)
                assert isclose(block[arm],mean(max(v['done']) for v in logs))
                for row,clock in zip(current,trajectory):
                    row[arm]=clock
            rows.extend(current)
            blocks.append(block)
        call_rows.extend(rows)
        info[label] = stats(rows,blocks)
        if label=='paired_mean':
            # Descriptive deletion sensitivity. Blocks, not calls, are the units.
            deletions = []
            for i in range(len(blocks)):
                keep = [r for r in rows if r['block']!=i+1]
                subset = blocks[:i]+blocks[i+1:]
                sample = stats(keep,subset)
                q = sample['scores'][Q1]
                production = sample['scores'][GENERATE]
                deletions.append({'generation_delta_count':production['candidate_met']-production['fifo_met'],
                    'omitted_block':i+1, 'gain_pct':sample['gain_pct'],
                    'q1_final_delta_count':q['candidate_met']-q['fifo_met']})
            info['omit_one_block']=deletions
    return {**metadata,**info}, call_rows


def save_csv(name, rows):
    with (HERE/name).open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    sizes = json.loads((GPU/'all_sizes.json').read_text())
    cohorts = []
    calls = []
    for source in ('raw_chunk.json','raw_overlap.json','raw_transfer.json'):
        raw = json.loads((GPU/source).read_text())
        assert raw['commit']=='c1899de289a04d12100db370d81485cdf75e47ca'
        for name,archive in raw['results'].items():
            result,observations = evaluate(name,archive,sizes[name])
            cohorts.append(result)
            for r in observations:
                row = {k:v for k,v in r.items() if k not in MODELS}
                for arm in MODELS:
                    row.update({arm+'_'+k:v for k,v in r[arm].items()})
                calls.append(row)
    assert len(cohorts)==5 and {r['dataset'] for r in cohorts}==set(sizes)
    assert len(calls)==3*256
    comparison=[]
    for entry in cohorts:
        for label in ('paired_mean','first','second'):
            s = entry[label]
            for key,c in s['scores'].items():
                r = {k:entry[k] for k in ('dataset','status','probe')}
                r.update(observation=label,target=key)
                r.update({k:v for k,v in s.items() if k!='scores' and not isinstance(v,list)})
                r.update(c)
                for arm in MODELS:
                    low,high = s[arm+'_all_tokens_bounds']
                    r[arm+'_all_tokens_lower'] = low
                    r[arm+'_all_tokens_upper'] = high
                    assert 0<=low<=high<=s['scores'][Q1][arm+'_met']<=s['n']
                comparison.append(r)
        s = entry['paired_mean']
        print(entry['dataset'],entry['status'],s['n'],
              round(s['gain_pct'],3),s['scores'][GENERATE]['fifo_met'],s['scores'][GENERATE]['candidate_met'],
              s['fifo_all_tokens_bounds'],s['candidate_all_tokens_bounds'])
    (HERE/'gpu_slo.json').write_text(json.dumps(cohorts,indent=2)+'\n')
    save_csv('gpu_slo.csv',comparison)
    save_csv('gpu_calls.csv',calls)


if __name__=='__main__':
    main()
