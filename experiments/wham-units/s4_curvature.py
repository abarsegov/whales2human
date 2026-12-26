"""Replay the prespecified S4b variogram diagnostic on the original caches."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import json
import numpy as np
from s4_metrics import load,median
from threadpoolctl import threadpool_limits

ARMS=("H","D","spectral")
NAMES=("switched","smooth","randomized")

def score(values):
    x=np.asarray(values,dtype=np.float64)
    if x.ndim!=3 or x.shape[:2]!=(25,40) or not np.isfinite(x).all():
        raise ValueError("bad component")
    v=[float(np.sum((x[:,k:]-x[:,:-k])**2,axis=2).mean()) for k in (1,2,3)]
    a,b,c=v
    s=(c-a)/c if c>1e-12 else None
    r=(c-2*b+a)/(c-a) if s is not None and s>.1 else None
    pred=None if s is None else (2 if r is None else int(r>=.125))
    return dict(V=v,S=s,R=r,pred=pred)

def summarize(items):
    counts=[[sum(t["pred"]==j for t in row) for j in [0,1,2,None]] for row in items]
    ok=np.array([[x["pred"]==f for x in row] for f,row in enumerate(items)])
    def larger(a,b,k):
        return sum(x[k] is not None and y[k] is not None and x[k]>y[k]
                   for x,y in zip(items[a],items[b]))
    stats={"columns":list(NAMES)+["abstain"],"confusion":counts,
           "correct":int(ok.sum()),"all_three":int(ok.all(axis=0).sum()),
           "pass":all(counts[j][j]>=13 for j in range(3)),
           "S_switched_gt_random":larger(0,2,"S"),
           "S_smooth_gt_random":larger(1,2,"S"),"R_smooth_gt_switched":larger(1,0,"R")}
    for k in ("S","R"):
        data=[[x[k] for x in row if x[k] is not None] for row in items]
        stats[k]=[dict(n=len(v),median=median(v)) for v in data]
    return stats,ok

def main():
    rows={k:[[] for _ in NAMES] for k in ARMS}
    checksums={}
    for f in range(3):
        for i in range(16):
            item,checksums[f"{f}:{i}"]=load(f,i,"clean")
            a=item["I"][:,:,:4]
            for k in ARMS:
                x=a-a.mean(2,keepdims=True) if k=="spectral" else item[k]
                rows[k][f].append(score(x))
    summary,correct={},{}
    for k in ARMS:
        summary[k],correct[k]=summarize(rows[k])
        print(k,summary[k]["confusion"],summary[k]["pass"],flush=True)
    diff={}
    for k in ("D","spectral"):
        x=(correct["H"].astype(int)-correct[k].astype(int)).mean(axis=0)
        diff[k]=dict(H_minus_reference=float(x.mean()),better=int((x>0).sum()),
                     ties=int((x==0).sum()),worse=int((x<0).sum()))
    report=dict(summary=summary,paired=diff,rows=rows,cache_sha256=checksums)
    (ROOT/"s4-curvature.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",
                                         encoding="utf8")

if __name__=="__main__":
    with threadpool_limits(1):
        main()
