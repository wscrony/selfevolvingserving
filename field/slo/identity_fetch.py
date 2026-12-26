"""Rebuild account equality and observed TTFT for the pinned FreeInference subset.

pip install orjson pyarrow zstandard
python field/slo/identity_fetch.py /tmp/fi-linked.json
The output is a temporary numerical join for analysis. Publish aggregates only.
"""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import io
import json
import shutil
import sys
import orjson
import zstandard as zstd
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import prepare as src

EXPECTED = '72f84bb73273b4d42a958a8e3d70713928343ff841caf5c1cd61bdb7ac354cc2'

def encode(d):
    return json.dumps(d,sort_keys=True,separators=(',',':')).encode()

def extract():
    releases=json.loads((HERE.parent/'cohorts.json').read_text())
    files=[(name,p) for name,p in releases['files'] if name==src.FI]
    assert len(files)==6 and releases['pinned'][src.FI]==src.revs[src.FI]
    accounts,sessions={},{}
    def index(mapping,value):
        return mapping.setdefault(value,len(mapping)) if value else None
    with ThreadPoolExecutor(3) as workers:
        for (_,fname),path in zip(files,workers.map(src.get,files)):
            cohort='FreeInference-'+fname.split('/')[-1][5:7]
            with io.BufferedReader(zstd.open(path,'rb')) as f:
                for line in f:
                    record=orjson.loads(line)
                    groups=defaultdict(list)
                    for c in record['requests']:
                        groups[c['turn_index']].append(c)
                    for raw in groups.values():
                        seq=[]; prev=[]; last_model=None
                        calls=sorted(raw,key=lambda c:c['start_ms'])
                        for c in calls:
                            tok=c.get('provider_tokens') or {}
                            p=int(tok.get('prompt') or 0)
                            o=int(tok.get('completion') or 0)
                            blocks=c.get('block_ids') or []
                            h=0
                            if last_model==c['model']:
                                for a,b in zip(blocks,prev):
                                    if a!=b:break
                                    h+=16
                            seq.append((c['start_ms']/1000,c['end_ms']/1000,p,o,
                                        min(h,seq[-1][2] if seq else 0)))
                            prev=blocks
                            last_model=c['model']
                        before=len(src.items[cohort])
                        src.batch(cohort,seq)
                        if len(src.items[cohort])==before:continue
                        a=index(accounts,record.get('user_id'))
                        s=index(sessions,record.get('session_id'))
                        timing=[c.get('ttft_ms') for c in calls]
                        streamed=[1 if c.get('stream') is True else 0 if c.get('stream') is False else None for c in calls]
                        src.items[cohort][-1]['meta']=[a,s,timing,streamed]
            path.unlink()
            print('Projected',cohort,len(src.items[cohort]),flush=True)
    out={}
    for k,rows in src.items.items():
        rows.sort(key=lambda r:r['t'])
        origin=rows[0]['t']
        for r in rows:
            r['t']=round(r['t']-origin,3)
        out[k]=[r.pop('meta') for r in rows]
    assert sha256(encode(src.items)).hexdigest()==EXPECTED, 'Trace projection mismatch'
    print('Verified',sum(map(len,out.values())),'turns in exact replay order.')
    return out

if __name__=='__main__':
    try:
        payload=extract()
        Path(sys.argv[1]).write_bytes(encode(payload))
    finally:
        shutil.rmtree(src.folder,ignore_errors=True)
