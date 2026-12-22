"""Run-based forecast losses and label-withdrawal bounds, fixed #1116 clocks."""
import argparse
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from return_clicks import cohort, probe, read_clicks

NAMES = ("main", "narrow", "first", "minus", "plus")
REFERENCE = {"182": [-.005918, -.006832, .002783],
             "186": [-.008272, -.0018324, -.0018272]}


def fmt(*x):
    return " ".join(f"{v:.9f}" for v in x)


def range_gain(p, y, w, old=None):
    """Missing = -1. Change compares both clocks with the same outcome."""
    i = 3 if old is None else 1

    def calc(z, label, method):
        a, b = z[:, i], z[:, 2]
        if method == "square":
            return (a-label)**2-(b-label)**2
        return (a-b)*(a+b-2*label)

    def limits(method):
        values = []
        for bit in (0, 1):
            label = np.where(y < 0, bit, y)
            delta = calc(p, label, method)
            if old is not None:
                delta -= calc(old, label, method)
            values.append(w*delta)
        return tuple(f(*values).sum() for f in (np.minimum, np.maximum))

    answer = limits("square")
    np.testing.assert_allclose(answer, limits("factor"), atol=2e-14, rtol=0)
    return answer


def compare(m, day, old_rows, new_rows, models, observed, runs):
    keys = sorted(new_rows)
    assert all(k.startswith("sw17_") for k in keys)
    same = np.array([k in old_rows for k in keys])
    assert (len(keys), sum(same)) == {"182": (50, 42), "186": (72, 71)}[day]
    names = [k[5:] for k in keys]
    rows = [new_rows[k] for k in keys]
    old = m["predict"]([old_rows[k] for k in keys if k in old_rows], models)
    p = m["predict"](rows, models)
    w = m["replay"]["weights"](rows)
    v = m["replay"]["weights"]([r for r, keep in zip(rows, same) if keep])
    targets = np.array([m["KNOWN"].get(observed[k][2], -1) for k in names])
    result = np.array([runs[k] for k in names], dtype=int)

    def summary(label, y):
        lo, hi = range_gain(p, y, w)
        a, b = range_gain(p[same], y[same], v, old)
        print("range", day, label, sum(y < 0), sum(y[same] < 0), fmt(lo, hi, a, b))
        return hi, a, b

    check = summary("original", targets)
    np.testing.assert_allclose(check, REFERENCE[day], rtol=0, atol=.00000051)
    for name, consistent in (("main", result[:, 0] == targets),
                             ("every", np.all(result == targets[:, None], axis=1))):
        summary(name, np.where(consistent, targets, -1))
    if day == "182":
        which = [names.index("182a_"+k) for k in ("4", "25", "30")]
        assert np.all(same[which]) and np.all(targets[which] == -1)
        for bits in product([0, 1], repeat=3):
            temp = targets.copy()
            temp[which] = bits
            print("conditional", "".join(map(str, bits)),
                  fmt(*range_gain(p[same], temp[same], v, old)))

    for j, name in enumerate(NAMES):
        y = result[:, j]
        losses = (p-y[:, None])**2
        means = w@losses
        wearers = []
        for tag in sorted({r.b.tag for r in rows}):
            pick = [i for i, r in enumerate(rows) if r.b.tag == tag]
            wearers.append((losses[pick, 3]-losses[pick, 2]).mean())
        np.testing.assert_allclose(np.mean(wearers), means[3]-means[2], atol=1e-14)
        before = v@(old-y[same, None])**2
        after = v@losses[same]
        prev, curr = before[1]-before[2], after[1]-after[2]
        np.testing.assert_allclose(range_gain(p[same], y[same], v, old),
                                   curr-prev, atol=1e-14)
        print("run", day, name, sum(y), fmt(*means, means[3]-means[2],
              *wearers, prev, curr, curr-prev))


def main(args):
    observed = cohort(args)
    times = read_clicks(args.clicks, sorted({x[0] for x in observed.values()}))
    runs = {key: probe(times[tag], end)[2:7] for key, (tag, end, _, _) in observed.items()}
    m = runpy.run_path(str(args.scripts/"buzz_regular.py"))
    r = m["replay"]
    pairs = [r["marks"](args.archive, s) for s in r["origins"](args.minutes)]
    train = list(r["select"](pairs[1], "199", 153, 0, "train", False)[0].values())
    assert len(train) == 251
    models = [r["fit"](train, full) for full in (False, True)]
    for day in ("182", "186"):
        rows = [r["select"](s, day, 153, 0, day, False)[0] for s in pairs]
        compare(m, day, *rows, models, observed, runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("scripts", "archive", "minutes", "search", "clicks"):
        parser.add_argument(arg, type=Path)
    main(parser.parse_args())
