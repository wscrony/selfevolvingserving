import urllib.request as q,json
for name in ['harvardMadsys/freeinference_agentic_trace','pagarsky/agent-trace','Exgentic/agent-llm-traces','semianalysisai/cc-traces-weka-no-subagents-051226']:
 try:
    rec=json.load(q.urlopen('https://huggingface.co/api/datasets/'+name+'?blobs=true',timeout=25))
    fs=rec['siblings']
    print('DATA',name,rec['sha'],len(fs))
    print('FILES',[(r['rfilename'],r.get('size')) for r in fs[:8]+fs[-3:]])
    if 'freeinf' in name: print('MIN',sorted([(r.get('size',0),r['rfilename']) for r in fs if 'jsonl' in r['rfilename']])[:8])
 except Exception as e:print('SKIP',e)
