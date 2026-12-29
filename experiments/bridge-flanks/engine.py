"""Independent block partition DP. All time comparisons and score bounds are integral."""
from collections import Counter
from functools import lru_cache
from itertools import pairwise, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import MARCH, T, panels, windows

S = 10**10
INF = 10**17
FIVE = frozenset((2,8,18,20,24))
TEN = frozenset((2,5,8,9,11,13,18,20,21,24))
ALL = frozenset(range(1,33))


def encode(rows):
    ids = {v: i for i,v in enumerate(windows(rows),1)}
    blocks, links = [], []
    for tag, seq in rows:
        last = None
        for t, x in seq:
            if last is None or t-last > T:
                link = -1
                if last is not None and t-last <= 2*T:
                    link = ids[last,t] if tag == MARCH else 0
                links.append(link)
                blocks.append([])
            blocks[-1].append((tag,t,x))
            last = t
    return blocks,links


def stats(segment, links, checked):
    # Zero/one/mixed counts on optional edges. Long links inside this
    # segment are mandatory. Only crossed checks require two starts.
    c = Counter(x+y for block in segment for (_,_,x),(_,_,y) in pairwise(block))
    n = sum(map(len,segment))
    a = sum(x for block in segment for _,_,x in block)
    changes = c[1]
    lo = hi = used = doubles = 0
    for b, r, link in zip(segment,segment[1:],links):
        x,y = b[-1][-1], r[0][-1]
        changes += int(x != y)
        d = int(link in checked)
        doubles += d
        used += 1+d
        lo += (1+d)*min(x,y)
        hi += (1+d)*max(x,y)
    return (n,a,changes,c[0],c[2],c[1],used,lo,hi),doubles


def value(spec, k):
    n,a,s,z,o,m,need,lo,hi = spec
    q = k-need
    assert 0 <= q <= z+o+m
    left = a + lo + max(0,q-z-m)
    right = a + hi + min(q,o+m)
    ones = max(left,min(right,(n+k)//2))
    # Upper bound on H, within 1/S per final block.
    return s*S - (2*ones*(n+k-ones)*S)//(n+k), ones


def fixed_variants(spec, d):
    # Select which kinds of short edges get two calls. Like endpoints
    # enclosing any opposite add two switches. Mixed can stay monotone.
    n,a,s,z,o,m,need,lo,hi = spec
    assert need == 0
    for i in range(min(z,d)+1):
        for j in range(min(o,d-i)+1):
            h = d-i-j
            if h > m:
                continue
            for add in product(range(3), repeat=d):
                extra = 2*(sum(x != 0 for x in add[:i]) +
                           sum(x != 2 for x in add[i:i+j]))
                yield n,a,s+extra,z-i,o-j,m-h,2*d,sum(add),sum(add)


@lru_cache(maxsize=6000)
def curve(spec, d, fixed, limit):
    variants = set(fixed_variants(spec,d)) if fixed else {spec}
    start = 2*d if fixed else spec[6]
    end = min(limit,start+sum(spec[3:6])-(d if fixed else 0))
    if not variants or end < start:
        return 0,np.empty(0,dtype=np.int64)
    costs = [min(value(v,k)[0] for v in variants) for k in range(start,end+1)]
    return start,np.array(costs,dtype=np.int64)


def spans(blocks,links,end,checks,fixed,cap,limit):
    for i in range(end-1,-1,-1):
        if i < end-1 and (fixed or links[i+1] < 0):
            break
        spec,d = stats(blocks[i:end],links[i+1:end],checks)
        if d > cap:
            break
        for used in (range(cap+1) if fixed else [d]):
            start,arr = curve(spec,used,fixed,limit)
            if len(arr):
                yield i,used,start,arr,spec


def solve(data, checks, cap, limit, fixed=False):
    blocks,links = data
    best = np.full((len(blocks)+1,cap+1,limit+1),INF,dtype=np.int64)
    best[0,0,0] = 0
    for end in range(1,len(blocks)+1):
        for i,d,start,arr,_ in spans(blocks,links,end,checks,fixed,cap,limit):
            for j,v in enumerate(arr,start):
                view = best[end,d:,j:]
                np.minimum(view,best[i,:cap+1-d,:limit+1-j]+v,out=view)
        np.minimum(best[end],INF//2,out=best[end])
    # Unreachable states stay far above every valid solution.
    return best


def optimum(best,d,k):
    sub = best[-1,:d+1,:k+1]
    p,q = map(int,np.unravel_index(np.argmin(sub),sub.shape))
    return int(sub[p,q]),p,q


def trace(data,checks,best,d,k):
    blocks,links = data
    end = len(blocks)
    while end:
        for i,r,start,arr,spec in spans(blocks,links,end,checks,False,d,k):
            prev = best[i,d-r,k-start-len(arr)+1:k-start+1][::-1]
            ok = np.flatnonzero(prev + arr == best[end,d,k])
            if len(ok):
                cost = int(ok[0])+start
                yield blocks[i:end],links[i+1:end],spec,cost
                end,d,k = i,d-r,k-cost
                break
        else:
            raise AssertionError("no trace")
    assert (d,k) == (0,0)


def threshold(best,d):
    v = best[-1,:d+1].min(axis=0)
    k = int(np.flatnonzero(v<=0)[0])
    # Every cheaper candidate stays positive even after all floor errors.
    assert v[:k].min() > len(best)
    return k


def reference(data,j):
    fixed = solve(data,set(),0,350,True)
    k = threshold(fixed,0)
    assert k == [340,337,337][j]
    budget = 9*k//10
    vals = []
    for lost in [0]+sorted(TEN):
        checks = TEN-{lost} if lost else FIVE
        best = solve(data,checks,0,budget)
        v,_,q = optimum(best,0,budget)
        vals.append((v/S,lost,q))
    worst = min(vals[1:])
    print("panel",j,"fixed",k,"budget",budget,"five %.9f"%vals[0][0],
          "ten worst %.9f"%worst[0],"lost",worst[1])
    assert abs(vals[0][0]-(.864899153 if j else 1.049412419)) < 1e-6
    assert abs(worst[0]-(.410410894 if j else .516697576)) < 1e-6 and worst[1]==20


if __name__ == "__main__":
    for j,rows in enumerate(panels(sys.argv[1:])):
        reference(encode(rows),j)
