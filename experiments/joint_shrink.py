"""Post hoc bounds 019bfbad. Same command arguments as joint_minute.py."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joint_minute as jm


def replay(rows):
    g, tag, t, inputs, y, z = [np.array(v) for v in zip(*rows)]
    x, flag = inputs[:, :-4], inputs[:, -4]
    baseline, cue, own = np.zeros((3, len(g), 4))
    for k in jm.GROUPS:
        tr, te = g != k, g == k
        q = jm.logistic(x[tr], flag[tr])(x[te])
        p, r, b = jm.estimate(np.c_[x, flag], y, z, tr, te)
        baseline[te] = jm.table(p, r, b)
        cue[te] = jm.table(p, r, b + np.log(2)*(flag[te]-q))
        own[te] = jm.table(*jm.estimate(x[:, :16], y, z, tr, te))
    return g, tag, flag, 2*y+z, baseline, cue, own


def bound(w, ratio, linear, penalty):
    def slope(a):
        return w @ (ratio/(1+a*ratio))

    def loggain(a):
        return w @ np.log1p(a*ratio)

    def eventgain(a):
        return w @ (a*linear - a*a*penalty)

    dlog, dbs = slope(0), w @ linear
    eps = 1e-6
    assert abs((loggain(eps)-loggain(-eps))/(2*eps)-dlog) < 1e-8
    assert abs((eventgain(eps)-eventgain(-eps))/(2*eps)-dbs) < 1e-8
    if dlog <= 0:
        a = 0.
    elif slope(1) >= 0:
        a = 1.
    else:
        lo, hi = 0., 1.
        for _ in range(55):
            mid = (lo+hi)/2
            if slope(mid) > 0:
                lo = mid
            else:
                hi = mid
        a = (lo+hi)/2
    b = np.clip(dbs/(2*(w @ penalty)), 0., 1.) if w @ penalty > 0 else 0.
    assert loggain(a) + 1e-12 >= max(0., loggain(1))
    assert eventgain(b) + 1e-12 >= max(0., eventgain(1))
    return [dlog, dbs, a, loggain(a), b, eventgain(b), loggain(1), eventgain(1)]


def run(rows):
    g, tag, flag, cell, baseline, cue, own = replay(rows)
    index = (np.arange(len(g)), cell)
    full = np.ones(len(g), bool)
    w = jm.weights(tag, full)
    lead = w @ np.log(baseline[index]/own[index])
    print("constant over own %.9f" % lead)
    print("columns logSlope eventSlope logWeight logBest eventWeight eventBest logFull eventFull")
    for name, use in [("everywhere", full), ("positives", flag == 1)]:
        print(name)
        ratio = use*(cue[index]/baseline[index]-1)
        change = use*(cue[:, 3]-baseline[:, 3])
        linear, penalty = 2*change*((cell == 3)-baseline[:, 3]), change**2
        yes = []
        for key in (None, *jm.GROUPS):
            weight = w if key is None else jm.weights(tag, g == key)
            s = bound(weight, ratio, linear, penalty)
            print(key or "pooled", " ".join("%+.9f" % x for x in s))
            if key is None:
                print("over own model full %+.8f best %+.8f" % (lead+s[6], lead+s[3]))
                if name == "everywhere":
                    assert round(s[6], 7) == -.0013618 and round(s[7], 7) == -.0004879
            else:
                yes.append(bool(min(s[:2]) > 0))
        print("both slopes positive", yes, "allow one deletion", sum(yes) >= 3)
        if name == "positives":
            good = np.log1p(ratio)
            assert round(jm.weights(tag, use) @ good, 7) == .0017622
            for k in range(4):
                hit = use & (cell == k)
                print("cell %d%d n %d log %+.9f event %+.9f" %
                      (*divmod(k, 2), hit.sum(), w @ (good*hit), w @ ((linear-penalty)*hit)))
            print("full score by minute %+.9f original weights %+.9f positive-only normalized %+.9f" %
                  (good.mean(), w @ good, jm.weights(tag, use) @ good))


if __name__ == "__main__":
    run(jm.select(*jm.read(*map(Path, sys.argv[1:])), False))
