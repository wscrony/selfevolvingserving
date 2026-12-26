"""Recover paired per-job regressions, original release time and block membership."""
from run import *
from collections import Counter
from statistics import median
db=json.loads((BASE.parent/'traces.json').read_text())
records=json.loads((BASE/'decisions.json').read_text())
def decode(x):
    l,o,p,c=x.split('/');return Policy(int(l),o,p,int(c))
pairs=[];skip=[];prof=Profile()
for name,rows in db.items():
 if name not in records:continue
 for n in range(len(rows)//64):
    rec=next((r for r in records[name] if r['block']==n),None)
    if not rec:
        check=choose(rows[n*64:n*64+32],prof)[-1]
        assert check['eligible']==0
        skip.append([name,n,'no valid reference window'])
        continue
    jobs=rows[n*64+32:n*64+64];a,b=map(decode,[rec['seed'],rec['candidate']])
    rc=rec['budget']
    for control,live in [('primary',False),('original_gaps',True)]:
        A,B,C=[run(jobs,range(32),p,prof,realtime=live) for p in [a,b,b._replace(order='fifo')]]
        for j,job in enumerate(jobs):
            t,u=A['j'][j],B['j'][j]
            pairs.append([name,n,control,int(rec['decision']),j,len(job['steps']),job['steps'][0][0],sum(s[1] for s in job['steps']),
                 rc,t,u,A['start'][j],B['start'][j],C['j'][j],int(t<=rc<u),int(u<=rc<t),int(u>2*t),int(t>2*u)])
with (BASE/'tasks.csv').open('w') as f:
 w=csv.writer(f)
 w.writerow('cohort block timing updated job turns initial_prompt output deadline old new old_start new_start fifo newly_late rescued twice half'.split())
 w.writerows(pairs)
with (BASE/'ineligible.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['cohort','block','reason']);w.writerows(skip)
print('ineligible',Counter(x[0] for x in skip))
