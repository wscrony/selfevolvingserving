"""Identify available public result matrices without printing any task content."""
import json
from urllib.request import urlopen
from urllib.parse import quote

base = "https://huggingface.co/"
repo = "jerryyan/routerbench-trajectories"
sha=json.load(urlopen(base+'api/datasets/'+repo,timeout=20))['sha']
print('SYM_SHA',sha)
files=json.load(urlopen(base+'api/datasets/'+repo+'/tree/'+sha+'/records?recursive=true',timeout=30))
for f in files[:45]:
    print('SYM_RECORD',f['path'],f['size'])
done=0
for f in sorted(files,key=lambda f:f['size']):
    if not f['path'].endswith('.jsonl'): continue
    with urlopen(base+'datasets/'+repo+'/resolve/'+sha+'/'+quote(f['path']),timeout=30) as inp:
        row=json.loads(inp.readline())
    print('SYM_SCHEMA',f['path'],list(row)[:32])
    print('SYM_SAMPLE',{k:v for k,v in row.items() if k in {'cost_usd','benchmark','model','model_id','steps','tokens','wall_time','wall_time_s','resolved','outcome','harness','agent','split'}})
    done+=1
    if done==2: break
