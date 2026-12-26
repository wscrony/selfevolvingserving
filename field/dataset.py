"""Assemble the interactive views from the checked-in measurement files."""
from pathlib import Path
import json
import csv
ROOT = Path(__file__).resolve().parent

def load_study():
    def read(folder, filename):
        return json.loads((ROOT / folder / filename).read_text(encoding='utf-8'))
    def rows(name):
        with (ROOT / 'rsi' / name).open(encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f):
                yield {k: v if k in {'cohort','condition','base','winner','guard','timing'}
                       else int(v) if v.isdecimal() else float(v) for k,v in r.items()}
    examples = {}
    for j in rows('tasks.csv'):
        if j['timing'] == 'primary' and j['newly_late']:
            key = j['cohort'], j['block']
            if key not in examples or key == ('FreeInference-07',11) and j['job']==5:
                examples[key]=j
    cases = [dict(r,example=examples.get((r['cohort'],r['block'])))
             for r in rows('pairs.csv') if r['condition']=='default']
    experiment = read('rsi','rollback.json')
    witness = next(r for r in experiment['continuous']['groups'] if r['dataset']=='FreeInference-07' and r['block']==7)
    service={name:read("slo",name+".json") for name in ("identity","diagnosis","fi_capacity","summary","populations")}
    service["grid"]=read("slo","fi_grid.json")
    service["curves"]=read("slo","capacity.json")
    live = read("slo", "live_summary.json") if (ROOT / "slo" / "live_summary.json").is_file() else None
    if live and live.get('complete'):
        timing = read('slo','live_gpu.json')['pairs']
        live['timing'] = [dict(name=r['name'], scale=r['scale'], rep=r['rep'], sizes=r['sizes'],
            release=r['release'], results={k:{'calls':v['calls']} for k,v in r['results'].items()}) for r in timing]
    return dict(live_gpu=live,service=service,gpu_slo=read("slo","gpu_slo.json"),curve=read("rsi","trajectory.json"),witness=witness, rollback=experiment['summary'], rolling=read('rsi','rolling.json'),gpu=read('gpu','summary.json'),cases=cases,
                reversals=read('rsi','reversals.json'),quartiles=read('rsi','strata.json')['quartiles'])
