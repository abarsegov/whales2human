"""Build witnesses, then re-sort and rescore every actual augmented list."""
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import S, T, FIVE, TEN, ALL, encode, solve, threshold, optimum, trace, value
from roster import MARCH, panels, windows
from tiny import exact, pair


def build(segment, links, spec, k, checked):
    # Set the number of ones on mandatory edges first, reserving
    # enough capacity in optional short gaps. Recover an actual list.
    n,a,s,z,o,m,need,lo,hi = spec
    target = value(spec,k)[1]-a
    q = k - need
    mandatory = max(lo,target-min(o+m,q))
    assert mandatory <= hi
    free = mandatory-lo
    for b,r,link in zip(segment,segment[1:],links):
        tag,t,x = b[-1]
        tag2,u,y = r[0]
        assert tag == tag2
        tt = pair(t,u) if link in checked else [F(t+u,2)]
        p = len(tt)
        if x == y:
            roles = [x]*p
        else:
            count = min(p,free)
            free -= count
            roles = sorted([1]*count+[0]*(p-count),reverse=x>y)
        yield (tag,t,u),tuple(zip(tt,roles))
    assert free == 0
    left = [q-(target-mandatory),target-mandatory]
    assert min(left) >= 0
    optional = [(x!=y,tag,t,u,x,y) for b in segment
                for (tag,t,x),(_,u,y) in pairwise(b)]
    for mixed,tag,t,u,x,y in sorted(optional):
        role = (0 if left[0] else 1) if mixed else x
        if left[role]:
            left[role] -= 1
            yield (tag,t,u),((F(t+u,2),role),)
    assert left == [0,0]


def audit(panel, checked, additions, d, budget, dp):
    rank = {v:i for i,v in enumerate(windows(panel),1)}
    aug, doubles, margins = [],[],[]
    used = 0
    seen = set()
    for tag, block in panel:
        entries = list(block)
        for (t,x),(u,y) in pairwise(block):
            key = tag,t,u
            if key not in additions:
                continue
            assert key not in seen
            seen.add(key)
            new = additions[key]
            used += len(new)
            assert 1 <= len(new) <= 2 and all(v in (0,1) for _,v in new)
            points = [t]+[s for s,_ in new]+[u]
            assert all(0 < b-a <= T for a,b in pairwise(points))
            if u-t > T:
                assert u-t <= 2*T
                j = rank[t,u] if tag==MARCH else 0
                if j in checked:
                    assert len(new) == 2
                    assert all(s < u-T or s > t+T for s,_ in new)
                    margins.extend([u-T-new[0][0],new[1][0]-t-T])
                    doubles.append(j)
                else:
                    assert len(new) == 1
            else:
                assert len(new) == 1
            entries.extend(new)
        aug.append(sorted(entries))
    assert seen == set(additions) and len(doubles) == d and used <= budget
    for j,(t,u) in enumerate(windows(panel),1):
        if j in checked:
            assert all(not (u-T <= s <= t+T) for (tag,_,_),new in additions.items()
                       if tag==MARCH for s,_ in new)
    h = exact(aug)
    assert 0 <= F(dp,S)-h < F(216,S)
    return used,h,doubles,min(margins,default=0)


def check(panel,j):
    data = encode(panel)
    fixed = solve(data,set(),2,350,True)
    costs = [threshold(fixed,d) for d in range(3)]
    assert costs[0] == (337 if j else 340)
    print("panel",j,"fixed minima d=0,1,2",*costs)
    for d,k in enumerate(costs[1:],1):
        v0 = optimum(fixed,d,k-1)[0]/S
        v1 = optimum(fixed,d,k)[0]/S
        print("  d",d,"fixed H before / at %.7f %.7f"%(v0,v1))
    for checks in [ALL,FIVE,TEN]:
        best = solve(data,checks,2,max(9*k//10 for k in costs))
        for d in (1,2):
            budget = 9*costs[d]//10
            score,r,k = optimum(best,d,budget)
            path = list(trace(data,checks,best,r,k))
            items = [p for seg,links,spec,q in path for p in build(seg,links,spec,q,checks)]
            adds = dict(items)
            assert len(adds) == len(items)
            used,h,who,margin = audit(panel,checks,adds,r,budget,score)
            assert used == k
            print(" ",len(checks),"checks, d",d,"cost",used,"of",budget,
                  "H %.9f"%float(h),"doubled",",".join(map(str,who)) or "none",
                  "min clearance s",("%.8f"%float(margin/1_000_000)) if who else "-",
                  "witness" if h<=0 else "no witness in restricted search")


if __name__ == "__main__":
    for j,panel in enumerate(panels(sys.argv[1:])):
        check(panel,j)
