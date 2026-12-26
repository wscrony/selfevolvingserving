"""External transfer test. Freeze short-first from the completed FreeInference run."""
from measure import *
timed([[1024,32]]*8,range(8),'fifo')
name='mbpp'
rows=data[name]
assert json.loads((here/'raw_chunk.json').read_text())['results']['FreeInference']['choice']=='short'
dev=[]
for rep in range(2):
    seq=list(range(16));random.Random(94+rep).shuffle(seq)
    v=timed(rows[:16],seq,'fifo')
    del v['events']
    dev.append({'fifo':v})
    print('calibration',rep,v['batch'][-1],flush=True)
test=[]
for block in [1,2]:
    for rep in range(2):
        pair={}
        for p in (['fifo','short'] if (rep+block)%2 else ['short','fifo']):
            z=timed(rows[16*block:16*(block+1)],range(16),p)
            del z['events']
            pair[p]=z
            print('paired',block,rep,p,z['batch'][-1],flush=True)
        test.append(pair)
    info['results'][name]=dict(dev=dev,validation=[],choice='transfer',probe='short',
        clock=max(dev[0]['fifo']['done']),source='FreeInference',eval=test)
    save()
print('COMPLETE',flush=True)
