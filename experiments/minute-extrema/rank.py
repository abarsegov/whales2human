"""Test earlier-only nonlinear depth interpolation and order constraints."""
from contextlib import redirect_stdout
from itertools import product
import io
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import coarse as c
import order as o
import marks as m
from scale import B,C
import gain as g


def fit(u,z):
    x,r,w = np.unique(u,return_inverse=True,return_counts=True)
    y = np.bincount(r,weights=z)
    blocks = []
    for i,(p,n) in enumerate(zip(y,w)):
        blocks.append((i,i+1,p,n))
        while len(blocks)>=2:
            l,_,a,b = blocks[-2]
            _,h,d,e = blocks[-1]
            if a/b<=d/e:
                break
            blocks[-2:] = [(l,h,a+d,b+e)]
    out = np.empty(len(x))
    for low,high,p,n in blocks:
        out[low:high] = p/n
    assert (np.diff(out)>=0).all()
    # Separate all-block formula with weights for tied inputs.
    q = np.r_[0.,np.cumsum(y)]
    s = np.r_[0,np.cumsum(w)]
    for j,f in enumerate(out):
        means = ((q[j+1:]-q[:j+1,None])/(s[j+1:]-s[:j+1,None]))
        assert abs(means.min(axis=1).max()-f)<1e-7
    return x,out


def check():
    n = 0
    for u in ([1,0,1,3],[3,2,1,0],[0,1,2,3],[1,1,1,1]):
        for z in product(range(3),repeat=4):
            fit(np.array(u),np.array(z))
            n += 1
    print("max-min synthetic checks",n)


def e_min(u,z):
    # If equal inputs occur, use all of them at once.
    grid,idx = np.unique(u,return_inverse=True)
    left = np.full(len(grid),-np.inf)
    np.maximum.at(left,idx,z)
    lower = np.maximum.accumulate(left)[idx]
    e = max(lower-z)/2
    direct = max(a-b for x,a in zip(u,z) for y,b in zip(u,z) if x<=y)/2
    assert e==direct and (abs(lower-e-z)<=e+1e-8).all()
    return e


def envelope(u,z,v,y):
    lo = np.array([max(z[u<=p],default=-np.inf)-3 for p in v])
    hi = np.array([min(z[u>=p],default=np.inf)+3 for p in v])
    assert (lo<=hi+1e-8).all()
    span = hi-lo
    defined = np.isfinite(span)
    print("envelope uncovered, misses plus 3, median max width m",int(sum(~defined)),
          int(sum((y<lo-3)|(y>hi+3))),c.fmt([np.median(span[defined]),max(span[defined])])
          if defined.any() else "undefined")


def evaluate(label,b,data,mask,n,models,u,z,feasible):
    idx,v,y,dt = (r[mask] for r in data)
    assert len(v)==n
    print(label,n,"marginal error metrics median p90 max fraction within 3")
    if feasible:
        envelope(u,z,v,y)
    metrics = {}
    for key,curve in models.items():
        x,values = curve
        metrics[key] = g.error(np.interp(v,x,values),y)
        print("curve",key,c.fmt(metrics[key]),"extrapolated",int(sum((v<x[0])|(v>x[-1]))))
    raw = np.median(abs(v-y))
    bias = np.median(abs(v+np.median(z-u)-y))
    affine = np.median(abs(g.predict(g.fit(u,z),v)-y))
    valid = (idx>0)&(idx<len(b.time)-1)
    i = np.flatnonzero(valid)
    valid[i] &= np.isfinite(b.first[idx[i]-1])&np.isfinite(b.first[idx[i]+1])
    assert valid.any()
    pred = np.interp(v[valid],*models["full"])
    disp = [np.median(abs(pred-b.first[idx[valid]+s])) for s in (-1,0,1)]
    print("median raw bias affine then displaced -1 0 +1",c.fmt([raw,bias,affine,*disp]),"n",sum(valid))
    good = (all(a[0]<=1 and a[1]<=3 for a in metrics.values()) and
            metrics["full"][0]<=min(raw,bias)/2 and metrics["full"][0]<affine and
            metrics["full"][3]>=.9 and disp[1]<min(disp[0],disp[2]))
    return bool(good)


def ranges(b,values,start,end,model):
    pairs = []
    for t,depths in sorted(values.items()):
        j = b.time.searchsorted(t,side="right")-1
        if start<=j<end:
            assert j+1<len(b.time) and b.time[j+1]-b.time[j]==c.MIN
            assert np.isfinite([b.lo[j],b.hi[j]]).all()
            pairs.extend((j,u) for u in depths)
    idx,u = map(np.array,zip(*pairs))
    z = np.interp(u,*model)
    d = np.maximum(0,np.maximum(b.lo[idx]-z,z-b.hi[idx]))
    print("ranges",start,len(pairs),"extrapolated",int(sum((u<model[0][0])|(u>model[0][-1]))),
          "outside 0 1 3, max m",*(int(sum(d>e)) for e in (0,1,3)),c.fmt(max(d)))
    return bool(max(d)<=3)


def focus(b,values,model):
    rows = {j:[] for j in range(301,310)}
    for t,depths in sorted(values.items()):
        j = int(b.time.searchsorted(t,side="right"))-1
        if j in rows:
            rows[j].append((t,np.interp(depths,*model)))
    assert sum(map(len,rows.values()))==1454
    checks = np.array([m.compatibility(b,j,r) for j,r in rows.items()])
    for e in (1,3):
        a,d = (checks[:,i]<=e+1e-8 for i in (1,2))
        print("orders",e,"neither short long both",*(int(sum(p)) for p in (~(a|d),a&~d,d&~a,a&d)))
    for j in (301,304,307):
        pts = m.intervals(v for k in range(j,j+3) for t,v in rows[k])
        up,down = m.turns(pts)
        print("period",j,"grid up down conditional bound m",c.fmt(
              [c.path(b.first[j:j+4]),up,down,max(0,min(up,down)-6)]))


def main(archive,listing):
    assert __debug__
    check()
    with redirect_stdout(io.StringIO()):
        tags = c.read(archive,listing)
    o.endings(archive,tags)
    values,missing = m.obtain(archive,listing,tags,{B,C})
    assert not missing
    b = tags[C]
    data = g.anchors(b,values[C])
    idx,v,y,dt = data
    train = (idx<291)&(b.time[idx]+dt<b.time[291])
    central = (idx>=301)&(idx<310)
    later = idx>=320
    u,z = v[train],y[train]
    assert len(v)==229 and len(u)==145
    for label,mask in zip(("early","central","later","pooled","all"),
                          (train,central,later,train|central|later,np.ones(len(v),bool))):
        print("least error",label,int(sum(mask)),c.fmt(e_min(v[mask],y[mask])))
    feasible = e_min(u,z)<=3
    print("envelopes feasible",bool(feasible))
    models = {"full":fit(u,z)}
    for k,leave in enumerate(np.array_split(np.arange(len(u)),3)):
        models["omit"+str(k+1)] = fit(np.delete(u,leave),np.delete(z,leave))
    a = evaluate("central",b,data,central,9,models,u,z,feasible)
    d = evaluate("later",b,data,later,56,models,u,z,feasible)
    model = models["full"]
    _,x,w,_ = g.anchors(tags[B],values[B])
    print("wrong 199b",len(x),"raw mapped medians m",c.fmt([np.median(abs(x-w)),
          np.median(abs(np.interp(x,*model)-w))]))
    f = ranges(b,values[C],301,310,model)
    l = ranges(b,values[C],320,len(b.time),model)
    focus(b,values[C],model)
    print("tick central later, range central later, all",a,d,f,l,a and d and f and l)


if __name__=="__main__":
    main(*sys.argv[1:])
