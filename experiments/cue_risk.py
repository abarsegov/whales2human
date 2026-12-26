"""CR-02 to CR-04. Decompose two specific baselines, without optimizing a forecast."""
import math
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cue_inputs import data

NAMES = ["hold out group", "allow exposed training", "own speed and calling",
         "partner motion", "partner clicks", "partner history and third voice", "time of day"]
BLOCKS = [(1,3,4), (5,6), (7,8), (11,12), (9,10)]
PARTNER = 8+16+32


def surface(a, mask, clip=False):
    cols = sorted([0,2] + [i for j,block in enumerate(BLOCKS,2) if mask & (1<<j) for i in block])
    X, y, g, cue = a.X[:,cols], a.y, a.groups, a.cue
    p = np.full(len(y), np.nan)
    largest = 0.
    for test in (sorted(set(g)) if mask & 1 else [None]):
        take = (g==test) if test else np.ones(len(g),bool)
        train = (~take if test else np.ones(len(g),bool)) & ((mask & 2 != 0) | ~cue)
        assert train.any() and y[train].min()==0 and y[train].max()==1
        model = a.S.fit(X[train],y[train])
        w, mu, sd = model
        A = np.column_stack((np.ones(train.sum()), (X[train]-mu)/sd))
        gradient = A.T @ (expit(A@w)-y[train])
        gradient[1:] += w[1:]
        largest = max(largest, float(max(abs(gradient))))
        assert np.isfinite(gradient).all() and largest < 1e-6, (mask, test, largest)
        test_x = X[take]
        if clip:
            test_x = np.clip(test_x, X[train].min(0), X[train].max(0))
        _, p[take] = a.S.loglik(model, test_x, y[take])
    assert np.isfinite(p).all()
    return p, largest


def decompose(a):
    cue = a.cue
    v = []
    worst = 0.
    for i in range(128):
        fitted, gradient = surface(a,i)
        v.append(fitted[cue].sum())
        worst = max(worst,gradient)
    v = np.asarray(v)
    np.testing.assert_allclose(fitted,a.pred,atol=1e-10,rtol=0)
    effects = np.zeros(7)
    for j in range(7):
        for subset in range(128):
            if not subset & (1 << j):
                effects[j] += ((v[subset | (1 << j)] - v[subset])
                               / (7*math.comb(6, subset.bit_count())))
    matched = np.nansum(a.matched)
    total = v[127] - matched
    remove = v[127] - v[127-PARTNER]
    share = effects[3:6].sum()
    print(a.name, "matched pooled-smooth heldout-smooth full total", numbers(matched,v[0],v[1],v[127],total))
    print("first smoothing step", numbers(v[0]-matched))
    for name, value in zip(NAMES,effects):
        print(name,numbers(value))
    print("partner sum, rival without three, removal, majority", numbers(share,v[127-PARTNER],remove),
          bool(total>0 and min(share,remove)>total/2))
    print("max training gradient", f"{worst:.3e}")
    assert abs(effects.sum() + v[0] - v[127]) < 1e-10
    return v,effects


def numbers(*x):
    return " ".join(f"{v:+.8f}" for v in x)

def stress(a):
    cue, y, g = a.cue, a.y, a.groups
    h = np.full(len(y),np.nan)
    exposed = np.flatnonzero(cue)
    reference_counts = []
    outside = np.zeros(len(y),bool)
    for group in sorted(set(g)):
        train, test = g!=group, g==group
        held = test & cue
        outside[test] = ((a.X[test]<a.X[train].min(0)) | (a.X[test]>a.X[train].max(0))).any(1)
        print(a.name, group, "held-out matched, rival",numbers(np.nansum(a.matched[held]),a.pred[held].sum()))
    for i in exposed:
        match = (a.cell==a.cell[i]).all(axis=1) & ~cue
        reference_counts.append(match.sum())
        other = match & (g != g[i])
        if other.any():
            h[i] = y[other].mean()
    use = cue & np.isfinite(h)
    print("pooled controls min median max",int(min(reference_counts)),float(np.median(reference_counts)),
          int(max(reference_counts)), "exposed steps with zero reference starts",sum(a.matched[cue]==0))
    print("missing out-of-group match, supported",sum(cue&~use),sum(use),
          "supported pooled, out-of-group, rival",numbers(a.matched[use].sum(),h[use].sum(),a.pred[use].sum()))
    clipped = surface(a,127,clip=True)[0]
    print("outside training ranges, original sum there, clipped all, partner omitted all",
          sum(outside&cue),numbers(a.pred[outside&cue].sum(),clipped[cue].sum(),
                                   surface(a,127-PARTNER)[0][cue].sum()))
    views = [cue & (a.dive==d) for d in np.unique(a.dive[cue])]
    sums = np.array([a.pred[m].sum() for m in views])
    print("dives above one, largest, rest",sum(sums>1),numbers(sums.max(), sums.sum()-sums.max()))
    def stop(prob):
        return sum(1-np.prod(1-prob[m]) for m in views)
    print("first-event transform matched and rival",numbers(stop(a.matched),stop(a.pred)))
    return sums.max(), stop(a.matched), stop(a.pred), sum(outside&cue)


if __name__=="__main__":
    mode = sys.argv[1]
    assert mode in ("effects","stress","check")
    for a in data(*map(Path, sys.argv[2:])):
        if mode != "stress":
            values, parts = decompose(a)
        if mode != "effects":
            largest, sm, sp, outside = stress(a)
        if mode == "check":
            from cue_checks import verify
            v = verify(a.X,a.y,a.groups,a.cue,a.elapsed,a.dive,values,parts,a.matched,a.pred)
            np.testing.assert_allclose([v["largest_dive_sum"],v["stop_matched"],v["stop_rival"]],
                                       [largest,sm,sp],atol=2e-6,rtol=0)
            assert v["out_of_range_rows"] == outside
            print("Checked",a.name)
