"""Distinguish support for any start and for one marked role on the same peaks."""
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind_start as b


def auc(scores, y):
    hits = y.astype(bool)
    n, m = int(sum(hits)), int(sum(~hits))
    assert n and m
    return (rankdata(scores)[hits].sum() - n*(n+1)/2)/(n*m)


def panels(stream, non, starts, inside, day):
    x, y, size, _, _ = b.panel(stream, non, starts, inside, day)
    va, labels, counts, _, _ = b.panel(stream, starts, starts, inside, day)
    assert np.array_equal(x, va)
    is_start = labels[0].astype(bool)
    assert not np.any(y[0, ~is_start])
    clips = [k for k, v in stream.items() if v["day"] == day]
    ids = np.repeat(np.arange(len(clips)), [len(stream[k]["peaks"]) for k in clips])
    per_clip = np.array([len(non[k]) for k in clips])
    assert per_clip.sum() == size[0] and len(ids) == len(x)
    return x, y, int(size[0]), is_start, counts[0], ids, per_clip


def scores(train, v):
    x, y, n, start, m, *_ = train
    ac, av = b.fit(x, start.astype(int), v)
    chosen = av >= b.rank(ac, start, m)[0]
    products = {"direct": b.fit(x, y[0], v)}
    role = {}
    for name, width in [("constant", 0), ("level", 4), ("conditional", 10)]:
        if width:
            _, both = b.fit(x[start, :width], y[0, start],
                            np.vstack((x[:, :width], v[:, :width])))
            q, r = np.split(expit(both), [len(x)])
        else:
            q = r = y[0, start].mean()
        products[name] = expit(ac)*q, expit(av)*r
        role[name] = r
    result = {model: (s, b.rank(fit, y[0], n)[0]) for model, (fit, s) in products.items()}
    return result, chosen, role["conditional"]


def evaluate(train, test):
    x, y, n, start, m, ids, counts = test
    models, chosen, role = scores(train, x)
    # This fit gets only the training labels and the prefix features of test peaks.
    y0 = y[0]
    print("marks matched any-alerts matched-starts matched-targets", n, sum(y0),
          sum(chosen), sum(start & chosen), sum(y0[chosen]))
    print("AUC conditional quiet", *(round(float(auc(col[start], y0[start])), 6)
                                    for col in (role, -x[:, 0])))
    ap = {}
    for name, (s, cut) in models.items():
        mask = s >= cut
        alarms = int(mask.sum())
        h, early, late = y[:, mask].sum(axis=1)
        p, r = h/max(1, alarms), h/n
        _, full, possible = b.rank(s, y0, n)
        ap[name] = [full]
        for i, num in enumerate(counts):
            take = ids != i
            ap[name].append(b.rank(s[take], y0[take], n-num)[1])
        print(name, "hits alerts shifts", h, alarms, early, late,
              "P R AP F1 at-train-cut", *(round(float(v), 6) for v in
                                          (p, r, full, 2*h/(alarms+n))),
              "possible", bool(possible))
        if name == "conditional":
            change = np.subtract(ap[name], ap["direct"])
            ok = h > max(early, late) and min(p, r) >= .5 and change[0] >= .05
            print("AP gain worst omission", round(float(change[0]), 6),
                  round(float(min(change[1:])), 6), "pass", bool(ok),
                  "TP missed by any binary", sum(y0[mask & ~chosen]),
                  "FP on other starts", sum(start & mask & (y0 == 0)),
                  "away from starts", sum(~start & mask))
    assert sum(y0[start]) == sum(y0)


if __name__ == "__main__":
    score, manifest, script, *paths = map(Path, sys.argv[1:])
    root = paths[0] if len(paths) == 1 else b.e.ea.Source(*paths)
    info = b.e.inventory(script, root, score, manifest)
    api, _, _, files, dates, _ = info
    data = b.targets(info, root)
    for phase in (0, 5*b.MS):
        stream = b.scan(files, dates, phase, api["detected"])
        groups = {day: panels(stream, *data, day) for day in sorted(set(dates.values()))}
        for day, test in groups.items():
            other, = (d for d in groups if d != day)
            print("phase and test", phase//b.MS, day)
            evaluate(groups[other], test)
