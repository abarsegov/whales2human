"""Later A estimates versus first-eligible memory, on identical scored minutes."""
from collections import defaultdict
from datetime import timedelta

import numpy as np

from reference import checked, groups, reverse_loss
from verify_weights import worst


def calculate(values):
    w, y, base, r, x, f = values.T
    assert np.ptp(f) == 0
    a = np.average(x, weights=w)
    b = np.average(r, weights=w)
    sse = lambda z: w @ ((r-z)**2)
    actual, held, center = sse(x), sse(f), sse(a)
    independent = center + w @ ((x-a)**2)
    crossed = w @ ((r[:,None]-x)**2) @ w / w.sum()
    bad = reverse_loss(x,r,w)
    integer = worst(x,r,w)
    tol = 1e-8 + 1e-11*max(1.,bad,held)
    assert abs(independent-crossed) <= tol
    assert abs(bad-integer) <= tol and bad+tol >= max(actual,independent)
    covariance = 2*w @ ((x-a)*(r-b))
    assert abs(independent-actual-covariance) <= tol
    return np.array([w @ (y*y), held-actual, held-independent, held-bad,
                     held-center, independent-center, covariance, w.sum()])


def aggregate(vals):
    u, current, independent, bad, center, cost, cov, mass = np.moveaxis(vals,-1,0)
    assert np.all(u>0) and np.all(mass>0)
    k = 100/u
    return np.stack([k*v for v in (current,independent,bad,bad-.75*current,
                                   center,cost,cov,current-bad)],axis=-1)


def blocks(daily):
    out = []
    prev = None
    for d,v in sorted(daily.items()):
        if prev is None or d-prev > timedelta(days=1):
            out.append(np.zeros_like(v))
        out[-1] += v
        prev = d
    return np.stack(out)


def emit(label, x):
    print("  %-9s"%label," ".join("%+.7f"%v for v in x))


def run(test, values, kind, history):
    daily = defaultdict(lambda:np.zeros(8))
    season = defaultdict(lambda:np.zeros(8))
    n = npairs = movable = 0
    files = set()
    for ids in groups(test,2):
        varied = np.ptp(values[ids,4]) > 0
        if kind=="span" and (not varied or test[ids[-1]].m-test[ids[0]].m < 2):
            continue
        d = test[ids[0]]
        assert all(test[i].day==d.day and test[i].m >= test[i].first+2 for i in ids)
        res = calculate(values[ids])
        files.add(d.file)
        n += len(ids)
        npairs += 1
        movable += int(varied)
        daily[d.day] += res
        season[d.season] += res
    totals = blocks(daily)
    nb = len(totals)
    if kind!="span":
        assert (nb,n)==((8,435) if kind=="tight" else (13,1533))
    print(kind,"history",int(history),"n",n,"pairs",npairs,"variable",movable,
          "files",len(files),"days",len(daily),"blocks",nb)
    print("  G I W margin mean dispersion covariance G-W")
    full = totals.sum(axis=0)
    scores = aggregate(full)
    assert abs(scores[0]-scores[1]-scores[6]) < 1e-8
    assert abs(scores[1]-scores[4]+scores[5]) < 1e-8
    emit("all", scores)
    if kind=="parent" and not history:
        for yr,sums in sorted(season.items()):
            emit(yr,aggregate(sums))
    if nb<2:
        print("  insufficient blocks")
        return
    drawings = np.random.default_rng(2331).integers(nb,size=(10000,nb))
    boot = aggregate(totals[drawings].sum(axis=1))
    lo, hi = np.percentile(boot,[2.5,97.5],axis=0)
    loo = aggregate(full-totals)
    emit("2.5%",lo)
    emit("97.5%",hi)
    emit("min omit",loo.min(axis=0))
    emit("max omit",loo.max(axis=0))
    if kind=="parent" and not history:
        ok = np.all(np.vstack((scores,lo,loo))[:,[0,3]]>0)
        print("  primary",("pass" if ok else "fail") if nb>=10 else "insufficient")
    else:
        print("  descriptive only")


if __name__=="__main__":
    for strict,history,rows,values in checked():
        run(rows,values,"tight" if strict else "parent",history)
        if not strict:
            run(rows,values,"span",history)
