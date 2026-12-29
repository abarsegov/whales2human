"""RNG29-02. Feasible distance changes with fixed directions and depths."""
from collections import Counter
from math import cos, radians, sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cohort import EPS, validated

LIMIT = 0.05
MARGIN = 1e-6


def horizontal(center, point, factor):
    c, a, _ = center
    r, b, _ = point
    r *= factor
    return (r-c)**2 + 2*r*c*(1-cos(radians(a-b)))


def squared(center, point, factor):
    return horizontal(center,point,factor) + (center[2]-point[2])**2


def options(center, point, f):
    # For r in [r0(1-f), r0(1+f)] the distance squared is a convex
    # quadratic. A zero radius has no free position along its ray.
    factors = [1.]
    if point[0] != 0:
        foot = center[0]*cos(radians(point[1]-center[1]))/point[0]
        factors = [1-f, 1+f, min(1+f,max(1-f,foot))]
    scores = [(sqrt(squared(center,point,q)),q) for q in factors]
    return min(scores), max(scores)


def attainable(center, path, f):
    (near0,lo0),(far0,hi0) = options(center,path[0],f)
    (near1,lo1),(far1,hi1) = options(center,path[1],f)
    return (near0-far1,(lo0,hi1)), (far0-near1,(hi0,lo1))


def best_joint(case, f):
    return min(attainable(case.center,p,f)[1][0] for p in case.paths)


def bracket(case):
    # On the strict counterexamples joint approach at zero is false.
    # Work on an integer grid of 1/10000 percentage point. Monotonicity
    # in the size of the allowed interval bounds the continuous infimum.
    a,b = 0,50000
    if best_joint(case, b/1e6) <= MARGIN:
        return None
    assert best_joint(case, 0) < -MARGIN
    while b-a > 1:
        mid = (a+b)//2
        if best_joint(case, mid/1e6) > EPS:
            b = mid
        else:
            a = mid
    while a and best_joint(case, a/1e6) >= -MARGIN:
        a -= 1
    while b < 50000 and best_joint(case, b/1e6) <= MARGIN:
        b += 1
    assert b-a <= 10 and best_joint(case,a/1e6)<-MARGIN and best_joint(case,b/1e6)>MARGIN
    return a,b


def shared(center, path, f=LIMIT):
    # Initial minus final squared distance under one horizontal scale.
    h = horizontal(center,path[0],1.) - horizontal(center,path[1],1.)
    z = (path[0][2]-center[2])**2 - (path[1][2]-center[2])**2
    return tuple(sorted(h*k*k+z for k in (1-f,1+f)))


def shared_label(c):
    # Convert the squared tolerance conservatively using a bound on the
    # sum of distances at all k. With this margin, sign decisions are safe.
    decisions = []
    for path in c.paths:
        v = shared(c.center,path)
        tol = MARGIN*sum(sqrt((1+LIMIT)**2*horizontal(c.center,p,1.)
                              +(p[2]-c.center[2])**2) for p in path)
        decisions.append(1 if v[0]>tol else -1 if v[1]<-tol else 0)
    return "strict" if -1 in decisions else "both" if min(decisions)>0 else "open"


def report(repo):
    cases = validated(repo)
    print("period issue run observed common local-both local-strict threshold-bracket-pct",
          "best-U-m best-V-m initial/final pct changes U then V at 5 pct")
    summary = Counter()
    for c in cases:
        label = "strict" if min(c.change)<-EPS else "both"
        bottom, top = zip(*(attainable(c.center,p,LIMIT) for p in c.paths))
        can_approach = min(x for x,_ in top) > MARGIN
        can_diverge = min(x for x,_ in bottom) < -MARGIN
        common = shared_label(c)
        cut = bracket(c) if label == "strict" else None
        interval = ("%.4f-%.4f" % (cut[0]/10000,cut[1]/10000)) if cut else "-"
        print(c.period,c.ordinal,c.run,label,common,int(can_approach),int(can_diverge),interval,
              *(f"{x:+.5f}" for x,_ in top),
              *(f"{(k-1)*100:+.7f}" for _,factors in top for k in factors))
        summary[c.period,label,common,can_approach,can_diverge] += 1
    for key,n in sorted(summary.items()):
        print("summary", *key, n)


if __name__ == "__main__":
    report(sys.argv[1])
