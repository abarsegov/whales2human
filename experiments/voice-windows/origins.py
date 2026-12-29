"""All placements are described by closed intervals of possible window starts."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import ceil, floor
from pathlib import Path
import sys

from oracle import oracle
from reference import inputs, checked, tags, alike, apart, zero


def hulls(s, bearing):
    # Four distinct calls, two alike edges and all four cross edges.
    sets = set()
    twins = [(i,j) for i,j in combinations(s.calls,2)
             if alike(i,j) and max(i.tail,j.tail)-min(i.start,j.start)<=60]
    for p,q in combinations(twins,2):
        if len({c.uid for c in p+q})<4:
            continue
        left = min(c.start for c in p+q)
        right = max(c.tail for c in p+q)
        if right-left<=60 and all(apart(i,j,bearing) for i in p for j in q):
            sets.add((left,right))
    return sets


def union(seq):
    result = []
    for l,r in sorted(seq):
        if l>r:
            continue
        if result and l<=result[-1][1]:
            result[-1] = (result[-1][0],max(r,result[-1][1]))
        else:
            result.append((l,r))
    return result


def support(s,spans,w,bearing):
    if s.bounds is not None:
        low, high = s.bounds[0], s.bounds[1]-w
        if low>high:
            return []
        feasible = union((max(low,end-w),min(high,start)) for start,end in spans)
        limits = low,high
    else:
        feasible = union((end-w,start) for start,end in spans)
        limits = None
    items = {c.uid:c for c in s.calls}
    assert len(items)==len(s.calls)
    second = oracle([(c.uid,c.start,c.tail) for c in s.calls],w,
                    lambda a,b: alike(items[a],items[b]),
                    lambda a,b: apart(items[a],items[b],bearing),limits)
    assert feasible==second
    return [(a-s.origin,b-s.origin) for a,b in feasible]


def packing(parts,w):
    # Earliest feasible finish leaves the largest remaining choice of starts.
    def greedy(it):
        n = 0
        after = None
        for lo,hi in it:
            first = lo if after is None else max(lo,after)
            if first<=hi:
                more = 1+(hi-first)//w
                after = first+more*w
                n += more
        return n
    result = greedy(parts)
    assert result==greedy([(-b,-a) for a,b in reversed(parts)])
    return result


def phase(w,ranges):
    # A window on a grid shifted by p can start at p + k*w for integral k.
    # Between successive endpoints modulo w the count is constant.
    def number(p):
        n = Counter()
        for day,l,r in ranges:
            count = floor((r-p)/w)-ceil((l-p)/w)+1
            if count:
                n[day] += count
        return n
    cuts = sorted({F(0),w}|{x%w for day,l,r in ranges for x in (l,r)})
    points = Counter(sum(number(p).values()) for p in cuts[:-1])
    lengths, days = Counter(), Counter()
    for l,r in zip(cuts,cuts[1:]):
        res = number((l+r)/2)
        lengths[sum(res.values())] += r-l
        for day in res:
            days[day] += r-l
    assert sum(lengths.values())==w
    assert sum(k*v for k,v in lengths.items())==sum(r-l for day,l,r in ranges)
    return number(0),lengths,points,days


def analyze(name,streams,primary=False,bearing=1.5):
    entries = [(s,hulls(s,bearing)) for s in streams]
    print(name, "streams",len(streams),"calls",sum(len(s.calls) for s in streams))
    if primary:
        for day in sorted({s.day for s,h in entries}):
            minwidth = min((r-l for s,h in entries if s.day==day for l,r in h),default=None)
            # Each S08 event plus tail already lies in the same file and leg.
            if minwidth is not None:
                assert any(support(s,h,minwidth,bearing) for s,h in entries if s.day==day)
            print("  shortest",day, str(minwidth)+" s" if minwidth is not None else "none through 60 s",
                  "" if minwidth is None else "%.6f"%float(minwidth))
    results = {}
    for width in ([30,60] if primary else [30]):
        w = F(width)
        ranges,capacity = [],Counter()
        for s,h in entries:
            parts = support(s,h,w,bearing)
            if parts:
                ranges.extend((s.day,a,b) for a,b in parts)
                capacity[s.day]+=packing(parts,w)
        atzero,masses,points,days = phase(w,ranges)
        if primary:
            assert dict(atzero)==zero(streams,width)[2]
        assert max(max(masses),max(points))<=sum(capacity.values())
        print("  width",width,"fixed",dict(sorted(atzero.items())),
              "free pack",dict(sorted(capacity.items())))
        print("  % of phases by window count",[(k,round(float(100*v/w),6)) for k,v in sorted(masses.items())])
        print("  endpoint offsets by count",sorted(points.items()))
        print("  % phases with date",[(d,round(float(100*days[d]/w),6)) for d in sorted(capacity)])
        results[width] = set(capacity)
    return results


def toys():
    assert union([(F(2),F(3)),(F(1),F(2)),(F(5),F(5))])==[(1,3),(5,5)]
    assert packing([(F(1),F(3)),(F(5),F(5))],F(2))==3
    a,b,c,d = phase(F(3),[("a",F(-1),F(0)),("b",F(0),F(0))])
    assert a=={"a":1,"b":1} and b=={1:1,0:2} and c=={1:1,2:1} and d=={"a":1}
    a,b,c,d = phase(F(2),[("a",F(0),F(5))])
    assert a=={"a":3} and b=={2:1,3:1} and c=={3:2} and d=={"a":2}
    print("Exact phase, endpoint and scheduling checks pass.")


if __name__=="__main__":
    toys()
    data = inputs(*map(Path,sys.argv[1:3]))
    t,h = checked(data)
    if "--challenge" in sys.argv:
        analyze("other receiver",tags(data,"other"))
        analyze("excluded suspect views",tags(data,"screen"))
        analyze("S08 at least four degrees",h,bearing=4.)
    else:
        x = analyze("S19A",t,True)
        y = analyze("S08",h,True)
        for w in (30,60):
            union_days = x[w]|y[w]
            print("width",w,"date ceiling",len(union_days),"optimistic sign floor",
                  min(1.,2/2**len(union_days)) if union_days else "undefined")
        print("two-date prediction", "holds" if x[30]|y[30]=={"2015-03-31","2015-04-01"} else "fails")
