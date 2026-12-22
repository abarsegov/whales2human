"""Independent aggregate recount after the two duration tests. Same arguments."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
import math
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def load(source, file):
    assert sha256(source.read_bytes()).hexdigest() == "e75ddfc18e7f87fd19e6c8b1d512b35ccf25c47001977b8f7c2c178aab16c812"
    sys.path.insert(0, str(source.resolve().parent))
    import size_wait as sw
    assert Path(sw.__file__).resolve() == source.resolve()
    kept, _ = sw.one_view(sw.load(file, sw.S01_SHA))
    groups = defaultdict(list)
    with file.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["REC"] in kept:
                c = [D(0)]
                for i in range(1, int(float(r["nClicks"]))):
                    gap = D(r.get("ICI"+str(i)) or "0")
                    if gap <= 0:
                        break
                    c.append(c[-1]+gap)
                groups[r["REC"]].append((D(r["TsTo"]), r["Whale"], D(r["Duration"]), c))
    return {rec: (sw.date(rec), sorted(calls)) for rec, calls in groups.items()}


def count(groups):
    evidence = Counter()
    samples = []
    for day, calls in groups.values():
        for t, role, dur, clicks in calls:
            a = [(u, d) for u, r, d, _ in calls if r == role and u < t]
            b = [(u, d) for u, r, d, _ in calls if r != role and u < t]
            own = [d for u, d in a if d > 0 and u+d < t]
            typical = median([d.ln() for d in own]).exp() if len(own) >= 3 else None
            others = [u for u, r, d, _ in calls if r != role and u <= t+dur and u+d >= t]
            if dur > 0 and sum(r == role and d > 0 for u, r, d, _ in calls) >= 6 and others:
                evidence["overlap"] += 1
                if min(others) > t:
                    evidence["new"] += 1
                    assert not any(abs(u+d-t) <= D(".004") for u, d in a if d > 0)
                    if typical and dur > typical+D("1e-15"):
                        evidence["long"] += 1
                        for delay in (0, 150, 300):
                            evidence[delay] += int(any(typical+D("1e-15") < c < min(others)-t-D(delay)/1000
                                                       for c in clicks))
            if not typical or sum(u == t for u, *_ in calls) != 1:
                continue
            issue = typical + D(".2")
            if any(t < u <= t+issue+D("1e-15") for u, *_ in calls):
                continue
            starts = [u for u, r, *_ in calls if r != role and u > t]
            y = bool(starts and min(starts) <= t+issue+D(".5")+D("1e-15"))
            left = [c for c in clicks if c <= typical+D("1e-15")]
            x = any(typical+D("1e-15") < c <= issue+D("1e-15") for c in clicks)
            features = [math.log(typical), math.log(own[-1])]
            features += [math.log1p(min([30.]+[float(t-u) for u, d in prev])) for prev in (a, b)]
            features += [sum(u >= t-v for u, d in prev) for v in (5, 30) for prev in (a, b)]
            features += [bool(b), role == "1", len(left), max(left) > typical-D(".2")+D("1e-15"), x]
            samples.append((day, y, features))
    print("clock", dict(evidence))
    assert [evidence[k] for k in ["overlap", "new", "long", 0, 150, 300]] == [1447, 699, 342, 14, 5, 1]
    return samples


def refit(samples):
    dates, y, inputs = zip(*samples)
    dates, y, x = np.array(dates), np.array(y, float), np.array(inputs, float)
    print("forecast n events x joint", len(y), int(y.sum()), int(x[:, -1].sum()), int(y@x[:, -1]))
    assert (len(y), y.sum(), x[:, -1].sum(), y@x[:, -1]) == (1743, 106, 872, 51)
    means = []
    for d in sorted(set(dates)):
        hold = dates == d
        row = []
        for features in (x[:, :-1], x):
            sd = features[~hold].std(0)
            sd[sd == 0] = 1
            X = np.c_[np.ones(len(y)), (features-features[~hold].mean(0))/sd]

            def objective(w):
                z = X[~hold]@w
                loss = np.logaddexp(0., z).sum()-z@y[~hold]+5*w[1:]@w[1:]
                g = X[~hold].T@(expit(z)-y[~hold])
                g[1:] += 10*w[1:]
                return loss, g

            fit = minimize(objective, np.zeros(X.shape[1]), method="BFGS", jac=True, tol=1e-8)
            assert np.max(abs(fit.jac)) < 1e-4
            row.append(((expit(X[hold]@fit.x)-y[hold])**2).mean())
        means.append(row)
    ans = np.mean(means, axis=0)
    print("Brier", *ans)
    assert np.allclose(ans, [.04757379, .04774966], atol=1e-7, rtol=0.)


if __name__ == "__main__":
    refit(count(load(*map(Path, sys.argv[1:]))))
