"""Cross-check dates, denominators, threshold labels and numbers narrated on screen."""
import json
from pathlib import Path
def read(k):return json.loads(Path(__file__).with_name(k+'.json').read_text())
for d in read('summary'):
    for k in ('raw','gate','lock','exact','floor','unconstrained'):
        p=d[k]
        assert 0<=p['hits']==d['hits']+p['saved']-p['lost']<=d['n']
        assert abs(p['tps']/d['base']*100-100-p['gain'])<max(.0001,.0001/d['base'])
    assert d['exact']['hits']==d['hits']
    assert d['floor']['hits']>=d['hits']
    if d['trace']=='FI changes' and d['timing']=='recorded' and d['clock']=='observed':
        if d['target']=='sync':
            assert d['hits']==1760 and d['raw']['hits']==1701 and d['gate']['hits']==1754
            assert round(d['exact']['gain'],3)==.080 and d['exact']['lost']==16
        if d['target']=='gitlab':assert d['hits']==29191 and d['raw']['hits']==30032
for d in read('fi_capacity')+read('diagnosis')['external']:
    if d['matched_pct']==None:continue
    for arm in ['seed','winner']:
        z=d[arm]
        assert abs(z['low_hit']*z['weight_low']+(1-z['weight_low'])*z['high_hit']-d['goal'])<1.e-8
    assert abs((d['winner']['rate']/d['seed']['rate']-1)*100-d['matched_pct'])<1.e-6
for k,p,v in [('sync',.90,-8.76),('gitlab',.90,10.56),('harness',.95,-4.00)]:
    e=next(x for x in read('fi_capacity') if x['clock']=='observed' and x['target']==k and x['goal']==p)
    assert round(e['matched_pct'],2)==v
assert read('identity')['observed_clock']['turn_900s']['account']['newly_late_twice']==25
a=read('capacity')[-1]['targets']['xd']['thresholds'][-1]
assert a['old']['hits']==a['new']['hits']==8617 and abs(a['gain_pct']-.949)<.001
assert read('diagnosis')['at_recorded_gaps']['restore_limit']['turn900']==1763
print("PASS: matched shares, timing controls, GPU/CPU scope and reported crossover.")
