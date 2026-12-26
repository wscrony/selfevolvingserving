"""Small exhaustive checks. Run after identity.py, with no account data required."""
from itertools import combinations, product
from statistics import mean
from identity import HERE, read, expected, counts, measured
from identity_stress import passes


def exhaustive():
    rows=[dict(block=b,quartile=q,account=a,before=bool(e),after=bool(p)) for b,q,a,e,p in
          [(0,0,1,1,0),(0,0,2,1,1),(0,0,1,1,0),(0,1,2,1,0),(0,1,3,1,1),
           (0,1,1,0,0),(1,0,3,1,1),(1,0,2,1,0),(1,1,2,1,0),(1,1,1,1,1)]]
    assert counts(rows,'account')['newly_late_twice']==2
    assert counts(rows,'account')['multi_window']==1
    for within in (False,True):
        cells={}
        for i,r in enumerate(rows):
            if r['before']:
                cells.setdefault((r['block'],r['quartile'] if within else 0),[]).append(i)
        choices=[list(combinations(cell,sum(not rows[i]['after'] for i in cell))) for cell in cells.values()]
        pairs=[]
        for allocation in product(*choices):
            losses=[i for selection in allocation for i in selection]
            pairs.append(sum(rows[i]['account']==rows[j]['account'] for i,j in combinations(losses,2)))
        assert round(mean(pairs),3)==expected(rows,'account',within)
    assert passes(1999,2034,2)
    assert not passes(1999,2034,2,1)
    assert not passes(1999,2035,2)
    assert not passes(2000,2010,2)
    sample=dict(account=0,session=1,ttft=[1999,2000,None,30,40,100,0,1999],
                observed=[2.034,2.01,.02,.02,.04,.1,.02,2.035],stream=[1,1,1,1,0,1,1,1],
                steps=[[30,o,0,0] for o in [2,2,3,4,3,1,2,2]])
    c=measured([sample])['calls']['all']
    assert (c['n'],c['streamed'],c['valid'],c['eligible'],c['joint'])==(8,7,5,4,2)


def check():
    d=read(HERE/'identity.json')
    for src,n,ncalls in [('source_all',8559,139780),('source_matched',2069,33895)]:
        row=d[src]
        assert row['turns']==n
        calls=row['calls']
        assert calls['all']['n']==ncalls
        assert calls['first']['n']==n
        for stat,value in calls['all'].items():
            assert value==sum(calls[k][stat] for k in ['first','later'])
            assert value==sum(calls[f'q{i}'][stat] for i in range(1,5))
        for c in calls.values():
            assert c['joint']<=min(c['ttft_lt_2s'],c['tpot_le_35ms'])<=c['eligible']<=c['valid']<=c['streamed']<=c['n']
    to_check=list(d['tests'].values())+list(d['observed_clock'].values())
    if (HERE/'identity_stress.json').is_file():
        extra=read(HERE/'identity_stress.json')
        for k in ['first','later','all']:
            assert extra[k]['met_gateway']==d['source_matched']['calls'][k]['joint']
            assert extra[k]['n']==d['source_matched']['calls'][k]['eligible']
            assert extra[k]['n']>=extra[k+'_64k']['n']
            to_check.extend([extra[k],extra[k+'_64k']])
    for s in to_check:
        assert s['met_before']-s['lost']+s['rescued']==s['met_after']
        assert s['late_both']+s['rescued']+s['met_before']==s['n']
        for k in ['lost','rescued','met_before','met_after','n']:
            assert sum(r[k] for r in s['by_length'])==s[k]
        for unit in ('account','session'):
            row=s[unit]
            assert row['multi_window']<=row['newly_late_twice']<=row['eligible_twice']<=row['eligible']<=row['total']
            assert row['events_in_repeated']==s['lost']-row['newly_late']+row['newly_late_twice']


if __name__=='__main__':
    exhaustive()
    check()
    print('Passed joint-threshold boundaries, exposure controls and aggregate checks.')
