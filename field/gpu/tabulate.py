"""Summarize measured changes and separate repeated timing from job counts."""
from pathlib import Path
from statistics import mean
import csv,json
here=Path(__file__).parent
def load(p):return json.loads((here/p).read_text())
all_sizes=load('all_sizes.json');summary=load('summary.json')
csvdata=[];records=[]
for f in sorted(here.glob('raw_*.json')):
 for k,b in load(f)['results'].items():
    s=summary[k]
    gate=s['gate'];p=s['probe']
    kind='rejected diagnostic' if gate=='fifo' else 'external transfer' if gate=='transfer' else 'selected'
    assert p in ('short','long')
    def group(i):
        w=b['eval'][2*i:2*i+2]
        assert len(w)==2 and list(w[0])==list(reversed(list(w[1])))
        return w
    for i,t in enumerate(s['batches']):
        z=group(i)
        for j in range(16):
            h=i*16+j
            a,c=[t[q]['done'][j] for q in ('before','after')]
            ratios=[v[p]['done'][j]/v['fifo']['done'][j] for v in z]
            csvdata.append(dict(dataset=k,status=kind,probe=p,call=h+1,input=s['sizes'][h][0],output=s['sizes'][h][1],
                old_batch=1+t['before']['rank'][j]//4,new_batch=1+t['after']['rank'][j]//4,
                fifo_s=a,probe_s=c,ratio=c/a,run1=ratios[0],run2=ratios[1],
                old_late=int(a>s['misses'][2]['seconds']),new_late=int(c>s['misses'][2]['seconds'])))
    rows=[r for r in csvdata if r['dataset']==k]
    rates=[]
    for rep in (0,1):
        rates.append(100*(sum(max(x['fifo']['done']) for x in b['eval'][rep::2])/sum(max(x[p]['done']) for x in b['eval'][rep::2])-1))
    def padded(q):
        return 4*sum(sum(z[q]['padded']) for z in s['batches'])
    def work(q):
        return 4*sum(sum(o for i,o in z[q]['sizes']) for z in b['eval'][::2])
    largest=max(rows,key=lambda r:r['ratio'])
    assert len(rows)==s['n'] and sum(r['ratio']>2 for r in rows)==s['twice']
    m=s['misses'][2]
    records.append(dict(dataset=k,status=kind,choice=p,n=s['n'],mean_change_pct=100*(s['after']/s['before']-1),
       mean_fifo=s['before'],mean_other=s['after'],throughput_pct=s['full_pct'],rate_rep1_pct=rates[0],rate_rep2_pct=rates[1],
       slow=s['twice'],fast=s['half'],twice_in_both=sum(min(r['run1'],r['run2'])>2 for r in rows),
       threshold_s=m['seconds'],miss_seed=m['before'],miss_probe=m['after'],lost=m['late'],saved=m['rescued'],
       padded_fifo=padded('before'),padded_other=padded('after'),decode_slots_fifo=work('fifo'),decode_slots_other=work(p),
       max_ratio=largest['ratio'],max_call=largest['call']))
def save(name,items):
 with (here/name).open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(items[0]))
    w.writeheader()
    w.writerows(items)
save('calls.csv',csvdata);save('outcomes.csv',records)
for d in records:
 print(d['dataset'],d['status'],d['slow'],d['twice_in_both'],round(d['rate_rep1_pct'],4),round(d['rate_rep2_pct'],4),d['max_call'],round(d['max_ratio'],3))
