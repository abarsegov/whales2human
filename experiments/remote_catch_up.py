"""Transfer #929's temporal profile to #1056's remote candidate listeners."""
from collections import Counter
from hashlib import sha256
from math import exp
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.optimize import minimize

PINS = {
    "remote_shortage.py":"6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3",
    "paired-opening.sha256":"db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a",
    "catch_up.py":"033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667",
}


def prepare(p1056,p929,p465,data):
    for name,digest in PINS.items():
        src = p929 if name=="catch_up.py" else p1056
        assert sha256((src/name).read_bytes()).hexdigest()==digest,name
    sys.path[:0] = [str(p1056.resolve()),str(p929.resolve())]
    import remote_shortage as r
    import catch_up as cu
    oc = r.load_t465(p465.resolve())
    recs = r.load(data)
    assert len(recs)==33
    diffs,_ = r.precision(recs)
    error = median(v for group in diffs.values() for v in group)
    assert error<=r.PRECISION
    print("pulse median discrepancy",error,flush=True)
    return oc,r,cu,recs


def cohort(oc,r,recs,strict=False):
    rows,dates,unknown,found = r.timelines(oc,recs,r.STRICT if strict else r.PRIMARY)
    v,_,ctx,_ = r.silences(oc,rows,dates,unknown)
    rs = oc.risk_sets(v)
    other,own = r.clocks(oc,ctx)
    n = len({dates[t] for _,t,*_ in found})
    O = oc.observed(oc.design(v,rs,other,own)) if rs else 0
    print("cohort",len(found),n,len(v),len(rs),O)
    if not strict:
        assert n>=r.MIN_ENCOUNTERS and (len(found),len(rs),O)==(27,192,20)
    return v,ctx,own


def direct(u,ends,E,t):
    x = max((e for e in ends if E<e<=t),default=None)
    if x is None:
        return (0,0,0,0)
    d = t-x
    return tuple(map(int,(4*d<=u,u<4*d<=8*u,2*u<d<=4*u,4*u<d<=8*u)))


def coverage(oc,cu,v,ctx,own):
    rs = oc.risk_sets(v)
    tags = cu.tags_from(oc,ctx,own)
    cells = Counter()
    for i,R,e in rs:
        h = tags[v[i]["tag"]]
        for j in R:
            assert v[j]["tag"]==v[i]["tag"]
            E = v[j]["E"]
            head = direct(oc.U,h.ends,E,E+e)
            assert head==h.cov(E+e,E)[:4]
            cells[head.index(1) if any(head) else -1] += 1
    shifts = list(oc.rotation_shifts(ctx,oc.ROTATIONS))
    totals = np.zeros(4,dtype=int)
    assert len(shifts)==499
    for move in shifts:
        new = cu.tags_from(oc,ctx,own,move)
        D = cu.design(v,rs,new,events_only=True)
        for (i,R,e),(_,X,pos) in zip(rs,D,strict=True):
            E,tag = v[i]["E"],v[i]["tag"]
            head = direct(oc.U,move[tag].values(),E,E+e)
            assert head==X[pos][:4]
            totals += head
    print("risk rows",dict(sorted(cells.items())))
    exposure = totals/len(shifts)
    ok = len(rs)>=100 and min(exposure[1:3])>=40
    print("gate",len(rs),totals,exposure,bool(ok),flush=True)
    return tags,shifts,ok


def confirm(oc,D,beta,O,expected):
    # Independent uncompressed partial likelihood with exact gradient.
    x = np.array([a for _,X,j in D for a in X])
    start = np.cumsum([0]+[len(X) for _,X,_ in D[:-1]])
    event = start+np.array([j for _,X,j in D])
    owner = np.repeat(np.arange(len(D)),[len(X) for _,X,_ in D])
    observed = x[event].sum(axis=0)
    def weights(b):
        y = x@b
        a = np.maximum.reduceat(y,start)
        w = np.exp(y-a[owner])
        total = np.add.reduceat(w,start)
        return a+np.log(total),w/total[owner]
    def objective(b):
        denom,prob = weights(b)
        return (sum(denom)-observed@b+.5*oc.LAM*(b@b),prob@x-observed+oc.LAM*b)
    alt = minimize(objective,np.zeros(9),jac=True,method="BFGS",options={"gtol":1e-9})
    delta = max(abs(alt.x-beta))
    residual = max(abs(objective(alt.x)[1]))
    fitted = weights(np.r_[np.zeros(4),beta[4:]])[1]@x[:,:4]
    err = max(abs(fitted-expected))
    assert delta<2e-6 and residual<2e-5 and err<1e-8
    assert np.array_equal(observed[:4],O)
    print("fit check",delta,residual,err)


def estimate(oc,cu,v,tags,label=None,check=False):
    D = cu.design(v,oc.risk_sets(v),tags)
    if not D:
        print(label,"no events")
        return
    compressed = cu.comp(oc,D)
    beta = oc.fit_w(compressed)
    c,_,O,expected = cu.catch_up(compressed,beta)
    if check:
        confirm(oc,D,beta,O,expected)
    if label:
        print("fit",label,len(D),"O",O,"E*",expected,"HR",[exp(b) for b in beta[:4]],"C",c,flush=True)
    return beta,c


def run(*paths):
    oc,r,cu,recs = prepare(*paths)
    v,ctx,own = cohort(oc,r,recs)
    tags,shifts,ok = coverage(oc,cu,v,ctx,own)
    full,c = estimate(oc,cu,v,tags,"all",True)
    deletions = []
    for day in sorted({x["date"] for x in v if x["event"]}):
        sub = [x for x in v if x["date"]!=day]
        b,ratio = estimate(oc,cu,sub,tags)
        print("delete",day,len(v)-len(sub),exp(b[1]),exp(b[2]),ratio)
        deletions.append((b,ratio))
    for k in range(4):
        interval = cu.jack([b[k] for b,_ in deletions],full[k])
        print("interval",k,*[exp(vv) for vv in interval])
    ci = None if c is None or any(z is None for _,z in deletions) else cu.jack([z for _,z in deletions],c)
    print("interval C",ci)
    if ok:
        below = above = 0
        for move in shifts:
            tr = cu.tags_from(oc,ctx,own,move)
            b,_ = estimate(oc,cu,v,tr)
            below += b[1]<=full[1]
            above += b[2]>=full[2]
        p1,p2 = (below+1)/500,(above+1)/500
        print("tails",p1,p2)
        if full[1]>=0 or full[2]<=0:
            print("direction failed")
        elif max(p1,p2)<=.05 and ci is not None and ci[0]>0 and c>=.5:
            print("stable under the transfer rule")
        else:
            print("inconclusive")
    else:
        print("inconclusive, insufficient exposure")
    for label,drop in [
        ("two-repeats",{"CETI23-037","CETI23-224"}),
        ("potential-day",{f"CETI23-{n}" for n in (205,213,222,223,224,225)}),
    ]:
        sub = [x for x in v if x["date"] not in drop]
        estimate(oc,cu,sub,tags,label,True)
    vs,cs,os = cohort(oc,r,recs,True)
    estimate(oc,cu,vs,cu.tags_from(oc,cs,os),"strict",True)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
