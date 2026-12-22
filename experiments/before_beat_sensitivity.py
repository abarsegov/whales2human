"""Paired response injections on the unchanged before-beat design."""
import importlib.util
import math
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("forecast", Path(__file__).with_name("before_beat.py"))
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
tests = [("H", "E"), ("G", "GE")]


def check(rows):
    d, _, y, x = f.arrays(rows)
    assert (len(y), y.sum(), len(set(d)), x[:,8].sum(), x[:,9].sum()) == (2456, 337, 14, 76, 136)
    original = f.score(rows)
    gain = [f.gain(original, a, b).mean() for a,b in tests]
    assert np.allclose(gain, [.00041660, .00008923], rtol=0, atol=5.1e-9)
    print("Original panel and gains reproduced. Positive early slopes in held-date fits:")
    for key in ["E", "GE"]:
        slopes = [f.predict(x[d!=date], y[d!=date], x[d==date], f.LIB[key])[1] for date in sorted(set(d))]
        print(key, sum(s > 0 for s in slopes), "of", len(slopes))


def decision(data, date_masks, non061, can_pass, u, v):
    d, _, y, x = data
    # Exposure counts and both-state date support never decrease under these injections.
    if not can_pass:
        return False
    for subset in [non061, *date_masks]:
        ds = d[subset]
        delta = []
        for date in sorted(set(ds)):
            test = subset & (d == date)
            train = subset & ~test
            losses = []
            for key in (u, v):
                pred, _ = f.predict(x[train], y[train], x[test], f.LIB[key])
                losses.append(((y[test]-pred)**2).mean())
            delta.append(losses[0]-losses[1])
        if np.mean(delta) <= 0:
            return False
    return True


def assess(data, base, added, masks, non061):
    d, tags, y, x = data
    new_y = y.copy()
    new_y[added] = 1
    rows = [(row[0],row[1],bool(yi),row[3]) for row, yi in zip(base,new_y)]
    allfits = f.score(rows)
    res = []
    for u,v in tests:
        delta = f.gain(allfits, u, v)
        ok = (delta.mean() >= .001 and 2*sum(delta > 0) > len(delta) and allfits[v][2] > 0)
        passed = decision((d, tags, new_y, x), masks, non061, ok, u, v)
        res.extend([delta.mean(), int(passed)])
    return [sum(added), *res]


def interval(s, n):
    if n == 1:
        return ""
    z = 1.95996398454
    a = (s + .5*z*z)/(n+z*z)
    b = z*math.sqrt(s*(1-s/n) + .25*z*z)/(n+z*z)
    return f" Wilson [{max(a-b,0):.3f}, {min(a+b,1):.3f}]"


def main(root):
    rows = f.build(root)
    check(rows)
    data = f.arrays(rows)
    d, tags, y, x = data
    non061 = tags != "sw061b"
    masks = [d != dd for dd in sorted(set(d)) if not np.array_equal(d != dd, non061)]
    rng = np.random.default_rng(20261222)
    draws = rng.random((100, len(rows)))
    for p in [.20, .50, 1.]:
        for col, name in [(8,"A only"), (9,"Any")]:
            out = []
            for draw in draws[:1 if p == 1 else 100]:
                added = (draw < p) & (y == 0) & (x[:,col] == 1)
                out.append(assess(data, rows, added, masks, non061))
            mat = np.array(out)
            print(f"{name} p={p:.2f}, mean added {mat[:,0].mean():.2f}")
            for i, (u,v) in zip([1,3], tests):
                values = mat[:,i]
                s = int(mat[:,i+1].sum())
                print(f"{u}-{v} median {np.median(values):+.8f}, at least .001 {(values >= .001).sum()},"
                      f" pass {s}/{len(out)}" + interval(s, len(out)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
