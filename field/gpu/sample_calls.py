"""Extract exact call sizes. No strings from the original conversations."""
import json
from pathlib import Path
here=Path(__file__).resolve().parent
traces=json.loads((here.parent/'traces.json').read_text())
out={}
for name,rows in traces.items():
    x=[[r['steps'][-1][0],r['steps'][-1][1]] for r in rows if 8<=r['steps'][-1][1]<=128 and r['steps'][-1][0]<=8192]
    print(name,len(rows),len(x))
    if len(x)>=64:out[name]=x[:96]
(here/'lengths.json').write_text(json.dumps(out))
selected={}
for key,pmax,omax in [('FreeInference',24576,128),('nl2bash',8192,256),('mbpp',8192,512)]:
    x=[[r['steps'][-1][0],r['steps'][-1][1]] for name,rows in traces.items() if name.startswith(key)
       for r in rows if 8<=r['steps'][-1][1]<=omax and r['steps'][-1][0]<=pmax]
    print(key,len(x))
    selected[key]=x[:80 if key=='FreeInference' else 48]
(here/'fresh.json').write_text(json.dumps(selected))
(here/'all_sizes.json').write_text(json.dumps({**out,**selected}))
