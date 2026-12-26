"""Exact acceptance ranges for the first observed pair, without storing task-level grades."""
import json
from math import comb
from pathlib import Path
from fractions import Fraction

ROOT=Path(__file__).resolve().parent


def accept(n,lost,gained,k):
    # Choose k tasks among n without replacement. A pass allows floor(k/20) lost solves.
    ties=n-lost-gained
    total=passed=0
    for i in range(min(lost,k)+1):
        for j in range(min(gained,k-i)+1):
            weight=comb(lost,i)*comb(gained,j)*comb(ties,k-i-j)
            total+=weight
            if 20*(i-j)<=k:
                passed+=weight
    assert total==comb(n,k)
    return Fraction(passed,total)


def bound(r):
    a,b=r['dev']
    n=r['n']+20
    nr,na=a+r['test'][0],b+r['test'][1]
    assert nr-na==a-b+r['lost']-r['gained']
    rates={}
    for k in [20,40,60]:
        if k>=n:
            continue
        # Shared dev solves are unknown from the released aggregate, so cover every
        # feasible integer overlap. Evaluation gains and losses are fully known.
        feasible=[accept(n,r['lost']+a-shared,r['gained']+b-shared,k)
                  for shared in range(max(0,a+b-20),min(a,b)+1)]
        rates[str(k)]=[round(float(x)*100,5) for x in [min(feasible),max(feasible)]]
    return dict(n=n,solved=[nr,na],gap_pp=round(100*(na-nr)/n,5),pass_pct_bounds=rates)


if __name__=='__main__':
    raw=json.loads((ROOT/'summary.json').read_text())['results']
    results={name:bound(r['idle']['first']) for name,r in raw.items()
             if '>' not in name and r['idle']['first']['moved']}
    (ROOT/'gate_bound.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
    print(results)
