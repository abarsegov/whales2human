"""Post hoc HU edge checks. Rerun the locked detector on paired stream templates."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys

import numpy as np

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from hu_run import model, world, local


def rank_auc(x,y):
    # Group all ties. Count the negative ranks strictly below and half the tied negatives.
    _,ix=np.unique(x,return_inverse=True)
    pos=np.bincount(ix,weights=y.astype(float))
    neg=np.bincount(ix,weights=(~y).astype(float))
    return (pos @ (np.cumsum(neg)-.5*neg))/(pos.sum()*neg.sum())


def analyze(grouped):
    hist=np.zeros((2,12),int)
    units=[]
    for group in grouped:
        narrow,common,wide=[],[],[]
        for v,y in group:
            n=len(y)
            if n<12:
                continue
            hist[0]+=v[-12:][::-1]==0
            hist[1]+=1
            edge=np.minimum(np.arange(n),np.arange(n)[::-1])
            def score(m):
                keep=edge>=m
                truth=y[keep]
                if not truth.any() or truth.all():
                    return None
                return (rank_auc(v[keep],truth),rank_auc(edge[keep],truth))
            small=score(2)
            large=score(13)
            if small is not None:
                narrow.append(small)
            if large is not None:
                common.append(small)
                wide.append(large)
        def center(x):
            return np.mean(x,axis=0) if x else (np.nan,np.nan)
        units.append([*center(narrow),*center(common),*center(wide),len(narrow),len(wide)])
    arr=np.array(units)
    assert np.isfinite(arr[:,0]).any() and np.isfinite(arr[:,4]).any()
    return np.r_[np.nanmean(arr[:,:6],axis=0),arr[:,6:].sum(axis=0),
                 np.isfinite(arr[:,4]).sum()],hist


def one(task):
    key,f,i,kind=task
    seed=np.random.SeedSequence([key,ord(f),ord('D'),3,i])
    data,labels,_,_,n=world(seed,f,'D',3 if kind=='active' else 0,erase_offset=kind=='flat')
    scores,pred=model(data)
    grouped=[[(v,y) for hs,ys in zip(hints,truth) for v,y in zip(hs,ys)]
             for hints,truth in zip(pred,labels)]
    a,h=analyze(grouped)
    expected=np.array(local(data,pred,labels))
    assert np.isclose(a[0],np.mean(expected[expected[:,2]>0,0]),rtol=0,atol=1e-12)
    return a,h,n,np.array(scores)


def readback(root):
    rows=map(json.loads,(root/'D.jsonl').read_text().splitlines())
    orig={(r['family'],r['i']):r for r in rows if r['level']==3}
    sham={(r['family'],r['i']):r for r in map(json.loads,(root/'placebo.jsonl').read_text().splitlines())}
    assert len(orig)==len(sham)==120
    return orig,sham


def benchmark(root,workers,key=2026122609,only_flat=False):
    orig,sham=readback(root)
    print("median two-event detector & position, same eligible, 13-event detector & position, n2 n13 groups13")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for f in (['B'] if only_flat else ['A','B']):
            for kind in (['flat'] if only_flat else ['active','zero']+(['flat'] if f=='B' else [])):
                rows=list(pool.map(one,[(key,f,i,kind) for i in range(60)],chunksize=2))
                s=np.array([x[0] for x in rows])
                h=sum(x[1] for x in rows)
                actual=[]
                for i,(v,_,n,sc) in enumerate(rows):
                    r=orig[f,i]
                    assert n==r['n']
                    x=np.array(r['results']['local'])
                    actual.append(x[x[:,2]>0,0].mean())
                    if kind=='active':
                        np.testing.assert_allclose(sc,r['results']['D'],rtol=0,atol=1e-12)
                        assert abs(v[0]-actual[-1])<1e-12
                    if kind=='zero':
                        y=np.array(sham[f,i]['local'])
                        assert abs(v[0]-y[y[:,2]>0,0].mean())<1e-12
                print(f,kind,' '.join(f"{v:.6f}" for v in np.median(s,axis=0)),flush=True)
                if kind!='active':
                    diff=np.asarray(actual)-s[:,0]
                    print("actual minus control",np.quantile(diff,[.05,.50,.95]).round(6),
                          "above",sum(diff>0),"of",len(diff))
                    print("zero scores at distance 0..11 from right edge",(h[0]/h[1]).round(4))


def speech(root):
    t=json.loads((root/"phones.json").read_text())
    p=json.loads((root/"speech_predictions.json").read_text())
    k=json.loads((root/"word_key.json").read_text())
    group=defaultdict(list)
    for raw,v,item in zip(t,p,k,strict=True):
        w=item["w"]
        if not w or any(x>=y for x,y in zip(w,w[1:])) or not set(w)<=set(raw):
            continue
        group[item["s"]].append((np.asarray(v),np.isin(raw,w)))
    a,h=analyze(group.values())
    print("speech mean two-event detector & position, same eligible, 13-event detector & position, n2 n13 speakers13")
    print(' '.join(f"{x:.6f}" for x in a))
    print("zero scores at distance 0..11 from right edge",(h[0]/h[1]).round(4))


if __name__=='__main__':
    if sys.argv[1]=='speech':
        speech(Path(sys.argv[2]))
    else:
        assert sys.argv[1]=='open'
        benchmark(Path(sys.argv[2]),int(sys.argv[3]))
