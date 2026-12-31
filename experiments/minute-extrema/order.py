"""Construct different paths from the same multiset of minute depths."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as Q
import gzip
import io
from itertools import product
from pathlib import Path
import sys
from types import ModuleType

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import coarse as c


def endings(path,tags):
    mod = ModuleType("reader")
    exec(compile(c.blob(c.READER).decode().split("NO_COMPASS =")[0],"table.py","exec"),mod.__dict__)
    with gzip.open(path,"rb") as f:
        raw = mod.frame(f.read(235000000),mod.AT,("Deploy","datetime","depth_last","depth_mean"))
    for name,b in tags.items():
        which = raw["Deploy"]==name
        assert np.array_equal(np.rint(raw["datetime"][which]*1000).astype(np.int64)*1000,b.time)
        b.last = raw["depth_last"][which]
        b.mean = raw["depth_mean"][which]


def lengths(x,z,m,M,y):
    # Sort internal samples ascending if x<=z for a shortest path.
    low,high = sorted((x-m+M-m+M-z+abs(z-y),M-x+M-m+z-m+abs(z-y)))
    assert abs(low-(2*(M-m)-abs(x-z)+abs(z-y)))<1e-8
    assert abs(high-low-2*abs(x-z))<1e-8
    return low,high


def check():
    n = 0
    for samples in product(range(4),repeat=5):
        x,*inner,z = samples
        m,M = min(samples),max(samples)
        low,high = lengths(x,z,m,M,3)
        def tv(v):
            return sum(abs(p-q) for p,q in zip(v,v[1:]))
        vals = [tv([x]+sorted(inner,reverse=k)+[z,3]) for k in (False,True)]
        assert min(vals)==low
        if m<x<M and m<z<M:
            assert max(vals)==high
        n += 1
    print("synthetic sequences checked",n)


def geometry(tags,index):
    name,i = index
    b = tags[name]
    x,z,m,M,y = b.first[i],b.last[i],b.lo[i],b.hi[i],b.first[i+1]
    vals = np.array([x,z,b.mean[i]])
    assert np.isfinite([x,z,m,M,y,b.mean[i]]).all(),index
    assert (m-1e-8<=vals).all() and (vals<=M+1e-8).all(),index
    lo,hi = lengths(x,z,m,M,y)
    possible = m<x<M and m<z<M
    return (lo,abs(x-z) if possible else 0.,abs(z-y),possible)


def full(tags,bname,j,changed):
    b = tags[bname]
    trajectory = [b.first[j]]
    for i in range(j,j+3):
        x,z,m,M,y = b.first[i],b.last[i],b.lo[i],b.hi[i],b.first[i+1]
        flip = (bname,i) in changed
        assert not flip or m<x<M and m<z<M
        sequence = (m,M) if bool(x<=z)!=flip else (M,m)
        trajectory.extend([*sequence,z,y])
    return c.path(trajectory)


def score(panel,tags,altered):
    by = {}
    for r in panel:
        result = 0
        for anchor,k in ((r["hi"],1),(r["lo"],-1)):
            result += k*(full(tags,r["b"],anchor,altered)-full(tags,r["b"],anchor-3,altered))
        by.setdefault(r["group"],[]).append(result)
    return float(np.mean([np.mean(v) for v in by.values()]))


def reversal(tags,panel,offset,back,impacts,gain):
    title = "total" if offset==0 else "extra"
    base = back-offset
    sign = 1 if base>0 else -1
    def crosses(v):
        return abs(base)>1e-8 and sign*v < -1e-8
    ordered = sorted((key for key,v in impacts.items() if v*sign<0),key=lambda key:(sign*impacts[key],key))
    cur = base
    picked = set()
    for key in ordered:
        cur += impacts[key]
        picked.add(key)
        if crosses(cur):
            break
    if not crosses(cur):
        print("no opposite",title)
        return
    observed = score(panel,tags,picked)-offset
    assert abs(observed-cur)<1e-8
    print("fewest",title,len(picked),c.fmt(cur),"keys",sorted(picked))
    for cap in sorted({gain[key] for key in ordered}):
        subset = {key for key in ordered if gain[key]<=cap}
        value = base+sum(impacts[key] for key in sorted(subset))
        if crosses(value):
            assert abs(score(panel,tags,subset)-offset-value)<1e-8
            print("least max extra m",title,c.fmt(cap),"count",len(subset),"result",c.fmt(value))
            return
    raise AssertionError("cap")


def analyze(tags,panel,want):
    group = Counter(r["group"] for r in panel)
    weights,uses = Counter(),Counter()
    grid,old,new = 0.,0.,0.
    minute = {}
    for row in panel:
        w = Q(1,len(group)*group[row["group"]])
        grid += float(w)*c.delta(row["v"]-row["w"])[0]
        old += float(w)*c.delta(row["v"]-row["w"])[1]
        name = row["b"]
        data = tags[name]
        for side,anchor,sgn in (("v",row["hi"],1),("w",row["lo"],-1)):
            for k,idx in enumerate((anchor-6,anchor-3,anchor)):
                coef = (0,-1,1)[k]
                step = 0.
                for i in range(idx,idx+3):
                    key = (name,i)
                    if key not in minute:
                        minute[key] = geometry(tags,key)
                    step += minute[key][0]
                    if coef:
                        weights[key] += w*coef*sgn
                        uses[key]+=1
                amount = (step-abs(data.first[idx+3]-data.first[idx]))/2
                assert amount>=row[side][1,k]-1e-8
                assert abs(amount-full(tags,name,idx,set()))<1e-8
                new += float(w)*coef*sgn*amount
    assert max(abs(grid-want[0]),abs(old-want[1]))<1e-6
    assert abs(new-score(panel,tags,set()))<1e-8
    boundaries = np.array([v[2] for v in minute.values()])
    gain = {k:v[1] for k,v in minute.items()}
    impacts = {k:float(w)*gain[k] for k,w in sorted(weights.items())}
    print("panel",len(panel),"all minute extrema and means valid",len(minute),
          "boundary gap m median max",c.fmt([np.median(boundaries),max(boundaries)]))
    print("signed minute uses distinct repeated cancelled interior nonzero",
          sum(uses.values()),len(uses),sum(v>1 for v in uses.values()),sum(w==0 for w in weights.values()),
          sum(bool(minute[k][3]) for k in uses),sum(v!=0 for v in impacts.values()))
    print("grid, previous minimum, tightened minimum, extra",c.fmt([grid,old,new,new-grid]))
    for s in (-1,1):
        changed = {k for k,v in impacts.items() if v*s>0}
        total = new+sum(impacts[k] for k in sorted(changed))
        assert abs(total-score(panel,tags,changed))<1e-8
        print("min" if s<0 else "max","changed",len(changed),"total and extra",c.fmt([total,total-grid]))
    for offset in (0,grid):
        reversal(tags,panel,offset,new,impacts,gain)


def main(archive,listing):
    assert __debug__
    check()
    with redirect_stdout(io.StringIO()):
        tags = c.read(archive,listing)
        panel = c.matched(tags)
    pre = [r for r in panel if r["pre"]]
    assert (len(panel),len(pre))==(30,27)
    endings(archive,tags)
    analyze(tags,panel,(7.673131,9.528777))
    analyze(tags,pre,(-2.922326,-1.704390))
    print("all path and common-order checks passed")


if __name__=="__main__":
    main(*sys.argv[1:])
