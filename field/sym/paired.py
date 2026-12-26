"""Task-paired sensitivity of the fixed first split. No resampling of overlapping splits."""
import json
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent
def paired(r,seed):
    n=r["n"]
    harm,helped=r["lost"],r["gained"]
    assert harm-helped==r["test"][0]-r["test"][1]
    delta=[-1]*harm+[1]*helped+[0]*(n-harm-helped)
    rng=Random(seed)
    pct=sorted(sum(rng.choices(delta,k=n))*100/n for _ in range(10000))
    return {"losses":harm,"gains":helped,"n":n,"changed":r["moved"],
            "new_minus_old_pp":round(sum(delta)*100/n,3),
            "bootstrap_95_pp":[round(pct[i],3) for i in [249,9749]] if r["moved"] else None}

if __name__=="__main__":
    raw=json.loads((HERE/"summary.json").read_text())
    out={k:paired(v["idle"]["first"],raw["seed"]) for k,v in raw["results"].items()}
    (HERE/"paired.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(out)
