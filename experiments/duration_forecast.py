"""84b1943d. Use the two arguments of duration_entry.py."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from math import isqrt, log, log1p
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import duration_entry as clock

S = clock.S
BUFFER = S//5
HORIZON = S//2


@dataclass(frozen=True)
class Trial:
    day: str
    rec: str
    a: str
    y: int
    x: int
    active: bool
    follow: bool
    overlap: bool
    features: tuple


def past(c, earlier):
    own = [p for p in earlier if p.role == c.role]
    other = [p for p in earlier if p.role != c.role]
    done = [p for p in own if p.end < c.on and p.dur > 0]
    if len(done) < 3:
        return None
    med2 = clock.reference([p.dur for p in done])
    # Actual times are integer ticks. The floor gives the same inclusive comparison.
    m = isqrt(med2)
    age = m+BUFFER

    def lag(v):
        return log1p(min(30., (c.on-v[-1].on)/S) if v else 30.)

    h = [log(med2/S**2)/2, log(done[-1].dur/S), lag(own), lag(other)]
    for width in (5, 30):
        h.extend(sum(c.on-p.on <= width*S for p in v) for v in (own, other))
    h.extend((int(bool(other)), int(c.role == "1")))
    left = [u for u in c.marks if u <= m]
    h.extend((len(left), int(left[-1] > m-BUFFER)))
    x = int(any(m < u <= age for u in c.marks))
    return c.on+age, tuple(h), x


def trials(src, data):
    flow = Counter()
    out = []
    for name, v in sorted(data.items()):
        first = Counter(q.on for q in v)
        last = max(q.on+q.marks[-1] for q in v)
        for i, c in enumerate(v):
            if first[c.on] != 1:
                flow["tied onset"] += 1
                continue
            result = past(c, v[:i])
            if result is None:
                flow["too little A history"] += 1
                continue
            issue, h, x = result
            if i+1 < len(v) and v[i+1].on <= issue:
                role = "A" if v[i+1].role == c.role else "other"
                flow["new "+role+" by issue"] += 1
                continue
            # Remove every later target click, the target's reported length and validity.
            hidden = replace(c, marks=tuple(t for t in c.marks if t+c.on <= issue),
                             dur=-1, complete=False, source=None)
            assert result == past(hidden, v[:i])
            stop = issue+HORIZON
            future = [p for p in v[i+1:] if p.role != c.role and issue < p.on <= stop]
            active = any(p.role != c.role and p.end >= c.on for p in v[:i])
            overlap = bool(future and future[0].on <= c.end)
            flow["issued"] += 1
            out.append(Trial(src.date(name), name, c.role, int(bool(future)), x, active,
                             last >= stop, overlap, h))
    assert sum(flow.values()) == 3396
    print("flow", dict(flow))
    print("x n positive enter-before-end already-active follow missing-zero")
    for cue in (0, 1):
        same = [t for t in out if t.x == cue]
        print(cue, len(same), sum(t.y for t in same), sum(t.overlap for t in same),
              sum(t.active for t in same), sum(t.follow for t in same),
              sum(not t.follow and not t.y for t in same))
    return out


def sigmoid(z):
    return np.exp(-np.logaddexp(0., -z))


def fit(X, y):
    penalty = np.full(X.shape[1], 10.)
    penalty[0] = 0.
    w = np.zeros(len(penalty))

    def value(u):
        z = X@u
        return (np.logaddexp(0., z)-y*z).sum()+.5*np.sum(penalty*u*u)

    for _ in range(60):
        p = sigmoid(X@w)
        g = X.T@(p-y)+penalty*w
        if abs(g).max() < 1e-7:
            return w
        step = np.linalg.solve((X.T*(p*(1-p)))@X+np.diag(penalty), g)
        a = 1.
        while value(w-a*step) > value(w)-.001*a*(g@step)+1e-10:
            a *= .5
            assert a > 1e-10
        w -= a*step
    raise ArithmeticError("no convergence")


def models(tr, day, y, x):
    X = np.array([t.features for t in tr], float)
    assert X.shape == (len(tr), 12)
    flags = {"H": X[:, :10], "P": X, "HX": np.c_[X[:, :10], x], "PX": np.c_[X, x]}
    pred = {label: np.full(len(y), np.nan) for label in (*flags, "zero", "one")}
    slopes = []
    for d in sorted(set(day)):
        test = day == d
        train = ~test
        for name, features in flags.items():
            avg, std = features[train].mean(0), features[train].std(0)
            std[std < 1e-10] = 1.
            design = np.c_[np.ones(len(tr)), (features-avg)/std]
            w = fit(design[train], y[train])
            p = sigmoid(design[test]@w)
            pred[name][test] = p
            if name == "PX":
                slopes.append(w[-1]/std[-1])
                for cue, key in [(0, "zero"), (1, "one")]:
                    cf = design[test].copy()
                    cf[:, -1] = (cue-avg[-1])/std[-1]
                    pred[key][test] = sigmoid(cf@w)
    assert np.allclose(np.where(x, pred["one"], pred["zero"]), pred["PX"])
    assert all(np.isfinite(v).all() for v in pred.values())
    groups = defaultdict(list)
    for i, t in enumerate(tr):
        groups[t.rec, t.a].append(i)
    mixed = 0
    pred["rot"] = np.empty(len(y))
    for ids in groups.values():
        f = x[ids].mean()
        mixed += len(ids)*int(0 < f < 1)
        pred["rot"][ids] = f*pred["one"][ids]+(1-f)*pred["zero"][ids]
        direct = np.mean([np.where(np.roll(x[ids], j), pred["one"][ids], pred["zero"][ids])
                          for j in range(len(ids))], axis=0)
        assert np.allclose(direct, pred["rot"][ids])
    print("raw X slope min max, mixed", min(slopes), max(slopes), mixed)
    return pred, slopes, mixed


def loss(y, p):
    return np.c_[(y-p)**2, -np.log(np.where(y, p, 1-p))]


def avg_dates(v, day, pick):
    return np.array([v[pick & (day == d)].mean(0) for d in sorted(set(day))
                     if sum(pick & (day == d)) >= 10])


def fmt(row):
    return " ".join("%+.8f" % n for n in row)


def score(tr):
    day = np.array([t.day for t in tr])
    y = np.array([t.y for t in tr], float)
    x = np.array([t.x for t in tr], float)
    follow = np.array([t.follow for t in tr])
    inactive = np.array([not t.active for t in tr])
    pred, slopes, mixed = models(tr, day, y, x)
    full = np.ones(len(tr), bool)
    gain = loss(y, pred["P"])-loss(y, pred["PX"])
    support = 0
    print("date X0 starts0 X1 starts1 Brier and log gain")
    for d in sorted(set(day)):
        sets = [(day == d) & (x == a) for a in (0, 1)]
        print(d, *(int(v) for z in sets for v in (z.sum(), y[z].sum())),
              fmt(gain[day == d].mean(0)))
        support += int(all(z.sum() >= 5 for z in sets))
    print("model Brier log, pooled Brier log")
    for name in ("H", "P", "HX", "PX", "rot"):
        losses = loss(y, pred[name])
        print(name, fmt(avg_dates(losses, day, full).mean(0)), fmt(losses.mean(0)))
    delta = avg_dates(gain, day, full)
    m = len(delta)
    post = np.random.default_rng(8419).integers(m, size=(10000, m))
    interval = np.percentile(delta[post].mean(1), [2.5, 97.5], axis=0)
    delete = (delta.sum(0)-delta)/(m-1)
    print("gain", m, fmt(delta.mean(0)), "positive", *(delta > 0).sum(0))
    print("interval", fmt(interval[0]), fmt(interval[1]))
    print("delete", fmt(delete.min(0)), fmt(delete.max(0)))
    sensitivity = []
    for k, pick in [("follow", follow), ("inactive", inactive)]:
        sub = avg_dates(gain, day, pick)
        sensitivity.append(sub[:, 0].mean())
        print(k, pick.sum(), len(sub), fmt(sub.mean(0)), "positive", *(sub > 0).sum(0))
    unknown = ~follow & (y == 0)
    alt = loss(np.ones(len(y)), pred["P"])-loss(np.ones(len(y)), pred["PX"])
    change = np.where(unknown, alt[:, 0]-gain[:, 0], 0.)
    print("missing zeros, fixed score bounds", unknown.sum(), fmt([
        avg_dates(gain[:, 0]+op(change, 0.), day, full).mean() for op in (np.minimum, np.maximum)]))
    enough = support >= 6 and min(y[x == a].sum() for a in (0, 1)) >= 20
    primary = (delta[:, 0].mean() >= .002 and interval[0, 0] > 0 and (delta[:, 0] > 0).mean() >= .7
               and delete[:, 0].min() > 0 and delta[:, 1].mean() > 0 and min(slopes) > 0)
    controls = mixed > len(y)/2 and sensitivity[0] > 0 and all(
        avg_dates(loss(y, pred[n])-loss(y, pred["PX"]), day, full)[:, 0].mean() > 0 for n in ("H", "rot"))
    print("both cues dates, support, primary, controls", support, bool(enough), bool(primary), bool(controls))


def main(code, path):
    src, data = clock.load(code, path, False)
    score(trials(src, data))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
