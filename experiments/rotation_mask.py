"""Check the contribution of duplicate-flagged cues to #465's rotation null."""
from bisect import bisect_left
from collections import Counter
from hashlib import sha256
from math import exp,log1p
from pathlib import Path
from statistics import median
import sys

import numpy as np


PINS = {
    "own_cycle.py":"d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47",
    "own-cycle.sha256":"7b07bddcec0cfb7e74529e5b94ae4e814f022725503e0b8a3ee8a38aa284a4c4",
}


class Grid:
    """Exact integer-time interval counters and full 3-column ridge Cox fits."""
    def __init__(self,oc,iv,rs,D):
        self.oc = oc
        self.times = {}
        self.n = 0
        self.start = []
        self.hit = []
        for i,R,t in rs:
            self.start.append(self.n)
            self.hit.append(self.n+R.index(i))
            for j in R:
                assert iv[j]["tag"]==iv[i]["tag"]
                self.times.setdefault(iv[j]["tag"],[]).append((iv[j]["E"]+t,self.n))
                self.n += 1
        self.order = []
        self.blocks = []
        for tag,block in self.times.items():
            ts,ix = zip(*sorted(block))
            self.blocks.append((tag,ts))
            self.order.extend(ix)
        self.place = np.argsort(self.order)
        self.start = np.asarray(self.start)
        self.hit = np.asarray(self.hit)
        self.sizes = np.diff(np.r_[self.start,self.n])
        self.w = np.array([x[2] for _,X,_ in D for x in X])
        assert len(self.w)==self.n
        self.logs = np.array([log1p(i) for i in range(20000)])
        assert oc.FULL==(0,1,2) and oc.LAM==1.0

    def cues(self,ends):
        blocks = []
        for tag,ts in self.blocks:
            delta = np.zeros((2,len(ts)+1),dtype=np.int64)
            for end in ends[tag]:
                i = bisect_left(ts,end)
                m = bisect_left(ts,end+self.oc.CUE)
                j = bisect_left(ts,end+self.oc.HORIZON)
                delta[0,i] += 1
                delta[0,m] -= 1
                delta[1,m] += 1
                delta[1,j] -= 1
            blocks.append(np.cumsum(delta[:,:-1],axis=1))
        return np.hstack(blocks)[:,self.place]

    def matrix(self,counts):
        assert counts.min()>=0
        return np.column_stack([counts[0]>0,self.logs[counts[1]],self.w])

    def fit(self,X):
        b = np.zeros(3)
        event = X[self.hit].sum(axis=0)
        for step in range(100):
            score = X@b
            weights = np.exp(score-np.repeat(np.maximum.reduceat(score,self.start),self.sizes))
            weights /= np.repeat(np.add.reduceat(weights,self.start),self.sizes)
            wx = X*weights[:,None]
            mu = np.add.reduceat(wx,self.start,axis=0)
            g = event-mu.sum(axis=0)-b
            H = np.eye(3)+X.T@wx-mu.T@mu
            change = np.linalg.solve(H,g)
            b += change
            if max(abs(change))<1e-10:
                return b
        raise ArithmeticError("fit did not converge")

    def verify(self,X,D,b):
        assert np.array_equal(X,np.array([x for _,rows,_ in D for x in rows]))
        assert np.array_equal(X[self.hit],np.array([rows[k] for _,rows,k in D]))
        assert np.max(abs(b-self.oc.fit(D,self.oc.FULL)))<1e-8


def run(source,data):
    for name,d in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import own_cycle as oc
    records = oc.load(data,oc.manifest())
    dates = oc.tag_dates(records)
    flagged = oc.flag_duplicates(records,dates)
    iv,why,ctx = oc.build(records,dates,flagged)
    rs = oc.risk_sets(iv)
    assert (len(iv),len(rs),len(flagged),why["duplicate flag"])==(996,959,457,372)
    rows = {r["line"]:r for r in records}
    other = {t:{r["line"]:r["end"] for r in c["group"] if r["focal"]==0 and r["complete"]}
             for t,c in ctx.items()}
    own = {t:sorted(r["end"] for r in c["group"] if r["focal"]==1 and r["complete"]
                    and r["line"] not in flagged) for t,c in ctx.items()}
    full = {t:sorted(g.values()) for t,g in other.items()}
    assert all(v==oc.ends_index(ctx[t]["group"]) for t,v in full.items())
    clean = {t:sorted(e for k,e in g.items() if k not in flagged) for t,g in other.items()}
    fixed = {t:sorted(e for k,e in g.items() if k in flagged) for t,g in other.items()}
    active = {iv[i]["tag"] for i,R,t in rs}
    print("sources",sum(map(len,full.values())),sum(map(len,fixed.values())),
          sum(len(fixed[t]) for t in active),{t:len(v) for t,v in fixed.items() if v})
    for v in iv:
        assert not any(r["line"] in flagged and r["start"]<=v["E"]+v["L"]
                       and oc.reach(r)>=v["E"]-oc.HORIZON for r in ctx[v["tag"]]["group"])
    D = oc.design(iv,rs,full,own)
    bare = oc.design(iv,rs,clean,own)
    print("observed_equal",bare==D)
    assert bare==D
    grid = Grid(oc,iv,rs,D)
    base = grid.cues(full)
    zeros = grid.cues(fixed)
    assert not zeros.any() and np.array_equal(base,grid.cues(clean))
    X = grid.matrix(base)
    grid.verify(X,D,grid.fit(X))
    beta = oc.fit(D,oc.FULL)[0]
    gain,per = oc.heldout(D)
    largest = Counter(d for d,_,_ in D).most_common(1)[0][0]
    without = oc.fit([e for e in D if e[0]!=largest],oc.FULL)[0]
    se,_ = oc.jackknife(D)
    low = exp(beta-1.96*se)
    O = oc.observed(D)
    print("observed",len(D),grid.n,O,oc.e_own(D),exp(beta),gain,largest,without,low,flush=True)
    assert O==135 and round(oc.e_own(D),2)==157.54 and round(exp(beta),3)==.781
    assert round(gain,6)==.001436
    limits = {}
    for t,c in ctx.items():
        for a,b,members in c["clusters"]:
            for r in members:
                if r["line"] in other[t]:
                    limits[r["line"]] = (a,b)
    results = {k:[] for k in ("original","mask","wrapped_mask")}
    changes = Counter()
    shifts = oc.rotation_shifts(ctx,499)
    for z,rot in enumerate(shifts):
        old,masked,wrap,removed = {},{},{},{}
        for t,v in rot.items():
            assert v.keys()==other[t].keys()
            old[t] = sorted(v.values())
            masked[t] = sorted(e for k,e in v.items() if k not in flagged)
            removed[t] = sorted(e for k,e in v.items() if k in flagged)
            wrap[t] = []
            for k,e in v.items():
                if k in flagged:
                    continue
                a,b = limits[k]
                L = b-a
                assert L>0 and a<=e<2*b-a
                x = a+(e-a)%L
                offset = (e-rows[k]["end"])%L
                assert x==a+(rows[k]["end"]-a+offset)%L==e-L*int(e>=b)
                wrap[t].append(x)
            wrap[t].sort()
        counts = grid.cues(masked)
        extra = grid.cues(removed)
        before = counts+extra
        after = grid.cues(wrap)
        lost = (before[0]>0)&(counts[0]==0)
        activity = extra[1]>0
        changes.update(draws=1,cue=int(lost.sum()),activity=int(activity.sum()),
                       events=int(lost[grid.hit].sum()),event_draws=int(lost[grid.hit].any()),
                       cue_draws=int(lost.any()),activity_draws=int(activity.any()),
                       design_draws=int(lost.any() or activity.any()))
        previous = None
        for kind,entry,clock in [("original",before,old),("mask",counts,masked),
                                 ("wrapped_mask",after,wrap)]:
            X = grid.matrix(entry)
            if previous is None or not np.array_equal(previous,X):
                b = grid.fit(X)
            previous = X
            if z in [0,249,498]:
                check = oc.design(iv,rs,clock,own)
                grid.verify(X,check,b)
                if kind=="mask":
                    held = {t:sorted(masked[t]+fixed[t]) for t in masked}
                    assert check==oc.design(iv,rs,held,own)
            results[kind].append((b[0],int(X[grid.hit,0].sum())))
        if (z+1)%100==0:
            print("progress",z+1,flush=True)
    print("changed",dict(changes))
    for key,values in results.items():
        bs,ns = zip(*values)
        assert len(bs)==499
        E = sum(ns)/499
        p = (1+sum(b<=beta for b in bs))/500
        q = (1+sum(b>=beta for b in bs))/500
        verdict = oc.verdict(len(D),O,O/E,beta,p,q,gain,per,without,low)
        print("result",key,E,median(bs),min(bs),p,q,verdict,flush=True)
        if key=="original":
            assert round(E,2)==293.02 and round(median(bs),3)==.077 and p==.002
    assert sum(x[1]-y[1] for x,y in zip(results["original"],results["mask"]))==changes["events"]


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
