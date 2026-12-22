"""Forecast a wearable-tag onset before another role's original projected beat."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
import importlib.util
import math
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("wj", Path(__file__).with_name("wearer_join.py"))
wj = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wj)
U = wj.U
F = U//5
H = 4*F
LIB = {"H": list(range(8)), "E": [*range(8), 8],
       "G": [*range(8), 9], "GE": [*range(8), 9, 8]}


def past(seq, start, end):
    return bisect_right(seq, end) - bisect_right(seq, start)


def build(root):
    rows = wj.load(root, wj.manifest())
    dates = wj.tag_dates(rows)
    with (root / wj.S19A).open(encoding="utf-8-sig", newline="") as f:
        role = {i:r["Whale"].strip() for i, r in enumerate(csv.DictReader(f), 2)}
    tags = defaultdict(list)
    for row in rows:
        if dates[row["tag"]]:
            tags[row["tag"]].append(row)
    out = []
    for tag, group in sorted(tags.items()):
        stop = max(r["start"] for r in group)
        a = defaultdict(list)
        other, b = [], []
        for r in sorted(group, key=lambda x:(x["start"], x["line"])):
            v = r["start"]
            if r["focal"] == 1:
                b.append(v)
            elif r["focal"] == 0:
                who = role[r["line"]]
                a[who].append((v, r["line"]))
                other.append(v)
        slots = []
        starts = {w:[x[0] for x in seq] for w, seq in a.items()}
        for who, seq in a.items():
            for (prev, _), (last, line) in zip(seq, seq[1:]):
                period = last-prev
                if not 3*U//2 <= period <= 8*U:
                    continue
                for k in range(7):
                    t = last + period - k*U - H
                    cutoff = t-6*F
                    if cutoff < last:
                        break
                    if t+H > stop or past(starts[who], last, cutoff):
                        continue
                    n = bisect_right(b, t)
                    if n == 0 or not U <= t-b[n-1] <= 30*U:
                        continue
                    slots.append((t, who, line, last, period, k, n))
        end = None
        for t, who, line, last, period, k, n in sorted(slots):
            if end is not None and t < end:
                continue
            end = t+H
            cutoff = t-6*F
            assert last <= cutoff < t-F < t < end <= last+period
            own_age = (t-b[n-1])/U
            own_period = 30 if n < 2 else min(30, max(.1, (b[n-1]-b[n-2])/U))
            cue = past(starts[who], cutoff, t-F) > 0
            generic = past(other, cutoff, t-F) > 0
            assert not cue or generic
            data = [period/U, k, math.log(own_age), math.log(own_period), n < 2,
                    past(b, t-30*U, t), past(other, cutoff-30*U, cutoff),
                    past(other, cutoff-3*U, cutoff), cue, generic]
            # All availability and features above depend on prefixes, except the
            # administrative coverage proxy. Read the B outcome only at this point.
            target = bisect_left(b, end) > n
            out.append((dates[tag], tag, target, data))
    return out


def describe(rows, label):
    d, tags, y, x = arrays(rows)
    early, gen = x[:,8].astype(bool), x[:,9].astype(bool)
    only = gen & ~early
    mixed = len(set(d[early]) & set(d[~early]))
    print(label, "N / B", len(d), int(y.sum()), "dates", len(set(d)),
          "early / B", int(early.sum()), int(y[early].sum()),
          "dates early / mixed", len(set(d[early])), mixed,
          "generic only / B", int(only.sum()), int(y[only].sum()))
    return early.sum() >= 30 and len(set(d[early])) >= 5 and y[early].sum() >= 10 and mixed >= 5


def arrays(rows):
    return tuple(np.array(z, dtype=float if i >= 2 else str)
                 for i, z in enumerate(zip(*rows)))


def predict(x, y, test, cols):
    x = x[:, cols]
    mu, sd = x.mean(0), x.std(0)
    sd[x.max(0) == x.min(0)] = 1
    a = np.column_stack([np.ones(len(x)), (x-mu)/sd])
    v = np.zeros(a.shape[1])
    penalty = np.eye(len(v))
    penalty[0,0] = 0
    assert 0 < y.sum() < len(y)

    def loss(w):
        z = a@w
        return np.logaddexp(0, z).sum() - y@z + .5*(w[1:]@w[1:])

    for _ in range(60):
        pr = 1/(1+np.exp(-a@v))
        grad = a.T@(pr-y) + penalty@v
        if max(abs(grad)) < 1e-6:
            break
        hess = a.T@((pr*(1-pr))[:,None]*a) + penalty
        step = np.linalg.solve(hess, grad)
        scale = 1.
        while loss(v-scale*step) > loss(v) + 1e-10 and scale > 1e-6:
            scale *= .5
        v -= scale*step
    else:
        raise ArithmeticError("fit did not converge")
    z = v[0] + (test[:,cols]-mu)/sd @ v[1:]
    return 1/(1+np.exp(-z)), v[-1]


def score(rows):
    d, _, y, x = arrays(rows)
    dates = sorted(set(d))
    res = {}
    for key, cols in LIB.items():
        errors = np.full(len(y), np.nan)
        means, coefs = [], []
        for date in dates:
            use = d == date
            assert not set(d[use]) & set(d[~use])
            probs, slope = predict(x[~use], y[~use], x[use], cols)
            errors[use] = (y[use]-probs)**2
            means.append(errors[use].mean())
            coefs.append(slope)
        assert np.isfinite(errors).all()
        res[key] = (np.array(means), errors.mean(), min(coefs))
    return res


def gain(s, first, second):
    return s[first][0] - s[second][0]


def main(root):
    rows = build(root)
    less = [r for r in rows if r[1] != "sw061b"]
    support = describe(rows, "All")
    describe(less, "No sw061b")
    full = score(rows)
    drop = score(less)
    deletions = [score([r for r in rows if r[0] != date])
                 for date in sorted({r[0] for r in rows})]
    for name, (date, pooled, slope) in full.items():
        print(f"{name} Brier equal-date {date.mean():.8f} pooled {pooled:.8f}")
    for u, v in (("H","E"), ("G","GE")):
        delta = gain(full, u, v)
        win, loss = int(sum(delta > 0)), int(sum(delta < 0))
        p = sum(math.comb(win+loss, i) for i in range(win, win+loss+1)) / 2**(win+loss)
        worst = min(gain(s, u, v).mean() for s in deletions)
        gap = gain(drop, u, v).mean()
        pos = full[v][2] > 0
        passed = (support and delta.mean() >= .001 and 2*win > len(delta)
                  and worst > 0 and gap > 0 and pos)
        print(f"{u} minus {v} equal-date {delta.mean():+.8f}, pooled {full[u][1]-full[v][1]:+.8f}")
        print(f"Dates +/-/0 {win}/{loss}/{len(delta)-win-loss}, sign tail {p:.6f},",
              f"minimum standardized early slope {full[v][2]:+.6f}")
        print(f"Worst deletion {worst:+.8f}, no sw061b {gap:+.8f},",
              "pass" if passed else "unsupported" if support else "insufficient exposure")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
