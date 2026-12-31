"""Ordinal-specific prediction from two gaps, with frozen T-5369 rosters."""
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha1
from pathlib import Path
from types import ModuleType
import sys

import numpy as np


def load(path, csv):
    data = Path(path).read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest() == (
        "edef139281b208f3c274a7e319276c1978c4d6c4")
    p = ModuleType("opening")
    p.__file__ = str(path)
    sys.modules["opening"] = p
    exec(compile(data,"score.py","exec"),p.__dict__)
    calls, _ = p.catalogue(Path(csv))
    cases, _ = p.enumerate_cases(calls)
    by_id = {r.line:r for group in calls.values() for r in group}
    def matches(a,b):
        return int(all(Q(4,5) <= x/y <= Q(5,4) for x,y in zip(a,b,strict=True)))

    for row in cases:
        if not any(p.scored(row,c) for c in "VF"):
            continue
        current = by_id[row["anchor"]]
        earlier = max((by_id[i] for i in row["prior"] if by_id[i].role == current.role),
                      key=lambda r: r.onset)
        assert current.group == earlier.group and earlier.onset < current.onset
        a,b = current.gaps[:2], earlier.gaps[:2]
        r, u, v = matches(a,b), matches(sorted(a), sorted(b)), matches(a,b[::-1])
        assert u == max(r,v)
        for c in "VF":
            if p.scored(row,c):
                assert row[c]["x"][21] == r
        row["bits"] = {"R":r, "U":u, "reverse":v}
    views = {c:[r for r in cases if p.scored(r,c)] for c in "VF"}
    V,F = [{r["anchor"] for r in views[c]} for c in "VF"]
    assert (len(cases),len(V),len(F),len(V & F)) == (174,86,41,41)
    print("histories V F common",len(cases),len(V),len(F),len(V & F))
    return p, views


def average(values,w):
    return np.sum(np.asarray(values)*w)


def weights(dates):
    counts = Counter(dates)
    return np.array([1/(len(counts)*counts[d]) for d in dates])


def parameters(x, y, w):
    center = np.average(x,axis=0,weights=w)
    scale = np.sqrt(np.average((x-center)**2,axis=0,weights=w))
    scale[scale <= 1e-12] = 1
    z = np.column_stack((np.ones(len(x)),(x-center)/scale))
    penalty = np.eye(z.shape[1])
    penalty[0,0] = 0.
    b = np.zeros(z.shape[1])
    for _ in range(50):
        prob = 1/(1+np.exp(-(z @ b)))
        grad = z.T @ (w*(prob-y))+penalty @ b
        if np.max(np.abs(grad)) < 1e-12:
            break
        hess = z.T @ (z*(w*prob*(1-prob))[:,None])+penalty
        b -= np.linalg.solve(hess,grad)
    else:
        raise ArithmeticError("solver")
    def predict(test):
        return 1/(1+np.exp(-(b[0]+((test-center)/scale) @ b[1:])))
    return predict


def calculate(p, rows, c, linked=False, full=True):
    dates = np.array([r["date"] for r in rows])
    folds = np.array(["linked" if linked and d in p.LINKED_DATES else d for d in dates])
    x = np.array([r[c]["x"] for r in rows])
    y = np.array([r[c]["y"] for r in rows])
    matrices = {"P":x[:,:19],"G":x[:,:21],"R":x}
    for k in ("U","reverse"):
        matrices[k] = np.column_stack((matrices["G"], [r["bits"][k] for r in rows]))
    keys = list(matrices) if full else ["R","U"]
    preds = {k: np.full(len(rows),np.nan) for k in keys+["prior","frozen"]}
    for d in sorted(set(folds)):
        train = folds != d
        test = ~train
        assert not set(dates[train]) & set(dates[test]) and len(set(y[train])) == 2
        w = weights(dates[train])
        preds["prior"][test] = average(y[train],w)
        for key in keys:
            train_x = matrices[key][train]
            model = parameters(train_x,y[train],w)
            preds[key][test] = model(matrices[key][test])
            if key == "R":
                preds["frozen"][test] = model(matrices["U"][test])
    assert all(np.isfinite(z).all() for z in preds.values())
    return dates,y,preds


def verify(p, rows, c, preds):
    peak = 0.
    for tag in ("R","U","reverse"):
        copy = [dict(r, **{c:dict(r[c], x=r[c]["x"][:21]+[r["bits"][tag]])}) for r in rows]
        models = "PGR" if tag=="R" else "R"
        fitted,_ = p.held_predictions(copy,c,models)
        for m in models:
            old = np.array([fitted[r["anchor"]][m] for r in rows])
            new = preds[tag if m == "R" else m]
            peak = max(peak, np.max(abs(new-old)))
    assert peak < 1e-7
    print("max_abs_probability_difference",f"{peak:.3g}")


def summary(p,rows,c,linked=False,full=True):
    dates,y,preds = calculate(p,rows,c,linked,full)
    w = weights(dates)
    err = {k:(z-y)**2 for k,z in preds.items()}
    diff = err["U"]-err["R"]
    gain = average(diff,w)
    if not full:
        return gain
    verify(p,rows,c,preds)
    dec = np.array([r["bits"]["U"] != r["bits"]["R"] for r in rows])
    nr, nu, nv = [sum(r["bits"][tag] for r in rows) for tag in ("R","U","reverse")]
    print("R U reverse discordances dates positives",nr,nu,nv,int(dec.sum()),
          len(set(dates[dec])),int(y[dec].sum()))
    values = {k: average(z,w) for k,z in err.items()}
    assert [round(values[k],5) for k in "PGR"] == (
        [.23184,.23068,.22277] if c == "V" else [.32738,.32644,.32090])
    print("Brier constant",.25, *(f"{k} {v:.9f}" for k,v in values.items()))
    day = sorted(set(dates))
    per = [float(diff[dates == d].mean()) for d in day]
    assert abs(gain-np.mean(per)) < 1e-12
    low,hi = p.uncertainty(per)
    print(f"U-R {gain:.9f} interval {low:.9f} {hi:.9f}")
    print("contribution discordant equal frozen_delta",
          *(f"{v:.9f}" for v in (average(diff*dec,w),average(diff*(~dec),w),
                                 values["frozen"]-values["R"])))
    assert np.array_equal(preds["frozen"][~dec],preds["R"][~dec])
    for d, value in zip(day,per):
        print("date", d, int(sum(dates==d)), int(sum((dates==d)&dec)), f"{value:.9f}")
    deleted = {}
    for d in day:
        deleted[d] = summary(p,[row for row in rows if row["date"]!=d],c,full=False)
    drop = summary(p,[r for r in rows if r["date"] not in p.LINKED_DATES],c,full=False)
    group = summary(p,rows,c,linked=True,full=False)
    print("refit min max omit_linked group_linked",
          *(f"{v:.9f}" for v in (min(deleted.values()),max(deleted.values()),drop,group)))
    support = int(dec.sum()) >= 6 and len(set(dates[dec])) >= 3 and len(set(y[dec]))==2
    meets = (support and gain >= .002 and low > 0 and values["R"] < min(values["G"],values["prior"])
             and min(min(deleted.values()),drop,group)>0)
    print("discordance_support",support,"order_rule_met",meets)
    return gain


if __name__ == "__main__":
    reader, views = load(*sys.argv[1:])
    for clock in "VF":
        print("clock",clock)
        summary(reader,views[clock],clock)
