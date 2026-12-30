"""Fixed date-weighted ridge forecasts for both targets in the locked FL70 plan."""
import sys

import numpy as np
from build import read_tracks, collect


def design(rows, stage):
    selected = [r for r in rows if stage == 1 or r["eligible"]]
    day = np.array([r["day"] for r in selected])
    group = np.array([r["group"] for r in selected])
    x = np.array([r["x"+str(stage)] for r in selected], float)
    y = np.array([r["y"+str(stage)] for r in selected], float)
    assert x.shape == (len(day), 9 if stage == 1 else 18)
    return selected, day, group, x, y


def projectors(day, group, x):
    units, inverse, counts = np.unique(day, return_inverse=True, return_counts=True)
    w = 1/counts[inverse]
    assert abs(w.sum()-len(units)) < 1e-10
    for hold in sorted(set(group)):
        test = group == hold
        train = ~test
        assert not set(day[train]).intersection(day[test])
        train_w = w[train]
        mu = np.average(x[train], axis=0, weights=train_w)
        scale = np.sqrt(np.average((x[train]-mu)**2, axis=0, weights=train_w))
        scale[scale < 1e-12] = 1
        a = np.column_stack((np.ones(len(x)),(x-mu)/scale))
        for k, z in enumerate((a[:,:-1],a)):
            fit = z[train]
            penalty = np.identity(fit.shape[1])
            penalty[0,0] = 0
            weighted = fit.T*train_w
            beta = np.linalg.solve(weighted @ fit + penalty, weighted)
            yield test, k, z[test], beta, fit, train_w, penalty


def predict(day, group, x, y, check=True):
    # A matrix of outcomes also allows simultaneous matched controls.
    out = np.full((len(y), 2, *y.shape[1:]), np.nan)
    for test,k,q,beta,a,w,penalty in projectors(day,group,x):
        v = q @ (beta @ y[~test])
        if check:
            root = np.sqrt(w)
            design = np.vstack((a * root[:,None],penalty))
            values = np.r_[y[~test]*root,np.zeros(a.shape[1])]
            check_beta = np.linalg.lstsq(design,values,rcond=None)[0]
            assert np.max(abs(q @ check_beta-v)) < 1e-8
        out[test,k] = np.clip(v,0,2)
    assert np.isfinite(out).all()
    return out


def summarize(day, group, pairs):
    days = sorted(set(day))
    g = np.array([group[day == d][0] for d in days])
    daily = np.stack([pairs[day == d].mean(axis=0) for d in days])
    base,full = daily.mean(axis=0)
    gain = 1 - full/base
    removed = []
    for hold in sorted(set(g)):
        h,f = daily[g != hold].mean(axis=0)
        removed.append(1-f/h)
    return base,full,gain,np.min(removed,axis=0),np.max(removed,axis=0)


def report(name, stage, day, group, y, pairs, detailed=False):
    b,f,g,low,high = summarize(day,group,pairs)
    days = sorted(set(day))
    blocks = set(group)
    mixed = sum(len(set(y[day==d] < 2)) == 2 for d in days)
    print(name,stage,len(day),len(days),len(blocks),sum(y<2),mixed,
          *(f"{a:+.8f}" for a in (b,f,g,low,high)))
    if detailed:
        print("date block n uncapped MSE-H MSE-G gain")
        for d in days:
            ix = (day == d)
            a,c = pairs[ix].mean(axis=0)
            print(d,group[ix][0],sum(ix),sum(y[ix] < 2),
                  f"{a:.8f}",f"{c:.8f}",f"{1-c/a:+.8f}" if a else "undefined")
    support = len(day) >= 100 and len(days) >= 5 and len(blocks) >= 4
    return support and (stage == 1 or mixed >= 4),g,low


def run(rows, name, stage, detailed=False, coverage=False):
    sel, day, group, x, y = design(rows,stage)
    pred = predict(day,group,x,y)
    pairs = (y[:,None]-pred)**2
    if coverage:
        use = np.array([r["covered"] for r in sel])
        day, group, y, pairs = (a[use] for a in (day,group,y,pairs))
    return report(name,stage,day,group,y,pairs,detailed)


def main(paths):
    data = read_tracks(paths)
    print("break-ms stage n dates blocks uncapped mixed H-MSE G-MSE gain omission-low high")
    results = {}
    for gap in (500,400,300):
        rows = collect(data,threshold=gap*1000)
        for stage in (1,2):
            results[gap,stage] = run(rows,gap,stage,gap==500)
    if not all(v[0] for v in results.values()):
        verdict = "inconclusive support"
    elif any(results[500,k][1] <= 0 for k in (1,2)):
        verdict = "failed"
    elif (all(results[500,k][1] >= need and results[500,k][2] > 0
              for k,need in ((1,.05),(2,.02))) and
          all(v[1] > 0 for v in results.values())):
        verdict = "passed"
    else:
        verdict = "inconclusive gain or stability"
    print("joint verdict",verdict)


if __name__ == "__main__":
    main(sys.argv[1:])
