"""Standalone optional GPU trial. Four waves of four. Use all_sizes.json from field/gpu.

Example: python3 -u live_gpu.py --blocks 1 --repeats 2 --seconds 1500
--blocks 0 uses all available held-out blocks. Each trial is measured afresh.
--check validates scheduling, inputs and arithmetic with a toy clock only.
"""
import argparse
import json
import os
from pathlib import Path
from statistics import mean
from time import perf_counter

HERE = Path(__file__).resolve().parent
MODEL = "Qwen/Qwen3-0.6B"
REV = "c1899de289a04d12100db370d81485cdf75e47ca"
CANDIDATES = {"FreeInference":"short", "nl2bash":"long", "tau2_airline":"long"}
LIMITS = (30.,10.,2.5)
START = perf_counter()


def elapsed():
    return perf_counter()-START


def emit(kind, body):
    print(kind, json.dumps(body,separators=(',',':')), flush=True)


def persist(file,data):
    tmp=file.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,separators=(',',':')))
    os.replace(tmp,file)


def init_model():
    import torch, transformers
    torch.manual_seed(20261227)
    torch.set_num_threads(2)
    model = transformers.AutoModelForCausalLM.from_pretrained(
        MODEL,revision=REV,use_safetensors=True,torch_dtype=torch.bfloat16,
        attn_implementation='sdpa').to('cuda').eval()
    meta = dict(model=MODEL,revision=REV,device=torch.cuda.get_device_name(),
                torch=torch.__version__,transformers=transformers.__version__,dtype='bfloat16')
    @torch.inference_mode()
    def measure(rows,ids,stop):
        torch.cuda.synchronize()
        start=perf_counter()
        p=max(rows[j][0] for j in ids)
        lengths=torch.tensor([rows[j][0] for j in ids],device='cuda')
        mask=(torch.arange(p,device='cuda')[None,:]>=p-lengths[:,None]).long()
        x=(torch.arange(p,device='cuda')[None,:]+lengths[:,None]+torch.tensor(ids,device='cuda')[:,None])%31000+64
        pos=(mask.cumsum(1)-1).clamp(min=0)
        cache=None
        # Match the chunked prefill in field/gpu/measure.py.
        for i in range(0,max(0,p-2048),2048):
            n=i+2048
            h=model(input_ids=x[:,i:n],attention_mask=mask[:,:n],position_ids=pos[:,i:n],
                    past_key_values=cache,use_cache=True,logits_to_keep=1)
            cache=h.past_key_values
            del h
        if cache is not None:
            x=x[:,n:]
            pos=pos[:,n:]
        ts=[]
        for step in range(max(rows[j][1] for j in ids)):
            z=model(input_ids=x,attention_mask=mask,position_ids=pos,
                    past_key_values=cache,use_cache=True,logits_to_keep=1)
            x=z.logits[:,-1,:].argmax(-1,keepdim=True)
            cache=z.past_key_values
            mask=torch.cat((mask,torch.ones_like(x)),dim=1)
            pos=pos[:,-1:]+1
            torch.cuda.synchronize()
            ts.append(perf_counter()-start)
            if step%16==0 and elapsed()>stop:
                raise TimeoutError
        return ts
    return meta,measure


def schedule(rows,rel,policy,measure,stop):
    """Closed batch. Service clocks are measured. Idle time is logical."""
    assert len(rows)==len(rel)==16 and sorted(rel)==rel and rel[0]==0
    calls=[None]*len(rows)
    waiting=list(range(len(rows)))
    batches=[]
    now=idle=0.
    for k in range(4):
        if elapsed()>=stop:raise TimeoutError
        # No dispatch before four calls have arrived. Only those already in
        # queue at dispatch are ranked. Earlier arrivals win ties.
        if now<rel[waiting[3]]:
            idle+=rel[waiting[3]]-now
            now=rel[waiting[3]]
        pool=[i for i in waiting if rel[i]<=now]
        if policy!='fifo':
            pool.sort(key=lambda i:rows[i][0], reverse=policy=='long')
        ids=pool[:4]
        assert len(ids)==4
        for i in ids:waiting.remove(i)
        ts=measure(rows,ids,stop)
        assert len(ts)==max(rows[i][1] for i in ids) and ts[0]>0
        assert all(a<b for a,b in zip(ts,ts[1:]))
        for i in ids:
            delay=now-rel[i]
            out=rows[i][1]
            first=delay+ts[0]
            finish=delay+ts[out-1]
            slack=min(6.+.05*j-(delay+ts[j]) for j in range(out))
            assert 0<=delay<first<finish
            calls[i]=dict(batch=k+1,wait=delay,ttft=first,finish=finish,
                          q1_slack=slack,tpot=(finish-first)/(out-1))
        batches.append(dict(ids=ids,at=now,ready=len(pool),steps=ts))
        now+=ts[-1]
    assert not waiting and all(calls)
    tokens=sum(b for a,b in rows)
    assert abs(now-max(rel[i]+v['finish'] for i,v in enumerate(calls)))<1.e-6
    return dict(calls=calls,batches=batches,wall=now,idle=idle,tokens=tokens,tps=tokens/now)


def summary(r):
    return dict(wall=round(r['wall'],5),idle=round(r['idle'],5),
                ttft6=sum(x['ttft']<=6 for x in r['calls']),
                q1=sum(x['q1_slack']>=0 for x in r['calls']),
                below=[sum(x['finish']<q for x in r['calls']) for q in LIMITS],
                rate=round(r['tps'],5))


def main():
    opts=argparse.ArgumentParser()
    opts.add_argument('--sizes',type=Path,default=HERE/'all_sizes.json' if (HERE/'all_sizes.json').exists() else HERE.parent/'gpu'/'all_sizes.json')
    opts.add_argument('--out',type=Path,default=HERE/'live_gpu.json')
    opts.add_argument('--blocks',type=int,default=1)
    opts.add_argument('--repeats',type=int,default=2)
    opts.add_argument('--loads',type=float,nargs='+',default=[0.,.5,1.,1.5])
    opts.add_argument('--datasets',nargs='+',choices=list(CANDIDATES),default=list(CANDIDATES))
    opts.add_argument('--seconds',type=float,default=1500.)
    opts.add_argument('--check',action='store_true')
    opts.add_argument('--stdout-pairs',action='store_true')
    args=opts.parse_args()
    assert args.blocks>=0 and args.repeats>0 and min(args.loads)>=0
    sizes=json.loads(args.sizes.read_text())
    counts={k:min(len(sizes[k])//16-1,args.blocks or 999) for k in args.datasets}
    if args.check:
        def measure(rows,ids,stop):
            return [.0001*max(rows[i][0] for i in ids)+.02*(j+1) for j in range(max(rows[i][1] for i in ids))]
        meta={'check':True}
    else:
        meta,measure=init_model()
        measure([[1024,32]]*4,list(range(4)),args.seconds)
    total=sum(counts.values())*len(args.loads)*args.repeats
    data=dict(meta=meta,goal=total,completed=False,policy=CANDIDATES,
              limits=LIMITS,calibration={},pairs=[])
    emit("READY",dict(meta=meta,pairs=total,blocks=counts,seconds=args.seconds))
    try:
        for name in args.datasets:
            dev=sizes[name][:16]
            clock=schedule(dev,[0.]*16,'fifo',measure,args.seconds)
            data['calibration'][name]=dict(sizes=dev,result=clock)
            if not args.check:persist(args.out,data)
            emit('CALIBRATION',[name,clock['wall'],elapsed()])
        # Keep paired, reversed runs of both cohorts early in the time budget.
        for b in range(1,max(counts.values())+1):
            for h,scale in enumerate(args.loads):
                for idx,name in enumerate(args.datasets):
                    if b>counts[name]:continue
                    rows=sizes[name][16*b:16*(b+1)]
                    clock=data['calibration'][name]['result']['wall']
                    rel=[scale*clock*(i//4)/4 for i in range(16)]
                    for rep in range(args.repeats):
                        policies=['fifo',CANDIDATES[name]]
                        if (rep+b+h+idx)%2:policies.reverse()
                        results={}
                        for pol in policies:
                            results[pol]=schedule(rows,rel,pol,measure,args.seconds)
                        pair=dict(name=name,block=b,scale=scale,rep=rep,release=rel,
                                  sizes=rows,results=results)
                        data['pairs'].append(pair)
                        if not args.check:persist(args.out,data)
                        emit('CHECK' if args.check else 'PAIR',
                             [len(data['pairs']),name,b,scale,rep,{k:summary(v) for k,v in results.items()},round(elapsed(),2)])
                        if args.stdout_pairs and not args.check:emit('RAW',pair)
        data['completed']=True
    except TimeoutError:
        emit('STOP','Budget reached. Only finished pairs retained.')
    finally:
        data['seconds']=elapsed()
        if not args.check:persist(args.out,data)
    emit('SELFTEST' if args.check else 'END',[data['completed'],len(data['pairs']),total,elapsed()])


if __name__=='__main__':
    main()
