"""P3.4. Bound every two-bit rule from the strict published aggregate margins."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

PIN = "a0cda517187d6ad87b89ce1a98049c52b58abf7162bf853a04dbf210a7306af5"
BUDGET, GOAL = 40, 1000


def dot(v,p):
    return sum(a*b for a,b in zip(v,p))


def tally(n,o,m,j):
    v = n-o-m+j,m-j,o-j,j
    assert min(v)>=0 and sum(v)==n and v[2]+v[3]==o and v[1]+v[3]==m
    return v


def possibilities(r):
    n,o,m = (r[k] for k in ("each","old_fp","fp"))
    return [tally(n,o,m,j) for j in range(max(0,o+m-n),min(o,m)+1)]


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def target(r):
    v = tally(r["each"],r["old_tp"],r["tp"],r["old_tp"]-r["lost"])
    assert v[1]==r["gained"] and v[2]==r["lost"]
    return v


def check(block,each):
    w,s,t = (block[k] for k in ("weak","strong","total"))
    assert w["each"]==s["each"]==each and t["each"]==2*each
    for key in ("each","old_fp","fp","old_tp","tp","gained","lost"):
        assert w[key]+s[key]==t[key]
    assert add(target(w),target(s))==target(t)
    return w,s,t


def vertex(cost,hits,budget,goal):
    """Enumerate vertices and cuts of all line segments. Coordinates (cost, hits)."""
    pts = set((dot(cost,p),dot(hits,p)) for p in product((0,1), repeat=4))
    deterministic = max(y for x,y in pts if x<=budget)
    ceiling = F(deterministic)
    floor_cost = min(F(x) for x,y in pts if y>=goal)
    for (x,y),(u,v) in combinations(pts,2):
        if min(x,u)<budget<max(x,u):
            ceiling = max(ceiling,y+F((v-y)*(budget-x),u-x))
        if min(y,v)<goal<max(y,v):
            floor_cost = min(floor_cost,x+F((u-x)*(goal-y),v-y))
    return deterministic,ceiling,floor_cost


def fractional(cost,hits,budget,goal):
    """Optimize directly, filling all zero-cost hits before finite ratios."""
    cells = sorted([j for j in range(4) if hits[j]],key=lambda j:F(cost[j],hits[j]))
    p = [F(0)]*4
    q = [F(0)]*4
    for j in cells:
        p[j] = min(F(1),F(budget-dot(cost,p),cost[j])) if cost[j] else F(1)
        q[j] = min(F(1),F(goal-dot(hits,q),hits[j]))
    assert dot(cost,p)<=budget and dot(hits,q)==goal
    return dot(hits,p),dot(cost,q),p


def solve(cost,hits,budget=BUDGET,goal=GOAL):
    d,h,f = vertex(cost,hits,budget,goal)
    hh,ff,p = fractional(cost,hits,budget,goal)
    assert (h,f)==(hh,ff) and d<=h
    return d,h,f,p


def unit():
    assert tally(10,4,4,4)==(6,0,0,4)
    assert tally(10,4,4,0)==(2,4,4,0)
    assert possibilities(dict(each=10,old_fp=9,fp=9))==[(0,1,1,8),(1,0,0,9)]
    assert solve((0,2,3,4),(5,2,1,0),1,6)[:3]==(5,6,1)
    for c in product(range(3),repeat=4):
        for t in [(2,0,0,1),(1,2,4,1),(1,1,1,1)]:
            solve(c,t,1,2)
    print("Overlap endpoints, free hits and 243 toy optimizations passed.")


def audit(name,record):
    print(name)
    w,s,t = check(record["add"],2500)
    assert not t["lost"] and t["gained"]==t["tp"]-t["old_tp"]
    print("addition: background old / extra / total of",t["each"],
          t["old_fp"],t["fp"]-t["old_fp"],t["fp"])
    print("  targets recovered / initial misses / weak recovered",t["gained"],
          t["each"]-t["old_tp"],w["gained"])
    w,s,t = check(record["strict"],2000)
    h = target(w)
    tables = sorted({add(a,b) for a,b in product(possibilities(w),possibilities(s))},
                    key=lambda b:b[3])
    assert all(sum(b)==4000 for b in tables) and sum(h)==2000
    print("strict O M, targets 00/01/10/11",*h)
    print("  backgrounds old",t["old_fp"],"M",t["fp"],
          "overlap",tables[0][3],"to",tables[-1][3],"distinct",len(tables))
    print("  intersection, optimal deterministic hits, expected hits, minimum expected cost for 1000")
    values = []
    for b in tables:
        result = solve(b,h)
        values.append(result)
        print(" ",b[3],*result[:3])
    det = [row[0] for row in values]
    randomized = [row[1] for row in values]
    floor = [row[2] for row in values]
    print("  deterministic range",min(det),max(det))
    print("  expected hits range %.6f to %.6f"%(min(randomized),max(randomized)))
    print("  min cost range %.6f to %.6f"%(min(floor),max(floor)))
    i = randomized.index(max(randomized))
    p = values[i][3]
    print("  optimistic witness backgrounds",*tables[i],"p",*p)
    print("  cost and hits",dot(tables[i],p),dot(h,p))
    print("  two-bit possible",max(randomized)>=GOAL)
    # A completion that hides the split sets S=X=O. A different completion
    # assigns old alarms to S alone on targets, X alone on backgrounds.
    # It leaves every (O,M) cell intact, independently of the overlap.
    def divide(v,target_side):
        return {(o if target_side else 0,0 if target_side else o,m):v[2*o+m]
                for o,m in product((0,1),repeat=2)}
    def new_rule(v,target_side):
        parts = divide(v,target_side)
        restored = [0]*4
        alerts = 0
        for (sx,xx,m),n in parts.items():
            restored[2*(sx|xx)+m] += n
            alerts += (sx|m)*n
        assert v==tuple(restored)
        return alerts
    split_hits = new_rule(h,True)
    assert split_hits==w["old_tp"]+w["gained"]
    costs = set(new_rule(b,False) for b in tables)
    assert costs=={t["fp"]}
    print("  possible split, S or M: weak hits",split_hits,"false",min(costs),
          "passes",split_hits>=GOAL and min(costs)<=BUDGET)


if __name__=="__main__":
    raw = Path(sys.argv[1]).read_bytes()
    assert sha256(raw).hexdigest()==PIN
    counts = json.loads(raw)
    unit()
    for panel in ("N","V"):
        audit(panel,counts[panel])
