"""Secondary sensitivity with the shared agent trajectories. Synthetic launch clocks."""
import csv, json
from pathlib import Path
from statistics import mean
from engine import BLOCK, BASE, Fleet, TRIALS, CONTROLS, summarize
ROOT=Path(__file__).resolve().parent

def requests(sessions,spacing,reuse):
    rows=[]
    nextid=0
    for j,s in enumerate(sessions):
        t=j*spacing
        prev=()
        for idx,(n,out,gap,common) in enumerate(s['steps']):
            hit=min(len(prev),common//BLOCK,n//BLOCK) if reuse else 0
            blocks=n//BLOCK-hit
            current=prev[:hit]+tuple(range(nextid,nextid+blocks))
            nextid+=blocks
            rows.append((t,n,current,1.))
            # Replay the same request stream under every router. Never feed the
            # simulated completion time into another policy's offered load.
            duration=s['observed'][idx]
            t+=duration+gap
            prev=current
    return sorted(rows,key=lambda x:x[0])

def search(cohort,sessions,rho,reuse):
    a,b=max(1,len(sessions)//5), max(2,2*len(sessions)//5)
    fit,valid,test=sessions[:a],sessions[a:b],sessions[b:]
    # Use only the first partition to provision starts. No queue or cache savings in
    # the nominal input demand for spacing. It is held fixed in the no-prefix arm.
    demand=mean(sum(.02+n/4000 for n,_,_,_ in s['steps']) for s in fit)
    spacing=demand/(rho*4)
    def evaluate(part,policies):
        req=requests(part,spacing,reuse)
        return {p:Fleet(4000,4).drive(req,p) for p in dict.fromkeys(policies)}
    def average(rows): return mean(r[1] for r in rows)
    scores={p:average(v) for p,v in evaluate(fit,TRIALS).items()}
    picks=sorted([p for p in TRIALS if p!=BASE],key=scores.get)[:3]
    val=evaluate(valid,[BASE]+picks)
    selected=min(val,key=lambda p:average(val[p]))
    held=evaluate(test,[BASE,selected]+CONTROLS)
    res={p:summarize(v) for p,v in held.items()}
    old,new=res[BASE],res[selected]
    flips=[aft for pre,aft in zip(held[BASE],held[selected]) if pre[1]<=.8+pre[4]/2040<aft[1]]
    return dict(cohort=cohort,nominal_load=rho,cache='adjacent' if reuse else 'none',
        spacing=spacing,sessions=len(sessions),train_sessions=a,val_sessions=b-a,test_sessions=len(test),
        held_requests=len(held[BASE]),top='|'.join(picks),selected=selected,
        val_pct=100*(average(val[selected])/average(val[BASE])-1),
        test_pct=100*(new['mean']/old['mean']-1),fresh=len(flips),
        no_route=sum(r[6]>.8+r[4]/2040+1e-8 for r in flips),
        **{'incumbent_'+k:v for k,v in old.items() if k!='count'},
        **{'candidate_'+k:v for k,v in new.items() if k!='count'},
        **{p:res[p]['mean'] for p in CONTROLS})

def run():
    traces=json.loads((ROOT.parent/'traces.json').read_text())
    results=[search(name,v,rho,reuse) for name,v in sorted(traces.items()) if len(v)>=5 and all('observed' in r for r in v)
             for rho in (.65,1.2) for reuse in (True,False)]
    with (ROOT/'cohorts.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=results[0].keys(),lineterminator='\n')
        writer.writeheader()
        for r in results:
            assert r['fresh']>=r['no_route']
            writer.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in r.items()})
            if r['cache']=='adjacent':
                print(r['cohort'],r['nominal_load'],r['selected'],r['held_requests'],
                  *(round(r[k],3) for k in ('val_pct','test_pct','fresh','no_route')))
if __name__=='__main__':
    run()
