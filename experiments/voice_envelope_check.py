"""A second upper bound for the pooled positive control. Standard library only."""
from bisect import bisect_left,bisect_right
from collections import defaultdict
import csv
from decimal import Decimal,getcontext,Inexact
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

GRID = 32
STEP = 48
PRECISION = 10**10
KEEP = {"106a","114b","119b","061b","078a","085a","090b"}


def read(path):
    assert sha256(path.read_bytes()).hexdigest()=="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    getcontext().prec = 60
    getcontext().traps[Inexact] = True
    devices = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()
    marks = defaultdict(lambda:defaultdict(list))
    with path.open("r",newline="",encoding="utf8") as f:
        for r in csv.DictReader(f):
            name = r["REC"]
            if name.split("_")[0][:-3] in {"sw"+d for d in devices}:
                t = Decimal(r["TsTo"])
                marks[name][r["Whale"]].append((t,t+Decimal(r["Duration"])))
    result = {}
    for name,groups in marks.items():
        active = [rows for rows in groups.values() if len(rows)>=5]
        if len(active)<2:
            continue
        events = sorted(x for section in active for x in section)
        if events[-1][0]-events[0][0]>=30:
            result[name] = events
    return result


def rectangles(limit):
    # At integer nodes j/48 tabulate the order-m cardinal B-spline B_m.
    # Numerator denominator for B_m is (m-1)! * 48**(m-1).
    den = 1
    old = [1]*STEP+[0]
    rect = {}
    for m in range(1,limit+1):
        if m>1:
            den *= STEP*(m-1)
            nn = m*STEP
            old = [j*a+(nn-j)*b for j,(a,b) in enumerate(
                zip(old+[0]*STEP,[0]*STEP+old,strict=True))]
            assert old==old[::-1]
        assert sum(old)==STEP*den
        mid = m*STEP//2
        if m>1:
            assert old[:mid+1]==sorted(old[:mid+1])
        # Symmetry, unimodality and the grid point at the mode ensure
        # that one endpoint attains the supremum on each bin.
        heights = [max(a,b) for a,b in zip(old,old[1:])]
        assert sum(heights)==STEP*den+(0 if m==1 else max(old))
        base = STEP*den
        rect[m] = [(x*PRECISION+base-1)//base for x in heights]
        assert PRECISION<=sum(rect[m])<=PRECISION*49//48+len(heights)
    return rect


def analyze(rows,rect):
    span = (rows[-1][0]-rows[0][0])*GRID
    top = len(rows)//5
    assert span>64*(top-1)+16
    gaps,edge = [],[]
    forced = near = 0
    for (s,e),(v,w) in combinations(rows,2):
        d = (v-s)*GRID
        gaps.append(d)
        edge.append(span-d)
        if d<16:
            near += 1
            forced += int(min(w,e)>v)
    gaps.sort()
    edge.sort()
    cover = []
    left = right = best = 0
    for i in range(64*(top-1)):
        straight = bisect_left(gaps,i+17)-bisect_right(gaps,i-16)
        while right<len(edge) and edge[right]<i+17:
            while edge[right]-edge[left]>=33:
                left += 1
            right += 1
            best = max(best,right-left)
        cover.append(straight+best)
    units = {}
    for m in range(1,top):
        units[m] = sum(c*p for c,p in zip(cover[16*m:64*m],rect[m],strict=True))
    upper = max(Fraction(sum((k-m)*units[m] for m in range(1,k)),k*(k-1)*PRECISION)
                for k in range(2,top+1))
    return len(rows),near,forced,upper


def report(name,results):
    n,observed,lower,upper = map(sum,zip(*results))
    print(name,"sections",len(results),"marks",n,"near",observed,"forced",lower,
          "upper",round(float(upper),7),"margin",round(float(lower-upper),7))
    return len(results),n,observed,lower


if __name__=="__main__":
    raw = read(Path(sys.argv[1]))
    # Digest of the sorted recording keys from the pinned upstream selector.
    assert sha256("\n".join(sorted(raw)).encode()).hexdigest()==(
        "863dd380c59a28a2cc706777aaa011ff711ec4644266b3a913c4ddaf25cd2923")
    rect = rectangles(max(map(len,raw.values()))//5-1)
    x = {rec:analyze(rows,rect) for rec,rows in raw.items()}
    assert report("all",list(x.values()))==(47,2307,453,441)
    for d in sorted({name[2:5] for name in x}):
        report("omit "+d,[v for name,v in x.items() if name[2:5]!=d])
    report("single tag",[v for name,v in x.items() if name[2:6] in KEEP])
