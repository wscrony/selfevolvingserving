"""Cross-check the counts shown to the audience against the rerun tables."""
from pathlib import Path
from dataset import load_study
import json
root=Path(__file__).resolve().parent
def data(name):return json.loads((root/name).read_text())
db=load_study()
all_runs=db['rolling']['production']
main=all_runs['default']
assert (all_runs['all']['blocks'],main['blocks'],main['jobs'],main['calls'])==(79,65,2080,31893)
assert [round(main['stats'][k][0],2) for k in ('t90','full','mean')]==[12.91,1.21,-13.23]
assert main['deadlines'][2]==dict(old=413,new=373,lost=122,saved=162)
assert (main['twice'],main['half'],main['gain_miss'],all_runs['no_rank']['twice'])==(315,699,11,67)
assert len(db['cases'])==99
assert sum(x['selected']['over_twice'] for x in db['quartiles'].values())==315
assert [x['selected']['over_twice'] for x in db['quartiles'].values()]==[12,58,114,131]
assert len(db['reversals'])==5
gate=data('rsi/audit.json')['gates']['embargo_waves']
assert [gate[k] for k in ('blocks','all_eligible','pass_count')]==[65,34,29]
r=db['rollback']['0.05/0.05']
assert (r['unguarded']['twice'],r['guarded']['twice'],r['alarms'],r['never_alarm_twice'])==(112,70,54,24)
w=db['witness']
assert w['breakpoints']==1066 and w['never_behind'] and round(w['jobs'][0]['ratio'],2)==6.86
assert all(x[2]>=x[1] for x in data('rsi/trajectory.json'))
assert db['gpu']['FreeInference']['twice']==8
assert round(db['gpu']['FreeInference']['full_pct'],2)==22.26
assert len(data('script.json'))==33
print('CHECKED: 99 paired blocks, 65 FreeInference changes, five failures, two rollback arms, 1066 decode breakpoints and the film counts.')
