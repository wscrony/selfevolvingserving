"""Report how nominal loads change when later sessions have different prompt totals."""
from statistics import mean
from pathlib import Path
import csv,json
here=Path(__file__).resolve().parent

def average(part):
    return mean(sum(.02+p/4000 for p,o,g,h in s['steps']) for s in part)

def measure(name,rows):
    a,b=len(rows)//5,len(rows)*2//5
    earlier,later=average(rows[:a]),average(rows[b:])
    prompts=[s[0] for row in rows for s in row['steps']]
    return [name,len(rows),len(prompts),sum(p>131072 for p in prompts),
            round(earlier,5),round(later,5),round(later/earlier,6),
            round(.65*later/earlier,6),round(1.2*later/earlier,6)]

if __name__=='__main__':
    groups=json.loads((here.parent/'traces.json').read_text())
    with (here/'demand.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['cohort','sessions','calls','prompts_beyond_retention','mean_train_uncached_s',
            'mean_test_uncached_s','ratio','test_demand_at_065','test_demand_at_120'])
        for name,rows in sorted(groups.items()):
            if len(rows)>=5 and all('observed' in r for r in rows):
                w.writerow(measure(name,rows))
