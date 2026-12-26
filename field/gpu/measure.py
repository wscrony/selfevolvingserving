"""Time real forwards on fixed-length calls. Only sizes come from the traces."""
from pathlib import Path
import torch,transformers,json,time,math,random,statistics
from transformers import AutoModelForCausalLM
here=Path(__file__).resolve().parent
torch.manual_seed(20261226);torch.set_num_threads(2)
model="Qwen/Qwen3-0.6B"
rev='c1899de289a04d12100db370d81485cdf75e47ca'
m=AutoModelForCausalLM.from_pretrained(model,revision=rev,use_safetensors=True,dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda').eval()
data=json.loads((here/'fresh.json').read_text())
info={'gpu':torch.cuda.get_device_name(),'model':model,'commit':rev,'torch':torch.__version__,'transformers':transformers.__version__,'results':{}}
print(info,flush=True)
@torch.inference_mode()
def timed(rows,seq,policy):
    bsz=4
    ids=list(seq)
    if policy!='fifo':ids.sort(key=lambda i:rows[i][0],reverse=policy=='long')
    done=[0]*len(rows);events=[];batch=[];sizes=[]
    torch.cuda.synchronize()
    start=time.perf_counter()
    for i in range(0,len(rows),bsz):
        group=ids[i:i+bsz]
        p=max(rows[j][0] for j in group)
        lengths=torch.tensor([rows[j][0] for j in group],device='cuda')
        mask=(torch.arange(p,device='cuda')[None,:]>=p-lengths[:,None]).long()
        x=(torch.arange(p,device='cuda')[None,:]+lengths[:,None]+torch.tensor(group,device='cuda')[:,None])%31000+64
        pos=(mask.cumsum(1)-1).clamp(min=0)
        cache=None
        # Chunked causal prefill bounds peak attention mask memory on long inputs.
        for start_pos in range(0,max(0,p-2048),2048):
            n=start_pos+2048
            tmp=m(input_ids=x[:,start_pos:n],attention_mask=mask[:,:n],position_ids=pos[:,start_pos:n],
                  past_key_values=cache,use_cache=True,logits_to_keep=1)
            cache=tmp.past_key_values
            del tmp
        if cache is not None:x=x[:,n:];pos=pos[:,n:]
        for k in range(1,1+max(rows[j][1] for j in group)):
            z=m(input_ids=x,attention_mask=mask,position_ids=pos,past_key_values=cache,use_cache=True,logits_to_keep=1)
            x=z.logits[:,-1,:].argmax(-1,keepdim=True);cache=z.past_key_values
            mask=torch.cat((mask,torch.ones_like(x)),dim=1)
            pos=pos[:,-1:]+1
            torch.cuda.synchronize()
            t=time.perf_counter()-start
            events.append((t,sum(rows[j][1]>=k for j in group)))
            for j in group:
                if rows[j][1]==k:done[j]=t
        batch.append(t);sizes.append([p,k])
        del z,cache
    tokens=sum(o for p,o in rows)
    assert sum(x[1] for x in events)==tokens and min(done)>0
    count=0
    for t,n in events:
        count+=n
        if count>=.9*tokens:break
    return dict(order=ids,done=done,batch=batch,sizes=sizes,events=events,full=tokens/max(done),t90=.9*tokens/t)
def score(z,start,end):
    return sum(n for t,n in z['events'] if start<=t<end)/(end-start) if z['batch'][-2]>=end else 0.
def gate(rs,part):
    pairs=[(r['fifo'],r[part]) for r in rs]
    ratios=[b['rate']/a['rate'] if a['rate']>0 else 0 for a,b in pairs]
    return min(ratios) if min(ratios)<1 else statistics.geometric_mean(ratios)
def save():
    (here/'raw.json').write_text(json.dumps(info,separators=(',',':')))
def trial(name,rows):
    dev=rows[:16]
    preview=timed(dev,range(16),'fifo')
    wall=max(preview['done'])
    train=[];checks=[];test=[]
    for k in range(5):
        isdev=k<2
        seq=list(range(16));random.Random(94+k).shuffle(seq)
        pair={};pols=['fifo','short','long']
        random.Random(311+k).shuffle(pols)
        for p in pols:
            r=timed(dev,seq,p)
            r['rate']=score(r,.05*wall,(.35 if isdev else .50)*wall)
            pair[p]=r
        (train if isdev else checks).append(pair)
    ranks=sorted(['short','long'],key=lambda p:-gate(train,p))
    choices=[p for p in ranks if gate(train,p)>0 and gate(checks,p)>1]
    winner=max(choices,key=lambda p:gate(checks,p),default='fifo')
    # Include best search alternative even on hold, clearly marked diagnostic.
    probe=winner if winner!='fifo' else ranks[0]
    for k in range(1,min(6,len(rows)//16)):
        for rep in range(2):
            pair={}
            for p in (['fifo',probe] if (rep+k)%2 else [probe,'fifo']):
                pair[p]=timed(rows[16*k:16*(k+1)],range(16),p)
            test.append(pair)
    v=dict(dev=train,validation=checks,choice=winner,probe=probe,clock=wall,eval=test)
    for x in train+checks+test:
        for z in x.values():del z['events']
    print(name,winner,probe,[gate(checks,p) for p in ranks],len(test),flush=True)
    info['results'][name]=v
    save()
if __name__=='__main__':
    timed([[1024,32]]*8,range(8),'fifo')
    for name,rows in data.items():
        if name!='mbpp':trial(name,rows)  # Separate frozen transfer run for MBPP.
    print('COMPLETE',flush=True)
