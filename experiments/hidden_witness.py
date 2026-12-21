"""Diagnose hidden-listener reversals in #1056 without new fitted cutoffs."""
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hidden_listeners import load,deficit

EXPECTED = {"outside":-1.1856770550176285,"cue":1.2840649936005972,"censor":-1.7280137944843827}


def frontier(keys,points,cost):
    # Each cell holds (minimum exact deficit, choice vector) at exactly this cost.
    prev = {0:(Fraction(),())}
    for k in keys:
        cur = {}
        for used,(total,order) in prev.items():
            for n,(d,events) in points[k].items():
                i = used+cost(k,n)
                pair = total+d,order+(n,)
                if i not in cur or cur[i]>pair:
                    cur[i] = pair
        prev = cur
    return prev


def check(keys,points,cost):
    sample = sorted(keys,key=lambda k:len(points[k]))[:5]
    exact = {}
    for seq in product(*(points[k] for k in sample)):
        v = dict(zip(sample,seq,strict=True))
        i = sum(cost(k,n) for k,n in v.items())
        val = (sum(points[k][n][0] for k,n in v.items()),seq)
        exact[i] = min(exact.get(i,val),val)
    assert exact==frontier(sample,points,cost)


def coverage(study,v,mode,name,points):
    study.report(v,mode,name,points)
    oc = study.oc
    D,iv,ctx,own = study.design(v,mode,details=True)
    rs = oc.risk_sets(iv)
    total = 0
    shifts = list(oc.rotation_shifts(ctx,oc.ROTATIONS))
    assert len(shifts)==499
    for j,rot in enumerate(shifts):
        ends = {k:sorted(x.values()) for k,x in rot.items()}
        hits = sum(any(0<=iv[i]["E"]+t-e<oc.CUE for e in ends[iv[i]["tag"]]) for i,R,t in rs)
        if j in (0,249,498):
            assert hits==oc.observed(oc.design(iv,rs,ends,own))
        total += hits
    print("volume",mode,name,len(D),total,total/499,len(D)>=100 and total>=30*499,flush=True)


def run(*paths):
    s = load(*paths)
    counts = {k:len(s.own[k]) for k in s.tags}
    def weak(k,n):
        return int(n>0)*sum(z<8 for z in (n,counts[k]-n))
    def splits(k,n):
        return int(n>0)
    def save(k,n):
        return s.pair_count(k,0)-s.pair_count(k,n)
    for mode in ("outside","cue","censor"):
        points = {}
        for k in s.tags:
            points[k] = {}
            for n in [0]+s.cuts(k,4):
                D = s.design({k:n},mode)
                points[k][n] = deficit(D),len(D)
        for name,cost in [("parents",splits),("weak",weak)]:
            check(s.tags,points,cost)
            cells = frontier(s.tags,points,cost)
            minimum = min((d,k,seq) for k,(d,seq) in cells.items())
            assert abs(float(minimum[0])-EXPECTED[mode])<1e-10
            candidates = sorted(i for i,(d,seq) in cells.items() if d<=0)
            print("curve",mode,name,[(i,round(float(cells[i][0]),5)) for i in sorted(cells)])
            if candidates:
                i = candidates[0]
                v = dict(zip(s.tags,cells[i][1],strict=True))
                print("first",mode,name,i,float(cells[i-1][0]),float(cells[i][0]),
                      sum(splits(k,n) for k,n in v.items()),sum(weak(k,n) for k,n in v.items()))
                coverage(s,v,mode,name,points)
            else:
                print("first",mode,name,"none")
        root = {k:min(opts,key=lambda n:opts[n][0]) for k,opts in points.items()}
        coverage(s,root,mode,"unrestricted",points)
        for label in ("improve","clear"):
            allowed = {k:[n for n in points[k] if not n or
                         (save(k,n)>0 and (label=="improve" or s.pair_count(k,n)==0))]
                       for k in s.tags}
            print("family",mode,label,prod(map(len,allowed.values())),sum(len(a)>1 for a in allowed.values()))
            for f in (min,max):
                choice = {k:f(a,key=lambda n:points[k][n][0]) for k,a in allowed.items()}
                s.report(choice,mode,label+"-"+f.__name__,points)
            if label=="improve":
                best = {k:max(a,key=lambda n:(save(k,n),s.gap(k,n) if n else 0,
                        -abs(counts[k]-2*n),-n)) for k,a in allowed.items()}
                s.report(best,mode,"most-pairs",points)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
