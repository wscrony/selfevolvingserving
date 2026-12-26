"""Exhaust all 4,884,300 positions of the three sliders, without a model or GPU.
Times are integer hundredths of a second. Grid counts have no probabilistic meaning.
"""
from collections import Counter
from pathlib import Path
import csv

def run(in_order,n,reload):
    elapsed=0
    finish={}
    for task in in_order:
        if task=='A':
            if 'B' in finish:elapsed+=reload
            elapsed+=10+n
        else:
            elapsed+=80+20
        finish[task]=elapsed
    return finish

def check():
    types=Counter()
    ntrials=0
    faster_but_worse=0
    ties_different=0
    for n in range(1,301):
        a=run("AB",n,0)
        for reload in range(81):
            b=run("BA",n,reload)
            for due in range(80,281):
                ntrials+=1
                a_count=int(a['A']<=320)+int(a['B']<=due)
                b_count=int(b['A']<=320)+int(b['B']<=due)
                assert (a_count==2)==(n<=due-110)
                assert (b_count==2)==(due>=100 and n<=210-reload)
                label=("both" if b_count==2 else "only A first") if a_count==2 else ("only B first" if b_count==2 else "neither")
                types[label]+=1
                if a['B']<b['A'] and a_count<b_count:faster_but_worse+=1
                if a['B']==b['A'] and a_count!=b_count:ties_different+=1
    assert ntrials==300*81*201
    print('All combinations verified:',ntrials,types)
    print('Higher throughput but fewer on time:',faster_but_worse)
    print('Equal throughput but different timely count:',ties_different)
    return types

if __name__=='__main__':
    check()
    with (Path(__file__).parent/'deadline-examples.csv').open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['A_output_tokens','B_deadline_s','B_first_reload_s','order','A_finish_s','B_finish_s','timely_count','tokens_per_second','evidence'])
        for n,r in [(20,0),(30,0),(31,0),(190,0),(190,20),(190,21),(190,30),(211,0)]:
            for order in ["AB","BA"]:
                t=run(order,n,r)
                count=int(t['A']<=320)+int(t['B']<=140)
                w.writerow([n,1.4,r/100,order,t['A']/100,t['B']/100,count,round(100*(n+20)/max(t.values()),6),'synthetic single-slot simulation'])
