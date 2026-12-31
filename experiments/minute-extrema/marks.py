"""Constrain within-minute depth paths with ordered S429C marks, outcomes only."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as Q
import gzip
import io
from itertools import product
from pathlib import Path
import sys
from types import ModuleType
import math

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import coarse as c
import order as o

EPS = (0,1,3,15)
FOCUS = [("sw05_199b",439),("sw05_199c",301),("sw17_186b",158)]
PIVOT = "sw05_199c"


def intervals(rows):
    # One depth per distinct time, including all observations sharing that time.
    return [(min(r),max(r)) for r in rows]


def ok(pts,path,e):
    # Consume the longest prefix possible on each leg. Deleting a prefix
    # of any feasible suffix leaves it feasible on the same remaining legs.
    j = 0
    for p,q in zip(path,path[1:]):
        inc = q>=p
        while j<len(pts):
            low,high = pts[j]
            l,h = high-e,low+e
            if l>h:
                return False
            t = max(p,l) if inc else min(p,h)
            if (t>min(q,h) if inc else t<max(q,l)):
                break
            p = t
            j += 1
    return j==len(pts)


def error(pts,path):
    if ok(pts,path,0):
        return 0.
    lo,hi = 0.,1.
    while not ok(pts,path,hi):
        hi *= 2
        assert hi<1e6
    while hi-lo>1e-8:
        mid = (lo+hi)/2
        if ok(pts,path,mid):
            hi = mid
        else:
            lo = mid
    return hi


def oracle(pts,path):
    # Independently enumerate splits. Same-time range included by i<=j.
    def cost(segment,p,q):
        if q<p:
            return cost(segment[::-1],q,p)
        value = 0.
        for j,(low,high) in enumerate(segment):
            value = max(value,p-low,high-q)
            for i in range(j+1):
                value = max(value,(segment[i][1]-low)/2)
        return value
    x,y,z,w = path
    return min(max(cost(pts[:i],x,y),cost(pts[i:j],y,z),cost(pts[j:],z,w))
               for i in range(len(pts)+1) for j in range(i,len(pts)+1))


def turns(pts):
    # The largest witnessed rise and fall each use two distinct times.
    up,down = 0.,0.
    minimum,maximum = math.inf,-math.inf
    for low,high in pts:
        up,down = max(up,high-minimum),max(down,maximum-low)
        minimum,maximum = min(minimum,low),max(maximum,high)
    return up,down


def check():
    n = 0
    for size in range(5):
        for pts in product([(-1,-1),(0,0),(1,1),(2,2),(3,3),(0,2)],repeat=size):
            for path in ((0,0,2,1),(2,2,0,0),(1,0,2,1),(1,2,0,1)):
                assert abs(oracle(pts,path)-error(pts,path))<1e-7
                n += 1
            assert turns(pts)==tuple(max([0.]+[pts[j][1]-pts[i][0] for j in range(size)
                        for i in range(size) if (j-i)*s>0]) for s in (1,-1))
    print("split and turn checks",n)


def obtain(archive,listing,tags,names):
    lib = ModuleType("reader")
    exec(compile(c.blob(c.READER).decode().split("NO_COMPASS =")[0],"table.py","exec"),lib.__dict__)
    with gzip.open(archive,"rb") as f:
        d = lib.frame(f.read(235000000),lib.AT,("Deploy","datetime","sfromtot"))
    origins,alltimes = {},{}
    for name in sorted(names):
        mask = d["Deploy"]==name
        tt = d["datetime"][mask]-d["sfromtot"][mask]
        assert np.ptp(tt)==0
        origins[name] = round(float(np.median(tt))*1000)*1000
        alltimes[name] = set()
    lookup = {('"'+n+'"').encode():n for n in names}
    values = {n:defaultdict(list) for n in names}
    missing = Counter()
    with open(listing,"rb") as f:
        assert next(f).split()==[b'"sss"',b'"tag"',b'"z"']
        for row in f:
            _,t,n,z = row.split()
            if n not in lookup:
                continue
            name = lookup[n]
            u = round(float(t)*c.U)+origins[name]
            alltimes[name].add(u)
            if z in (b"NA",b"NaN") or not math.isfinite(float(z)):
                missing[(name,u)] += 1
            else:
                values[name][u].append(float(z))
    for name in sorted(names):
        assert np.array_equal(sorted(alltimes[name]),tags[name].marks)
    return values,missing


def selected(b,i,trim,values,missing):
    t0,t1 = b.time[i:i+2]
    u,v = b.marks.searchsorted([t0+c.U*trim,t1-c.U*trim])
    times = b.marks[u:v]
    rows = [(int(t),values[b.name].get(t)) for t in times if values[b.name].get(t)]
    counts = [len(times),sum(missing[b.name,t] for t in times),
              sum(len(g)-1 for _,g in rows),sum(min(g)!=max(g) for _,g in rows)]
    return rows,counts


def verify_pivot(tags,rows):
    b = tags[PIVOT]
    for j in (301,304,307):
        pairs = [v for i in range(j,j+3) for v in rows[PIVOT,i]]
        grid = c.path(b.first[j:j+4])
        if j==304:
            assert abs(grid-94.808)<.0006
        if not pairs:
            print("segment",j,"no depths")
            continue
        ticks = [b.time[j]]+[t for t,_ in pairs]+[b.time[j+3]]
        up,down = turns(intervals(g for _,g in pairs))
        bounds = [max(0,min(up,down)-2*e) for e in EPS]
        print("segment",j,"times",len(pairs),"first last maxgap s",c.fmt(
            [(ticks[1]-ticks[0])/c.U,(ticks[-2]-ticks[0])/c.U,max(np.diff(ticks))/c.U]),
              "grid up down bounds m",c.fmt([grid,up,down,*bounds]),"half at 15",bool(bounds[-1]>=grid/2))


def keys_for(panel):
    g = Counter(r["group"] for r in panel)
    w = Counter()
    for r in panel:
        for j,s in ((r["hi"],1),(r["lo"],-1)):
            for i in range(j-3,j+3):
                w[r["b"],i] += Q(s*(1 if i>=j else -1),len(g)*g[r["group"]])
    return w


def compatibility(b,i,rows):
    x,z,m,M = (float(v[i]) for v in (b.first,b.last,b.lo,b.hi))
    assert m<min(x,z)<=max(x,z)<M
    pts = intervals(g for t,g in rows)
    envelope = max([0.]+[max(m-a,d-M,(d-a)/2) for a,d in pts])
    y,w = (m,M) if x<=z else (M,m)
    small,big = (error(pts,p) for p in ((x,y,w,z),(x,w,y,z)))
    assert min(small,big)>=envelope-1e-7
    return envelope,small,big


def panel_report(tags,panel,checks,rows):
    weights = keys_for(panel)
    keys = sorted(weights)
    print("panel",len(panel),"minutes",len(keys),"nonempty",sum(bool(rows[k]) for k in keys))
    print("columns e outside neither shorter longer both")
    for name in sorted({k[0] for k in keys})+[None]:
        use = [k for k in keys if k[0]==name or name is None]
        data = np.array([checks[k] for k in use])
        print("by",name or "panel",len(use),"median errors m",c.fmt(np.median(data,axis=0)),
              "max errors m",c.fmt(data.max(axis=0)))
        for e in EPS:
            bad,s,l = (data[:,0]>e+1e-8,data[:,1]<=e+1e-8,data[:,2]<=e+1e-8)
            counts = [int(sum(a)) for a in (bad,~(s|l|bad),s&~l,~s&l,s&l)]
            assert sum(counts)==len(use)
            print("e",e,*counts)
            if name is not None or counts[0]+counts[1]:
                continue
            base = o.score(panel,tags,set())
            for direction in (-1,1):
                altered = {k for k,ss,ll in zip(keys,s,l) if not ss or ll and weights[k]*direction>0}
                total = base+sum(float(weights[k])*o.geometry(tags,k)[1] for k in sorted(altered))
                assert abs(total-o.score(panel,tags,altered))<1e-8
                print("endpoint",direction,c.fmt(total))


def main(archive,listing):
    assert __debug__
    check()
    with redirect_stdout(io.StringIO()):
        tags = c.read(archive,listing)
        panel = c.matched(tags)
    o.endings(archive,tags)
    pre = [r for r in panel if r["pre"]]
    keys = sorted(keys_for(panel))
    assert (len(panel),len(pre),len(keys),len(keys_for(pre)))==(30,27,179,158)
    values,missing = obtain(archive,listing,tags,{k[0] for k in keys})
    for trim in (0,2):
        raw = {k:selected(tags[k[0]],k[1],trim,values,missing) for k in keys}
        rows = {k:raw[k][0] for k in keys}
        print("trim s",trim,"all times missing duplicate inconsistent",
              *np.sum([raw[k][1] for k in keys],axis=0),"empty",sum(not rows[k] for k in keys))
        verify_pivot(tags,rows)
        checks = {k:compatibility(tags[k[0]],k[1],rows[k]) for k in keys}
        for k in FOCUS+[(PIVOT,i) for i in range(304,307)]:
            print("focus",*k,len(rows[k]),c.fmt(checks[k]))
        panel_report(tags,panel,checks,rows)
        panel_report(tags,pre,checks,rows)
    print("time, split, envelope and panel checks passed")


if __name__=="__main__":
    main(*sys.argv[1:])
