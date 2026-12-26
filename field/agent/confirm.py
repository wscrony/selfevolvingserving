"""Fresh arrival schedules for the exploratory tau2_retail cell. See README."""
import csv
import json
from random import Random
from statistics import fmean, median
from time import perf_counter
from run import HERE, PLAS, EIGHT, quantile, replay

def confirm():
    started=perf_counter()
    data=json.loads((HERE.parent/'traces.json').read_text())['tau2_retail']
    jobs=[s['steps'] for s in data[min(30,len(data)//4):]]
    assert len(jobs)==432 and sum(map(len,jobs))==3807
    rows=[]
    sensitivities=[]
    variants={k:[[(a,b,c,int(d*k)) for a,b,c,d in job] for job in jobs] for k in (0,.5,1.)}
    for seed in range(5,105):
        rng=Random(seed)
        times=[0.]
        for _ in jobs[1:]:
            times.append(times[-1]+rng.expovariate(.02))
        for capacity in [32000,128000,512000]:
            pair=[]
            for rule in (PLAS,EIGHT):
                log=[]
                elapsed,diag=replay(jobs,times,rule,capacity=capacity,log=log)
                pair.append((fmean(elapsed),diag,sum(x[3]-x[2] for x in log)/len(jobs)))
            (base,bdiag,bwait),(winner,wdiag,wwait)=pair
            service=(bdiag['reused']-wdiag['reused'])/4000/len(jobs)
            assert abs(winner-base-service-(wwait-bwait))<1.e-7
            rows.append(dict(seed=seed,capacity=capacity,plas_s=round(base,6),
                eq8_s=round(winner,6),delta_pct=round(100*(winner/base-1),6),
                evictions_plas=bdiag['evictions'],evictions_eq8=wdiag['evictions'],
                service_delta_s=round(service,6),wait_delta_s=round(wwait-bwait,6)))
        for fraction,slots,rate in [(0,1,.02),(.5,1,.02),(1.,4,.02),(1.,4,.08)]:
            starts=[t*.02/rate for t in times] if rate!=.02 else times
            series=variants[fraction]
            base,_=replay(series,starts,PLAS,slots=slots)
            eq,_=replay(series,starts,EIGHT,slots=slots)
            sensitivities.append(dict(seed=seed,capacity=128000,
                reuse_fraction=fraction,slots=slots,rate=rate,
                plas_s=round(fmean(base),6),eq8_s=round(fmean(eq),6),
                delta_pct=round(100*(fmean(eq)/fmean(base)-1),6)))
    with (HERE/'sensitivity.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(sensitivities[0]))
        w.writeheader()
        w.writerows(sensitivities)
    with (HERE/'confirmation.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for size in (32000,128000,512000):
        x=[r['delta_pct'] for r in rows if r['capacity']==size]
        print(size,dict(n=len(x),median=median(x),p05=quantile(x,.05),
                        p95=quantile(x,.95),worse_5=sum(v>5 for v in x),
                        worse_10=sum(v>10 for v in x),better_10=sum(v<-10 for v in x),
                        min=min(x),max=max(x)))
    print('elapsed',round(perf_counter()-started,3))

if __name__=='__main__':
    confirm()
