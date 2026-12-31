"""Worst depth inversion over all monotone rescalings and constant time translations."""
from collections import defaultdict
from contextlib import redirect_stdout
from itertools import product
import io
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import coarse as c
import marks

WIDTHS = (0,500000,1000000,30000000)
B = "sw05_199b"
C = "sw05_199c"


def usable(b,raw,radius):
    # Keep the same finite marks for all translations. Exclude partial
    # minutes at recording boundaries, holes and unavailable summaries.
    t = np.array([k[0] for k in raw],np.int64)
    a = b.time.searchsorted(t-radius,side="right")-1
    z = b.time.searchsorted(t+radius,side="right")-1
    keep = (a>=0)&(z<len(b.time)-1)
    good = (np.isfinite(b.lo[:-1])&np.isfinite(b.hi[:-1])&(b.lo[:-1]<=b.hi[:-1])
            &(np.diff(b.time)==c.MIN))
    missed = np.r_[0,np.cumsum(~good)]
    valid = np.flatnonzero(keep)
    keep[valid] &= missed[a[valid]]==missed[z[valid]+1]
    return [(int(raw[j][0]),float(raw[j][1]),int(a[j]),int(z[j])) for j in np.flatnonzero(keep)]


def join(left,right):
    # Maximum lower end, minimum upper end, and ordered gap (twice the error).
    a,b,g = left
    x,y,h = right
    return max(a,x),min(b,y),max(g,h,a-y)


class Tree:
    def __init__(self,depths,b,index):
        groups = defaultdict(list)
        for i,u in enumerate(depths):
            groups[u].append(i)
        self.n = 1<<(len(groups)-1).bit_length()
        self.values = [(-float("inf"),float("inf"),0.)]*(self.n*2)
        self.leaves = [None]*len(index)
        self.members = {}
        self.b,self.index = b,index
        for slot,u in enumerate(sorted(groups),self.n):
            self.members[slot] = groups[u]
            for i in groups[u]:
                self.leaves[i] = slot
            self.setleaf(slot)
        for j in reversed(range(1,self.n)):
            self.values[j] = join(self.values[2*j],self.values[2*j+1])

    def setleaf(self,slot):
        a = max(float(self.b.lo[self.index[i]]) for i in self.members[slot])
        h = min(float(self.b.hi[self.index[i]]) for i in self.members[slot])
        self.values[slot] = a,h,max(0.,a-h)

    def change(self,i,j):
        self.index[i] = j
        k = self.leaves[i]
        self.setleaf(k)
        while k>1:
            k = k//2
            self.values[k] = join(self.values[2*k],self.values[2*k+1])


def scan(b,rows,widths):
    w = max(widths)
    events = {s*d:[] for d in widths for s in (-1,1)}
    tree = Tree([u for t,u,j,k in rows],b,[j for t,u,j,k in rows])
    for i,(t,u,j,k) in enumerate(rows):
        for step in range(j+1,k+1):
            shift = int(b.time[step])-t
            assert -w<shift<=w
            events.setdefault(shift,[]).append((i,step))
    for shift,changes in sorted(events.items()):
        for i,q in changes:
            tree.change(i,q)
        yield shift,tree.values[1][2]/2,len(changes)


def direct(b,rows,shift,tiny=False):
    t = np.array([r[0] for r in rows],np.int64)
    u = np.array([r[1] for r in rows])
    j = b.time.searchsorted(t+shift,side="right")-1
    a,h = b.lo[j],b.hi[j]
    if tiny:
        return max(0.,max(a[i]-h[k] for i in range(len(rows))
                           for k in range(len(rows)) if u[i]<=u[k]))/2
    unique,rank = np.unique(u,return_inverse=True)
    prefix = np.full(len(unique),-np.inf)
    np.maximum.at(prefix,rank,a)
    prefix = np.maximum.accumulate(prefix)
    e = max(0.,float(np.max(prefix[rank]-h)))/2
    fit = prefix-e
    assert (np.diff(fit)>=0).all()
    assert (fit[rank]>=a-e-1e-9).all() and (fit[rank]<=h+e+1e-9).all()
    return e


def check():
    b = SimpleNamespace(time=np.arange(7,dtype=np.int64)*c.MIN,
                        lo=np.array([0.,4.,2.,7.,3.,np.nan,0.]),
                        hi=np.array([1.,5.,3.,8.,4.,np.nan,1.]))
    w = c.MIN//2
    assert not usable(b,[(2,0),(4*c.MIN+w,1),(6*c.MIN,2)],w)
    n = 0
    for depths in product(range(3),repeat=4):
        ticks = [c.MIN,2*c.MIN,2*c.MIN,3*c.MIN+w]
        rows = usable(b,list(zip(ticks,depths)),w)
        assert len(rows)==4
        for s,e,k in scan(b,rows,WIDTHS):
            assert e==direct(b,rows,s,True)==direct(b,rows,s)
            if s==0:
                assert k==3
            n += 1
    # Increasing observed depths lie on a monotone scale after the planted
    # +2 second translation, whereas their printed assignments are inverted.
    planted = usable(b,[(2*c.MIN-2*c.U,10.),(3*c.MIN-2*c.U,20.)],w)
    out = dict((s,e) for s,e,k in scan(b,planted,WIDTHS))
    assert out[0]>0 and out[2*c.U]==0
    print("all-pairs states",n,"ties and planted translation passed")


def report(label,b,raw):
    rows = usable(b,raw,max(WIDTHS))
    if not rows:
        print(label,len(raw),"no complete support")
        return
    best = {d:(float("inf"),0) for d in WIDTHS}
    count = 1
    for s,e,k in scan(b,rows,WIDTHS):
        count += int(k>0)
        for d in WIDTHS:
            if -d<=s<=d and e<best[d][0]:
                best[d] = e,s
    indices = {int(b.time.searchsorted(t,side="right"))-1 for t,u,j,k in rows}
    for e,s in set(best.values()):
        assert abs(e-direct(b,rows,s))<1e-9
    print(label,"kept/all minutes states",len(rows),len(raw),len(indices),count,
          "error_m",c.fmt([e for e,s in best.values()]),
          "at_most_3m","".join("Y" if e<=3 else "N" for e,s in best.values()))


def main(archive,listing):
    assert __debug__
    check()
    with redirect_stdout(io.StringIO()):
        tags = c.read(archive,listing)
    values,missing = marks.obtain(archive,listing,tags,{B,C})
    print("missing depth rows",sum(missing.values()),"width_us",*WIDTHS)
    def series(name):
        return [(t,u) for t,v in sorted(values[name].items()) for u in v]
    b = tags[C]
    raw = series(C)
    primary = [(t,u) for t,u in raw if b.time[301]<=t<b.time[310]]
    assert len(primary)==468+497+489
    earlier = [(t,u) for t,u in raw if t<b.time[291]]
    later = [(t,u) for t,u in raw if t>=b.time[320]]
    report("199c-focus",b,primary)
    report("199c-before",b,earlier)
    report("199c-after",b,later)
    report("199c-pooled",b,earlier+primary+later)
    report("199b",tags[B],series(B))
    for i in range(301,310):
        report("omit-"+str(i),b,[(t,u) for t,u in primary if not b.time[i]<=t<b.time[i+1]])
    print("all sorted-prefix constructions passed")


if __name__=="__main__":
    main(*sys.argv[1:])
