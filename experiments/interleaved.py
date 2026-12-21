"""Force two candidate listeners to resolve as many overlapping calls as possible."""
from bisect import bisect_right
from copy import copy
from fractions import Fraction
from itertools import combinations,product
from math import comb,prod
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hidden_listeners import deficit,load,overlaps


def internal(edges,left):
    return sum((x in left)==(y in left) for x,y in edges)


class Space:
    """A global group swap is immaterial. Pin the first incident line to the left."""
    def __init__(self,pulse,edges,floor):
        self.keys = sorted(pulse)
        self.edges = edges
        self.n = len(pulse)
        self.best = len(edges)
        self.size = 1
        self.left = ()
        self.floor = floor
        self.anchor = None
        if not edges or self.n<2*floor:
            return
        incident = sorted({x for e in edges for x in e})
        free = self.free = sorted(set(self.keys)-set(incident))
        self.anchor = incident[0]
        if len(incident)>22:
            raise ValueError("large incident graph")
        # Integers on a common binary scale preserve sum-of-squares comparisons.
        ratios = {i:float(v).as_integer_ratio() for i,v in pulse.items()}
        unit = max(d for n,d in ratios.values())
        x = self.x = {i:n*(unit//d) for i,(n,d) in ratios.items()}
        self.total = sum(x.values())
        ordered = [sorted(free,key=lambda i:(sign*x[i],i)) for sign in (1,-1)]
        options = []
        for mask in product((0,1),repeat=len(incident)-1):
            fixed = (incident[0],)+tuple(i for i,b in zip(incident[1:],mask) if b)
            cost = internal(edges,set(fixed))
            if cost>self.best:
                continue
            for q in range(max(0,floor-len(fixed)),min(len(free),self.n-floor-len(fixed))+1):
                if cost<self.best:
                    self.best = cost
                    options.clear()
                options.append((fixed,q))
        if self.best==len(edges):
            return
        self.options,self.cum = options,[]
        self.size = 0
        best = None
        for fixed,q in options:
            self.size += comb(len(free),q)
            self.cum.append(self.size)
            # With child sizes fixed, explained SS is convex in the left sum.
            for order in ordered:
                left = tuple(sorted(fixed+tuple(order[:q])))
                best = min(best,self.key(left)) if best is not None else self.key(left)
        self.left = best[1]
        assert internal(edges,set(self.left))==self.best

    def key(self,left):
        u = sum(self.x[i] for i in left)
        explained = Fraction(u*u,len(left))+Fraction((self.total-u)**2,self.n-len(left))
        return -explained,left

    def sample(self,rng):
        if not self.left:
            return ()
        fixed,q = self.options[bisect_right(self.cum,rng.randrange(self.size))]
        left = tuple(sorted(fixed+tuple(rng.sample(self.free,q))))
        assert internal(self.edges,set(left))==self.best
        return left

    def brute(self):
        if self.anchor is None:
            assert not self.left
            return
        want,number,best = len(self.edges),0,None
        for n in range(self.floor,self.n-self.floor+1):
            for left in combinations(self.keys,n):
                if self.anchor not in left:
                    continue
                cost = internal(self.edges,set(left))
                if cost<want:
                    want,number,best = cost,0,None
                if cost==want:
                    # Direct within-child deviations, independent of the convexity shortcut.
                    sse = Fraction()
                    for g in (left,set(self.keys)-set(left)):
                        avg = Fraction(sum(self.x[i] for i in g),len(g))
                        sse += sum((self.x[i]-avg)**2 for i in g)
                    best = min(best,(sse,left)) if best is not None else (sse,left)
                    number += 1
        assert self.best==want
        if want<len(self.edges):
            assert (self.size,self.left)==(number,best[1])
        else:
            assert self.left==()


def examples():
    pulse = dict(enumerate([1,1,2,3,4,2,3,2]))
    for pairs in [[(0,1),(1,2),(0,2)],[(1,2),(2,3),(3,4)],[(2,3),(4,5)]]:
        for floor in (2,4):
            test = Space(pulse,pairs,floor)
            test.brute()
    print("synthetic passed",flush=True)


def arrange(s,choices):
    # Put the chosen lines first, then reuse the original split/timeline builder.
    t = copy(s)
    t.own = dict(s.own)
    counts = {}
    for k,left in choices.items():
        rows = s.own[k]
        assert set(left)<={r["line"] for r in rows}
        t.own[k] = sorted(rows,key=lambda r:r["line"] not in left)
        counts[k] = len(left)
    return t,counts


def evaluate(s,selected,mode,name,points):
    t,cuts = arrange(s,selected)
    D,iv,ctx,own = t.design(cuts,mode,details=True)
    d = deficit(D)
    assert d==sum(points[k][a] for k,a in selected.items())
    oc = t.oc
    risk = oc.risk_sets(iv)
    hits = 0
    moves = list(oc.rotation_shifts(ctx,oc.ROTATIONS))
    for j,rot in enumerate(moves):
        ends = {k:sorted(m.values()) for k,m in rot.items()}
        h = sum(any(0<=iv[i]["E"]+e-x<oc.CUE for x in ends[iv[i]["tag"]]) for i,R,e in risk)
        if j in [0,498]:
            assert h==oc.observed(oc.design(iv,risk,ends,own))
        hits += h
    rot = hits/len(moves)
    assert len(moves)==499
    pairs = sum(t.pair_count(k,n) for k,n in cuts.items())
    h = np.exp(oc.fit(D,oc.FULL)[0])
    print("result",name,mode,len(D),oc.observed(D),oc.e_own(D),float(d),h,pairs,rot,
          len(D)>=100 and rot>=30,flush=True)
    print("choices",name,mode,{k:a for k,a in selected.items() if a})
    return d


def study(s,floor):
    rng = Random(10561221+floor)
    spaces,coherent = {},{}
    interleaved,verified = 0,0
    for k in s.tags:
        g = s.own[k]
        pulse = {r["line"]:s.ipi[r["line"]] for r in g}
        edges = [(a["line"],b["line"]) for a,b in combinations(g,2) if overlaps([a,b])]
        opt = spaces[k] = Space(pulse,edges,floor)
        if len(g)<=max(12,2*floor) and opt.anchor is not None:
            opt.brute()
            verified += 1
        left = coherent[k] = opt.left
        mixed = False
        if left:
            x = [pulse[i] for i in left]
            y = [pulse[i] for i in set(pulse)-set(left)]
            mixed = max(min(x),min(y))<min(max(x),max(y))
            interleaved += mixed
        print("parent",floor,k,len(g),len(edges),opt.best,opt.size,len(left),mixed)
    before = sum(len(v.edges) for v in spaces.values())
    after = sum(v.best for v in spaces.values())
    assert before==31 and verified>0
    print("space",floor,prod(v.size for v in spaces.values()),sum(bool(a) for a in coherent.values()),
          interleaved,before,after,"brute",verified,flush=True)
    draws = [{k:spaces[k].sample(rng) for k in s.tags} for _ in range(499)]
    for mode in ("outside","cue","censor"):
        points = {}
        for k in s.tags:
            one = points[k] = {}
            for a in sorted({(),coherent[k]}|{row[k] for row in draws}):
                tmp,cut = arrange(s,{k:a})
                assert tmp.pair_count(k,cut[k])==(spaces[k].best if a else len(spaces[k].edges))
                one[a] = deficit(tmp.design(cut,mode))
        values = [sum(points[k][a] for k,a in row.items()) for row in draws]
        for j in [0,249,498]:
            tmp,cut = arrange(s,draws[j])
            assert deficit(tmp.design(cut,mode))==values[j]
        score = evaluate(s,coherent,mode,"pulse"+str(floor),points)
        print("sample",floor,mode,np.percentile(list(map(float,values)),[2.5,50,97.5]),
              sum(v<=0 for v in values),sum(v<=score for v in values),len(values),flush=True)
        adverse = {k:min(p,key=lambda a:p[a]) for k,p in points.items()}
        example = evaluate(s,adverse,mode,"search"+str(floor),points)
        assert example<=min(values+[score])


def run(*paths):
    examples()
    s = load(*paths)
    n,O,E,h = s.report(s.parent,"outside","base")
    assert (n,O,round(E,5),round(h,6))==(188,20,32.36333,.447693)
    for floor in (4,8):
        study(s,floor)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
