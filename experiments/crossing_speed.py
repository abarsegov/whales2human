"""Optimistic ceiling on the score of missed excursions. Same CLI as minute_crossing.py."""
from pathlib import Path
import runpy
import sys

import numpy as np

m = runpy.run_path(str(Path(__file__).with_name("minute_crossing.py")))


def clearance(t,r,e):
    # r[i] is the remaining depth deficit and e[i] the clock allowance.
    # Between t[k] and t[k+1] the constraints to the left give lower
    # limits on the crossing time, and those to the right give upper limits.
    best = float("inf")
    for k in range(1,len(t)):
        # For each left/right pair, the travel distances must fit the
        # time between them plus the two independent clock allowances.
        both = (r[:k,None]+r[None,k:])/(t[None,k:]-t[:k,None]+e[:k,None]+e[None,k:])
        left = r[:k]/(t[k]-t[:k]+e[:k])
        right = r[k:]/(t[k:]-t[k-1]+e[k:])
        best = min(best,max(both.max(),left.max(),right.max()))
    return float(best)


def can_cross(t,r,e,v):
    # Independent check. Each anchor excludes an open time interval.
    if v==0:
        return not np.any(r>0)
    blocked = sorted((at-w,at+w) for at,w in zip(t,r/v-e) if w>0)
    cursor = 0.
    for a,b in blocked:
        if a>=cursor:
            return True
        cursor = max(cursor,b)
        if cursor>60:
            return False
    return True


def requirement(t,y,edge,depth_error,clock_error):
    r = np.maximum(0.,edge-y)
    assert r[0]>0 and r[-1]>0
    r[1:-1] = np.maximum(0.,r[1:-1]-depth_error)
    e = np.zeros_like(t)
    e[1:-1] = clock_error
    forced = bool(np.any((y>=edge+depth_error)&(t>=e)&(t<=60-e)))
    speed = clearance(t,r,e)
    assert not can_cross(t,r,e,speed*(1-1e-7))
    assert can_cross(t,r,e,speed*(1+1e-7))
    return speed,forced


def calculate(df,tags,panels,depth,clock):
    out = []
    for row in df.itertuples():
        if row.y:
            out.append((True,False,0.))
            continue
        b,a = tags[row.b],tags[row.a]
        i, = np.flatnonzero(b.row==row.row)
        j, = np.flatnonzero(a.row==row.cue)
        sign = np.sign(b.depth[i]-a.depth[j+1])
        edge = max(sign*b.depth[i-5:i+1])+10
        values = []
        for curves in panels:
            page,_,_ = m["inspect"](curves[row.b],b.time[i],sign,edge)
            if page<0:
                break
            (_,day,x,y), = [p for p in curves[row.b] if p[0]==page]
            at = x-(b.time[i]-day*86400)
            inside = (at>0)&(at<60)
            t = np.r_[0.,at[inside],60.]
            z = sign*np.r_[b.depth[i],y[inside],b.depth[i+1]]
            assert np.all(np.diff(t)>0)
            values.append(requirement(t,z,edge,depth,clock))
        if len(values)<2:
            out.append((False,False,0.))
        else:
            out.append((all(x[1] for x in values),True,min(x[0] for x in values)))
    return [np.array(z) for z in zip(*out)]


def challenge(df,tags,panels,depth,clock):
    certain,covered_negative,v = calculate(df,tags,panels,depth,clock)
    assert covered_negative.sum()==537
    assert ((~covered_negative)&(~certain)).sum()==723
    if depth==0:
        assert certain.sum()==707
    print("allowances",depth,clock,"mandatory",certain.sum(),"of which interior",sum(certain)-695)
    n = df.groupby("b").row.transform("size").to_numpy()
    weight = 2*(df.updated-df.history).to_numpy()/(8*n)
    eligible = (weight>0)&(~certain)
    free = eligible&(~covered_negative)
    possible = eligible&covered_negative
    start = certain|free
    pairs = {p:(df.pair==p).to_numpy() for p in sorted(set(df.pair))}
    g0,p0 = m["fixed"](df,start)

    def best(cap,verbose=False):
        change = possible&(v<=cap)
        g = g0+weight[change].sum()
        scores = {p:p0[p]+4*weight[idx&change].sum() for p,idx in pairs.items()}
        if verbose:
            check,by = m["fixed"](df,start|change)
            assert abs(check-g)<1e-12 and all(abs(scores[p]-by[p])<1e-12 for p in pairs)
            print("cap",round(cap,9),"added",change.sum(),"gain",round(float(g),9),
                  "pairs",np.round(list(scores.values()),9))
        return g>=.001 and min(scores.values())>0

    print("uncovered favorable",int(free.sum()),"covered favorable",int(possible.sum()))
    for speed in [0,1,2,3,5]:
        best(speed,True)
    steps = np.unique(np.r_[0.,v[possible]])
    for i,cap in enumerate(steps):
        if best(cap):
            if i:
                print("last failure")
                assert not best(steps[i-1],True)
            print("first permissive upper bound")
            assert best(cap,True)
            active = possible&(v<=cap)
            for p,idx in pairs.items():
                print("contribution",p,"count",int((idx&active).sum()),
                      "pair gain change",round(float(4*weight[active&idx].sum()),9))
            print("newly admitted",df.loc[possible&(v==cap),"pair"].tolist())
            return
    print("upper bound never reaches joint criterion")


def run(p906,p300,data):
    tags,df = m["original"](p906,data)
    panels = m["plots"](p300,data,tags,df)
    assert clearance(np.array([0.,60.]),np.array([5.,10.]),np.array([0.,0.]))==.25
    for d,t in [(0,0),(5,3)]:
        challenge(df,tags,panels,d,t)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    run(*map(Path,sys.argv[1:]))
