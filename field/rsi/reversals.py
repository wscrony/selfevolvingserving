"""Diagnose transfer on the five eligible failures without changing policy selection."""
from audit import HERE, N, PROFILE, HELD_OUT, reference_clock, decode, ref, order, run, fitness
from itertools import product
import json
data=json.loads((HERE.parent/'traces.json').read_text())
gates=json.loads((HERE/'audit.json').read_text())
picks=json.loads((HERE/'decisions.json').read_text())
diagnostics=[]
for record in gates['records']:
 g=record['embargo_waves']
 if g.get('passes') is not False: continue
 name,block=record['dataset'],record['block']
 decision=next(x for x in picks[name] if x['block']==block)
 seed,chosen=map(decode,(decision['seed'],decision['candidate']))
 ix=record['first_eligible_index']
 test=data[name][ix:ix+N]
 end=reference_clock(test)
 def rates(policy):
  times=[];good=True;composition=[]
  for num in HELD_OUT:
   rows=[dict(test[j],t=rank//8*.01*end) for rank,j in enumerate(order(test,num))]
   events=[]
   v=run(rows,order(rows,0),policy,PROFILE,(.05*end,.50*end),True,trace=events)
   def share(a,b):
    return max(0., min(b,.5*end)-max(a,.05*end))/(.45*end*PROFILE.replicas)
   pre=sum(share(t,m) for j,b,t,m,f,o in events)
   dec=sum(share(m,f) for j,b,t,m,f,o in events)
   assert abs(dec*PROFILE.replicas*PROFILE.dec-v['rate'])<1e-6
   composition.append(dict(input=pre,decode=dec,idle=1.-pre-dec))
   good &= v['sustained'] and v['rate']>0
   times.append(v['rate'])
  return times,good,composition
 R,ok,baseline=rates(ref)
 assert ok and min(R)>0
 def score(policy):
  values,available,comp=rates(policy)
  ratios=[a/b for a,b in zip(values,R)]
  return dict(name=policy.tag(),shares=comp,valid=available,ratios=ratios if available else None,
              score=fitness(ratios) if available else None)
 A=score(seed);B=score(chosen)
 assert abs(min(B['ratios'])-g['min_ref_ratio'])<1e-6 and abs((B['score']/A['score']-1)*100-g['score_delta_pct'])<1e-5
 cases={}
 for limit,rank,route in product([seed,chosen],repeat=3):
  p=chosen._replace(limit=limit.limit,order=rank.order,placement=route.placement,cap=route.cap)
  x=score(p)
  if x['valid']:
   x['vs_seed']=100*(x['score']/A['score']-1)
   x['pass']=min(x['ratios'])>=1 and x['score']>A['score']
  cases[p.tag()]=x
 diagnostics.append(dict(source=name,block=block,seed=seed.tag(),candidate=chosen.tag(),
  validation_vs_seed=decision['valid_pct'],reference_tok_s=R,reference_shares=baseline,controls=cases))
assert len(diagnostics)==5
(HERE/'reversals.json').write_text(json.dumps(diagnostics,indent=1))
for case in diagnostics:
 print(case['source'],case['block'],case['seed'],case['candidate'])
 for k,v in case['controls'].items():
    print(k, round(v['vs_seed'],2) if v['valid'] else 'unscored', [round(x,3) for x in (v['ratios'] or [])],v.get('pass'))
