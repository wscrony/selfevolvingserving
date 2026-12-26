"""Test a decision component of SymbioSys on paired, third-party, graded agent runs."""
import ast
from collections import Counter, defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
from statistics import mean
import tempfile
import time
from types import SimpleNamespace
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
DATA = "af0a1c050e4af7341f2d7b99efe8515a4ca81df5"
BASE = f"https://huggingface.co/datasets/jerryyan/routerbench-trajectories/resolve/{DATA}/records/"
SRC = "ac52af0dbf529a183fc4e09f297d0951a7cb6b5a"
RAW = f"https://raw.githubusercontent.com/Yufan-Du/SymbioSys-LLM-Serving/{SRC}/symbiosys/"
HASH = {
    "stage2/stage2_common.py": "28cc95170614a10ffea932d626290a277f7567898da12885a628e72d10e54a2a",
    "online/model_choice.py": "ffadefb62d409dff672aa7e61987fe62eb827b0dc616292f1270ec01cdea2939",
    "online/compose.py": "d25a943233e62475238852d616b731a28436e85653facccc33caf0681eba93d4"
}
N = 500
SEED = 20261014


def fetch(url):
    for attempt in range(4):
        try:
            with urlopen(url, timeout=40) as f:
                return f.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def source(name, funcs, env, attrs=()):
    """Only load listed definitions from audited, byte-pinned author source."""
    src = fetch(RAW+name)
    if hashlib.sha256(src).hexdigest() != HASH[name]:
        raise ValueError(f"Source hash mismatch {name} {hashlib.sha256(src).hexdigest()}")
    parsed = ast.parse(src)
    parsed.body = [x for x in parsed.body if
                   (isinstance(x, ast.FunctionDef) and x.name in funcs)
                   or (isinstance(x, ast.Assign) and isinstance(x.targets[0],ast.Name)
                       and x.targets[0].id in attrs)]
    exec(compile(parsed, name, 'exec'), env)
    return env


def guards():
    # Use the binary scoring branch. No BigCodeBench tasks enter the measurement.
    q = source("stage2/stage2_common.py", ["quality_ok"], {},
               ["BENCHES","BINARY","TOL_ITEMS"])["quality_ok"]
    chooser = source("online/model_choice.py", ["base_class","base_latency","price","choose_step"],
                     {}, ["BAND_RANK","DEFAULTS","PREFILL_TOK_S"])
    table = [{"bench":"agent","step":str(i),"tier":"M","idle_ab":f"{i:+d}/20","L_heavy":""}
             for i in range(-20,21)]
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"table.json"
        f.write_text(json.dumps({"rows":table}))
        env = {"os":SimpleNamespace(environ={"SYMBIOSYS_S2_CAPABILITY":str(f)}, path=os.path),
               "S2DIR":tmp,"S3":SimpleNamespace(base_class=chooser["base_class"]),
               "CLASSMAP":{"mid":"M"},"POOL2CLASS":{"M":"mid"},"_CAP":None,
               "re":re,"json":json,"TRAJ_S2":{}}
        capable = source("online/compose.py", ["capable"], env)["capable"]
        cap = {i:capable("agent",str(i),"M") for i in range(-20,21)}
    for i in range(21):
        for j in range(21):
            assert q({"pass":i},{"pass":j},"bcb")[0] == (cap[i-j]=="ok") == (i>=j-1)
    return q, chooser['choose_step'], cap


def select(dev, test, method, k=20, pressure=1, strict=False):
    """Only dev grades/times are read before commitment. Test is an opaque list of rows."""
    quality_ok, choose, caps = method
    models = sorted(dev[0])
    g = {m:sum(t[m][0] for t in dev) for m in models}
    secs = {m:sum(t[m][1] for t in dev)/k for m in models}
    # Highest-quality observed training arm. Break ties in favor of less cost.
    a = min(models, key=lambda m:(-g[m],sum(t[m][2] for t in dev),m))
    # Rank candidate workflows by mean completion time and apply author quality constraint.
    def admit(m):
        if strict:
            return g[m]>=g[a]
        if k==20:
            return quality_ok({"pass":g[m]},{"pass":g[a]},"bcb")[0]
        return 20*(g[a]-g[m]) <= k
    b = min((m for m in models if m!=a and admit(m)),key=lambda m:(secs[m],m),default=a)
    if b != a:
        # Decision adapter: one unit = the full recorded workflow. Its base service time
        # is the dev mean wall time, not GPU time. No intra-workflow rerouting.
        capable = caps[g[b]-g[a]] if k==20 else "ok"
        ann = dict(template_class="large",movable=True,capable={"mid":capable},
                   tokens={role:{"in":0,"out":1} for role in ["mid","large"]})
        refs = {"L":{"s_per_tok":secs[a]}, "M":{"s_per_tok":secs[b]}}
        d = choose(ann,refs,{"large":"L","mid":"M"},{"slowdown":{"L":pressure}}, {}, False)
        if not d['moved']:
            b = a
    # Evaluation starts here. The same independent task IDs for both arms.
    aa = sum(t[a][0] for t in test)
    bb = sum(t[b][0] for t in test)
    cost = lambda m: round(sum(t[m][2] for t in test),5)
    wall = lambda m: round(sum(t[m][1] for t in test)/len(test),3)
    return dict(a=a,b=b,dev=[g[a],g[b]],test=[aa,bb],n=len(test),moved=a!=b,
                breach=20*(aa-bb)>len(test),lost=sum(t[a][0]>t[b][0] for t in test),
                gained=sum(t[a][0]<t[b][0] for t in test),
                wall=[wall(a),wall(b)],usd=[cost(a),cost(b)])


def sweep(train, future, method, k=20, pressure=1, strict=False):
    rows = []
    for seed in range(SEED, SEED+N):
        sample = list(train)
        random.Random(seed).shuffle(sample)
        rows.append(select(sample[:k],sample[k:] if future is None else future,method,k,pressure,strict))
    moves = [v for v in rows if v['moved']]
    bad = [v for v in moves if v['breach']]
    out = dict(splits=N,moves=len(moves),violations=len(bad),quality_losses=sum(v['test'][0]>v['test'][1] for v in moves),
               quality_wins=sum(v['test'][0]<v['test'][1] for v in moves),
               slower=sum(v['wall'][0]<v['wall'][1] for v in moves))
    if moves:
        out.update(mean_loss_pp=round(mean(100*(v["test"][0]-v["test"][1])/v["n"] for v in moves),3),
                   mean_wall_s=[round(mean(v["wall"][i] for v in moves),2) for i in [0,1]],
                   mean_usd=[round(mean(v["usd"][i]/v["n"] for v in moves),4) for i in [0,1]])
    if pressure==1 and not strict and k==20:
        out['first']=rows[0]
        out['first_breach']=next((dict(seed=SEED+i,**v) for i,v in enumerate(rows) if v['breach']),None)
    return out


def cohort(data, other=None):
    # Select common support by task/model availability, without consulting grades.
    seen = defaultdict(set)
    for task, ti in data.items():
        for m in ti:
            seen[m].add(task)
    seen2 = defaultdict(set)
    if other is not None:
        for task, ti in other.items():
            for m in ti:
                seen2[m].add(task)
    models = sorted(seen, key=lambda m:(-len(seen[m]),m))
    common, common2 = set(data), set(other or {})
    use = []
    for m in models:
        if len(common & seen[m])<max(35,math.ceil(.75*len(data))): continue
        if other is not None and len(common2 & seen2[m])<max(15,math.ceil(.75*len(other))): continue
        common &= seen[m]
        common2 &= seen2[m]
        use.append(m)
    return use, sorted(common), sorted(common2)


def main():
    method = guards()
    db = defaultdict(lambda:defaultdict(dict))
    files = {}
    for name in ["swebench-verified","swebench-multilingual","tblite","tau2"]:
        buf=fetch(BASE+name+".jsonl")
        stats=Counter()
        for line in buf.splitlines():
            if not line.strip(): continue
            r=json.loads(line)
            key=str(r["benchmark"])
            if name.startswith("swebench") and "claude_code" in (r.get("traj_path") or ""):
                stats["other_harness"]+=1
                continue
            if r.get("error"):
                stats["infra_error"]+=1
                continue
            if (r.get("resolved") not in (0,1) or not (r.get("wall_s") or 0)>0
                or r.get("cost_usd") is None or not r.get("usage_known",True)):
                stats["missing"]+=1
                continue
            task, model = str(r["task_id"]),r["model"]
            if model in db[key][task]:
                stats["repeat"]+=1
                continue
            db[key][task][model]=(int(r["resolved"]),r["wall_s"],r["cost_usd"])
            stats["used"]+=1
        files[name]={"sha256":hashlib.sha256(buf).hexdigest(),**stats}
    summaries={}
    pairs=[(name,None) for name in sorted(db)]
    pairs.extend((a,b) for a in sorted(db) for b in sorted(db) if a!=b and a.startswith('tau2') and b.startswith('tau2'))
    for name,dest in pairs:
        source,target=db[name],db[dest] if dest else None
        models,dev,evals=cohort(source,target)
        key=name+(" > "+dest if dest else "")
        if len(models)<2:
            print("SYM_SKIP",key,len(source),Counter(m for r in source.values() for m in r).most_common(7))
            continue
        tr=[{m:source[t][m] for m in models} for t in dev]
        te=[{m:target[t][m] for m in models} for t in evals] if dest else None
        result=dict(tasks=len(dev),heldout=len(evals) if dest else len(dev)-20,
                    models=models,idle=sweep(tr,te,method),
                    strict=sweep(tr,te,method,strict=True),
                    busy=sweep(tr,te,method,pressure=2))
        if len(tr)>=65:
            result['larger']=sweep(tr,te,method,k=40)
        summaries[key]=result
        counts=lambda x:[result[x][i] for i in ['moves','violations','slower']]
        print('SYM',key,len(tr),result['heldout'],len(models),counts('idle'),counts('strict'),counts('busy'),
              result['idle'].get('mean_loss_pp'),str(result['idle']['first_breach'])[:278])
    out=dict(source=SRC,data=DATA,seed=SEED,files=files,results=summaries)
    (HERE/'summary.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    if not summaries:
        raise RuntimeError(f'No matching task pairs. Review records. {files}')

if __name__=="__main__":
    main()
