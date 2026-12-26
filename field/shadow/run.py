"""CPU-only replay. No model or production cluster is invoked."""
import csv, hashlib, json
from collections import Counter
from pathlib import Path
from random import Random
from urllib.request import urlopen
from engine import BASE, trial

HERE = Path(__file__).resolve().parent
CACHE = HERE/'.local'
MOON = 'https://raw.githubusercontent.com/kvcache-ai/Mooncake/05c91adc0674d3b622154fc78076257279730dc5/FAST25-release/traces/'
BURST = 'https://raw.githubusercontent.com/HPMLL/BurstGPT/d895a53bb7b8ec137d0d2fe203b335835a78c10a/data/BurstGPT_1.csv'
SHA = {'conversation':'b8cbb061a85206d729d91cdc2981f43c9e0d99209dce588d3af5f7934408b9df',
       'toolagent':'48a2db1a13d3bc05e6330140c64f604ba366df20d3c9e128b5c35a01c1fa5f71',
       'burst':'b154cb07f61532b8da9c16840ffb3edb686f0b305a5f0b882759c4b6f0c4ca54'}

def load(name):
    CACHE.mkdir(exist_ok=True)
    path = CACHE/('burst.csv' if name=='burst' else name+'_trace.jsonl')
    if path.exists():
        raw = path.read_bytes()
    else:
        with urlopen(BURST if name=='burst' else MOON+path.name, timeout=90) as src:
            raw = b'\n'.join(src.readline().rstrip(b'\r\n') for _ in range(50001)) if name=='burst' else src.read()
        if raw.endswith(b'\r\n'):
            raw = raw.replace(b'\r\n',b'\n')
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        raise ValueError('Check source revision and line endings for '+name)
    if not path.exists():
        path.write_bytes(raw)
    return raw.decode().splitlines()

def moon(name, rows, times):
    rng = Random(2612)
    req = [(r['timestamp']/1000,r['input_length'],tuple(r['hash_ids'][:r['input_length']//512]),rng.random()) for r in rows]
    assert all(a[0]<=b[0] for a,b in zip(req,req[1:]))
    for speed in times:
        conditions = [('matched',0,1),('skip5',.05,1),('skip17',.17,1)]
        yield from trial(name,req,(600,1200,2400,3600),speed=speed,conditions=conditions)

        if speed == 16000:
            yield from trial(name,req,(600,1200,2400,3600),speed=speed,incumbent="Dynamo",conditions=conditions)

def burst():
    rows = list(csv.DictReader(load('burst')))
    assert max(float(r['Timestamp']) for r in rows)>=9*86400
    req = sorted([(float(r['Timestamp']),int(r['Request tokens']),(),1.) for r in rows
                  if r['Model']=='ChatGPT' and int(r['Request tokens'])>0 and int(r['Response tokens'])>0
                  and float(r['Timestamp'])<9*86400],key=lambda x:x[0])
    for day in range(9):
        # Original one-second timestamps. No invented cross-session prefix identity.
        dayreq=[(t-86400*day,n,h,u) for t,n,h,u in req if t//86400==day]
        yield from trial('BurstGPT-D'+str(day+1),dayreq,(39600,43200,64800,86400),
            speed=4000,width=2,conditions=[('matched',0,1),('5pct-slower',0,.95),('10pct-slower',0,.90)])

def run():
    data={k:list(map(json.loads,load(k))) for k in ('conversation','toolagent')}
    # Event signatures can coincide by chance. Remove multiset overlap for sensitivity only.
    key = lambda row:(row['timestamp'],row['input_length'],row['output_length'])
    occupied = Counter(map(key,data['conversation']))
    subset = []
    for row in data['toolagent']:
        if occupied[key(row)]:
            occupied[key(row)] -= 1
        else:
            subset.append(row)
    overlap = len(data['toolagent'])-len(subset)
    data['toolagent_only'] = subset
    results=[]
    for name,rows in data.items():
        results.extend(moon(name,rows,[16000,12000,20000]))
        print('complete',name,len(rows),flush=True)
    results.extend(burst())
    fields = list(dict.fromkeys(k for row in results for k in row))
    with open(HERE/'routing.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        w.writeheader()
        for r in results:
            w.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in r.items()})
    concise = ['trace','speed','incumbent','condition','validation','test','candidate','mape','check',
               'predicted_change','paired_change','held_change','held_p99_change',
               'baseline_mean','candidate_mean','baseline_missed','candidate_missed','new_misses','new_no_route','candidate_all_routes_late','rescued','still_late','cleared_without_wait']
    brief = [{k:round(r[k],5) if type(r[k])==float else r[k] for k in concise}
             for r in results if r['speed']==16000 or (r['condition']=='matched' and r['full_duration'])]
    stats=dict(status='Independent CPU reconstruction. All TTFTs modeled. No production deployment.',
               default_incumbent=BASE,hashes=SHA,moon_counts={k:len(v) for k,v in data.items()},
               moon_overlap=overlap,burst_rows_scanned=50000,
               complete_six_hour_days=sum(r['full_duration'] and r['condition']=='matched' for r in results),
               percent='positive means worse. Held refers to unguarded candidate. See check.',
               key_trials=brief)
    (HERE/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print('ShadowSched',len(results),'conditions, matched Mooncake event signatures',overlap)
    for r in brief:
        print('SS',*[r[k] for k in concise[:12]])

if __name__ == '__main__':
    run()
