"""Loss bound on a nonnegative orthant, with no finite cap on the weights."""
from collections import defaultdict
from itertools import combinations, product
from math import gcd
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import limit as b


def weight_rows(groups):
    return np.array([(groups==g)/np.sum(groups==g) for g in sorted(set(groups))])


def intersections(C, raw, y):
    cuts = defaultdict(set)
    def add(row, value):
        ints = np.rint(row*5).astype(np.int64)
        assert max(abs(ints-row*5)) < 1e-10
        k = gcd(*ints.tolist())
        if not k:
            return
        k *= 1 if ints[ints!=0][0] > 0 else -1
        normal = tuple((ints//k).tolist())
        rhs = 5*value/k
        if rhs < -1e-9 and min(normal)>=0:
            return
        cuts[normal].add(rhs)
    for row in np.eye(4):
        add(row,0.)
    for row, r, t in zip(C,raw,y):
        for knot in (0,t,15):
            add(row,r-knot)
    # Each independent set of normals is inverted only once.
    total, full = 0, []
    for normals in combinations(sorted(cuts),4):
        A = np.array(normals,dtype=np.int64)
        det = round(np.linalg.det(A))
        if not det:
            continue
        adj = np.rint(np.linalg.inv(A)*det).astype(np.int64)
        assert np.array_equal(A@adj,det*np.eye(4,dtype=np.int64))
        rhs = np.array(list(product(*(sorted(cuts[k]) for k in normals))))
        points = (rhs@adj.T)/det
        total += len(points)
        valid = points.min(axis=1)>=-1e-9
        if valid.any():
            full.append(np.maximum(0.,points[valid]))
    out = np.vstack(full)
    print("normal directions, intersections, feasible", len(cuts), total, len(out))
    return out


def patterns(flags, raw, y, w):
    best = 0.
    for key in sorted(set(map(tuple,flags))):
        chosen = np.all(flags==key,axis=1)
        r,t = raw[chosen],y[chosen]
        shifts = np.array([0.]) if min(key)==max(key) else np.r_[0.,r,r-t,r-15]
        losses = abs((r-shifts[:,None]).clip(0,15)-t)@w[chosen]
        best += losses.min()
    return best


def run(m, policy, rows):
    p = b.fit(m,rows)
    raw, y, own = (b.column(p,k) for k in ("raw","y","own_pred"))
    group = np.array([r["group"] for r in p])
    flags = np.stack([r["bits"] for r in p])
    C = b.design(flags)
    W = weight_rows(group)
    w = W.mean(axis=0)
    loss = abs(raw.clip(0,15)-y)
    ownloss = abs(own.clip(0,15)-y)
    print(policy,len(y))
    def minimum(D):
        result = np.inf
        for i in range(0,len(D),4096):
            d = D[i:i+4096]
            values = abs((raw-d@C.T).clip(0,15)-y)@w
            j = int(np.argmin(values))
            if values[j] < result:
                result, point = values[j],d[j]
        return result,point
    restricted,_ = minimum(b.vertices(raw,y,C)[1])
    opt,d = minimum(intersections(C,raw,y))
    levels = np.r_[0.,np.cumsum(d)]
    levels -= levels.mean()
    assert np.min(np.diff(levels))>=-1e-9
    check = abs((raw-flags@levels).clip(0,15)-y)
    np.testing.assert_allclose(w@check,opt,rtol=0,atol=1e-9)
    lookup = patterns(flags,raw,y,w)
    assert lookup <= opt+1e-8 <= restricted+2e-8 <= w@loss+3e-8
    fixed = np.ptp(flags,axis=1)==0
    np.testing.assert_allclose(check[fixed],loss[fixed],atol=1e-8,rtol=0)
    gap = opt-w@ownloss
    gain = w@loss-opt
    print("MAE B, count, bounded, unlimited, pattern", b.fmt([w@ownloss,w@loss,restricted,opt,lookup]))
    print("unlimited gain, gap to B, pattern gap to B",b.fmt([gain,gap,lookup-w@ownloss]))
    print("invariant n, contribution to count minus B",int(sum(fixed)),b.fmt([w[fixed]@(loss-ownloss)[fixed]]))
    print("one winner and span",b.fmt([*levels,np.ptp(levels)]))
    print("gains by group",b.fmt(W@(loss-check)))
    print("worse than B, reaches .05",bool(gap>1e-7),bool(gain>=.05-1e-7))


if __name__ == "__main__":
    assert __debug__
    reader, variants = b.archive(*sys.argv[1:])
    for treatment, rows in variants.items():
        run(reader,treatment,rows)
