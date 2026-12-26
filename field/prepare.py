"""Materialize a text-free projection of three downloadable public trace corpora."""
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
import io,json,urllib.request as req,sys,tempfile,time,shutil
import orjson
import pyarrow.parquet as pq,zstandard as zstd
from concurrent.futures import ThreadPoolExecutor
base=Path(__file__).parent
FI='harvardMadsys/freeinference_agentic_trace'
EX='Exgentic/agent-llm-traces'
PG='pagarsky/agent-trace'
revs={PG:'4b05b2f00eea267a5bb4d841c228059d1bf9ac0c',FI:'f65ece8f88f53e3d4e86766b565b8bc3f79344b1',EX:'70036b93a04e61b0ea2706a68b962f4f26774587'}
folder=Path(tempfile.mkdtemp())
def get(pair):
 repo,p=pair
 path=folder/p.replace('/','_')
 for retry in range(5):
    try:
        with req.urlopen('https://huggingface.co/datasets/'+repo+'/resolve/'+revs[repo]+'/'+p,timeout=90) as f, path.open('wb') as dst:
            shutil.copyfileobj(f,dst)
        return path
    except Exception:
        if retry==4:raise
        time.sleep(3+retry)
def ts(s):
 return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def batch(group,seq):
 if not seq or any(p<=0 or o<=0 or b<=a for a,b,p,o,h in seq):drops[group,'invalid']+=1;return
 if any(y[0]<x[1] for x,y in zip(seq,seq[1:])):drops[group,'overlap']+=1;return
 if len(seq)<2:drops[group,'single']+=1;return
 steps=[];obs=[]
 for i,(a,b,p,o,h) in enumerate(seq):
    steps.append([p,o,round(seq[i+1][0]-b,3) if i<len(seq)-1 else 0,min(p,h)])
    obs.append(round(b-a,3))
 items[group].append({'t':round(seq[0][0],3),'steps':steps,'observed':obs})
items=defaultdict(list);drops=Counter()
def ex(path):
 table=pq.ParquetFile(path)
 for r in table.iter_batches(batch_size=4,columns=['benchmark','spans']):
  for x in r.to_pylist():
   group=x['benchmark']
   if group not in ['tau2_airline','tau2_retail','tau2_telecom','appworld']:continue
   seq=[];prior=0;model=None
   for s in sorted(x['spans'],key=lambda s:s['start_time']):
    d=s['attributes']
    if isinstance(d,str):d=json.loads(d)
    if not d:continue
    p=int(d.get('gen_ai.usage.input_tokens') or 0)
    o=int(d.get('gen_ai.usage.output_tokens') or 0)
    m=d.get('gen_ai.request.model')
    if p<=0 or o<=0:
        drops[group,'no_usage_call']+=1
        continue
    h=prior if m==model and p>=prior else 0
    seq.append((ts(s['start_time']),ts(s['end_time']),p,o,h))
    prior=p+o;model=m
   batch(group,seq)
def fi(path,group):
 with io.BufferedReader(zstd.open(path,'rb')) as f:
  for line in f:
   r=orjson.loads(line)
   turns=defaultdict(list)
   for s in r['requests']:turns[s['turn_index']].append(s)
   for calls in turns.values():
    seq=[];prev=[];model=None
    for s in sorted(calls,key=lambda s:s['start_ms']):
     d=s.get('provider_tokens') or {};p=int(d.get('prompt') or 0);o=int(d.get('completion') or 0)
     cur=s.get('block_ids') or [];h=0
     if model==s['model']:
        for a,b in zip(cur,prev):
            if a!=b:break
            h+=16
     seq.append((s['start_ms']/1000,s['end_ms']/1000,p,o,min(h,seq[-1][2] if seq else 0)))
     prev=cur;model=s['model']
    batch(group,seq)
def pg(path):
 for b in pq.ParquetFile(path).iter_batches(batch_size=24):
  for r in b.to_pylist():
   r['llm_steps']=json.loads(r['llm_steps_json']);r['spans']=json.loads(r['spans_json'])
   key=r['dataset_name']+'-'+r['model'].split('-')[-1]
   steps=[];prior=0
   spans=r['spans'];idx=0
   for step in r['llm_steps']:
    p=int(step.get('input_tokens') or 0);o=int(step.get('output_tokens') or 0)
    if not p or not o:steps=[];break
    n=len(step.get('tool_calls') or [])
    gap=sum((z.get('duration_ms') or 0) for z in spans[idx:idx+n])/1000
    idx+=n
    steps.append([p,o,round(gap,4),prior if p>=prior else 0])
    prior=p+o
   if not steps:drops[key,'no_tokens']+=1;continue
   steps[-1][2]=0
   items[key].append({'t':ts(r['timestamp_utc']),'steps':steps,'wall':round(r['total_duration_ms']/1000,4)})
def export():
 for k,v in sorted(items.items()):
    v.sort(key=lambda x:x['t'])
    start=v[0]['t']
    for a in v:a['t']=round(a['t']-start,3)
    print('COUNT',k,len(v),sum(len(x['steps']) for x in v),sum(s[1] for x in v for s in x['steps']),flush=True)
 print('FILTER',drops)
 (base/'traces.json').write_text(json.dumps(items,separators=(',',':'),sort_keys=True))
 (base/'cohorts.json').write_text(json.dumps({'pinned':revs,'files':paths,'filters':{str(k):v for k,v in drops.items()}},indent=2))
if __name__=='__main__':
 paths=[]
 fs=json.load(req.urlopen('https://huggingface.co/api/datasets/'+FI+'/revision/'+revs[FI]+'?blobs=true'))['siblings']
 for month in ['2026-07','2026-08']:
    group=sorted((a['rfilename'] for a in fs if a['rfilename'].endswith('.jsonl.zst') and '/traces/'+month in a['rfilename']), key=lambda p:-next(a['size'] for a in fs if a['rfilename']==p))
    assert group
    paths.extend((FI,p) for p in group[:3])
 paths.append((PG,'data/agenttrace.parquet'))
 paths.extend((EX,'data/train-%05d-of-00039.parquet'%i) for i in range(39))
 print('SOURCE',paths[:3],flush=True)
 with ThreadPoolExecutor(4) as tp:
  for i,path in enumerate(tp.map(get,paths)):
   if paths[i][0]==FI:fi(path,'FreeInference-'+paths[i][1].split('/')[-1][5:7])
   elif paths[i][0]==PG:pg(path)
   else:ex(path)
   path.unlink()
   if i<9 or i%6==0:print('READ',i,{k:len(v) for k,v in items.items()},flush=True)
 export()
