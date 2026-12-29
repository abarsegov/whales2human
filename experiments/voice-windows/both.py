"""Same four linked calls on two receivers, separate elapsed times."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
import sys

from reference import S19A, REPAIRS, inputs, checked, tags, alike, apart
from origins import support, hulls, packing

W = F(30)
BREAK = {"sw091a":6432, "sw078c":16346}


def available(c,tag):
    lo,hi = c.tail-W, c.start
    if tag=="sw106a":
        hi = min(hi,30625-W)
    if tag in BREAK:
        cut = BREAK[tag]
        if c.tail<=cut:
            hi = min(hi,cut-W)
        elif c.start>=cut:
            lo = max(lo,cut)
        else:
            return None
    return (lo,hi) if lo<=hi else None


def on_grid(l,r):
    return ceil(l/W)<=floor(r/W)


def direct(calls,intervals):
    flags = [False]*3
    # Earliest start fixes a local list with a chance of fitting in W.
    ordered = sorted(calls,key=lambda i:calls[i].start)
    for idx,i in enumerate(ordered):
        after = [j for j in ordered[idx+1:] if calls[j].tail<=calls[i].start+W]
        for triple in combinations(after,3):
            ids = (i,*triple)
            a,b,c,d = (calls[j] for j in ids)
            if not any(alike(a,v) and alike(u,t)
                       and all(apart(k,l) for k in (a,v) for l in (u,t))
                       for v,u,t in ((b,c,d),(c,b,d),(d,b,c))):
                continue
            bounds = [(max(side[k][0] for k in ids),min(side[k][1] for k in ids))
                      for side in intervals]
            if all(l<=r for l,r in bounds):
                flags[0] = True
                flags[1] |= all(l<r for l,r in bounds)
                flags[2] |= all(on_grid(l,r) for l,r in bounds)
    return flags


def intersections(calls,intervals):
    # Positive common width iff all lower ends are strictly below
    # the minimum upper end. With closed endpoints allow equality.
    def sets(side,mode):
        candidates = {r for l,r in side.values()}
        if mode=="grid":
            candidates = {W*(r//W) for r in candidates}
        out = set()
        for p in candidates:
            ids = frozenset(k for k,(l,r) in side.items()
                            if (l<p if mode=="positive" else l<=p) and p<=r)
            if len(ids)>=4:
                out.add(ids)
        return out
    def works(ids):
        pairs = [(calls[i],calls[j]) for i,j in combinations(ids,2)
                 if alike(calls[i],calls[j])]
        return any(all(apart(x,y) for x in u for y in v) for u,v in combinations(pairs,2))
    return [any(works(a&b) for a,b in product(*(sets(side,mode) for side in intervals))
                if len(a&b)>=4) for mode in ("closed","positive","grid")]


def main(data):
    first,_ = checked(data)
    other = tags(data,"other")
    raw = dict(enumerate(data[S19A],2))
    lookup = {min(a,b):max(a,b) for r in data["coda-pairs.csv"] if r["table"]=="S19A"
              for a,b in [(int(r["line"]),int(r["other_line"]))]}
    flagged = {int(z["line"]) for z in data[REPAIRS]}
    assert len(first)==len(other)
    retained = Counter()
    capacity = {key:Counter() for key in ("flagged","off","late","combined")}
    dates = [set(),set(),set()]
    for left,right in zip(first,other):
        assert left.day==right.day and [c.uid for c in left.calls]==[c.uid for c in right.calls]
        sets = {k:set() for k in capacity}
        eligible = {}
        intervals = [{},{}]
        for x,y in zip(left.calls,right.calls):
            i = x.uid
            views = i,lookup[i]
            labels = [raw[k]["Tag"] for k in views]
            assert [F(raw[k]["TsTo"]) for k in views]==[x.start,y.start]
            reasons = set()
            if flagged.intersection(views):
                reasons.add("flagged")
            for c,tag in zip((x,y),labels):
                if tag=="sw106a" and c.tail>=30625:
                    reasons.add("off")
                if tag in BREAK and c.tail>=BREAK[tag]:
                    reasons.add("late")
            for key in capacity:
                if (not reasons if key=="combined" else key not in reasons):
                    sets[key].add(i)
            allowed = [available(c,tag) for c,tag in zip((x,y),labels)]
            if "flagged" not in reasons and all(allowed):
                eligible[i]=x
                for side,r in zip(intervals,allowed):
                    side[i]=r
        for key,ids in sets.items():
            sub = left._replace(calls=[c for c in left.calls if c.uid in ids])
            retained[key]+=len(ids)
            count = packing(support(sub,hulls(sub,1.5),W,1.5),W)
            if count:
                capacity[key][left.day]+=count
        flags = direct(eligible,intervals)
        assert flags==intersections(eligible,intervals)
        for yes,ds in zip(flags,dates):
            if yes:
                ds.add(left.day)
    assert retained["combined"]==113 and capacity["combined"]=={"2015-03-31":2}
    for key in capacity:
        print("remove",key,"calls left",retained[key],"free pack",sorted(capacity[key].items()))
    for label,ds in zip(("closed","positive","grid"),dates):
        print("same quartet",label,sorted(ds))
    print("two-date prediction","holds" if dates[1]=={"2015-03-31","2015-04-01"} else "fails")


if __name__=="__main__":
    main(inputs(*map(Path,sys.argv[1:])))
