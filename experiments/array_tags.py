"""Sensitivity of #1090 to disputed caller credits and date-wise recorder choice."""
import csv
import hashlib
import itertools
import math
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np


DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
# Additional possible conflicts from experiments/translator/replay.py, #207
MORE = {7565, 7656, 7567, 7658, 7568, 7659, 8525, 8619, 8527, 8621}
# Recover log errors from printed intervals in array-order-output.txt and #1090.
ARRAY = {
    "screened": (34, 294, .80109, 1.28686),
    "legs": (34, 294, .76072, 1.35515),
    "original": (61, 529, .799590, 1.281840),
}


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("wrong S19A CSV")
    by_day = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            day, month, year = r["Date"].replace("/", "-").split("-")
            month = {"מרץ": "03", "מאי": "05"}.get(month, month)
            stamp = (int(year), int(month), int(day))
            onset = Decimal(r["TsTo"]) * 10000
            assert int(onset) == onset
            gaps = [float(r["ICI" + str(k)] or 0) for k in range(1, 41)]
            mark = (int(float(r["codaNUM2018"])), r["Focal"], int(onset), int(float(r["nClicks"])), gaps)
            by_day[stamp][r["Tag"]].append(mark)
    marks = [m for views in by_day.values() for view in views.values() for m in view]
    assert len(by_day) == 14 and sum(map(len, by_day.values())) == 23
    assert len(marks) == 3933 and sum(m[1] == "1.0" for m in marks) == 1423
    assert MORE <= {r[0] for r in marks if r[1] == "1.0"}
    return by_day


def credits(data):
    disputed, unique, all_matches = set(), set(), set()
    for day, views in data.items():
        for x, y in itertools.combinations(views.values(), 2):
            a, b = (np.asarray([r[4] for r in z]) for z in (x, y))
            close = np.max(np.abs(a[:, None] - b), axis=2) < .002
            close &= np.equal.outer([r[3] for r in x], [r[3] for r in y])
            for i, j in zip(*np.where(close)):
                if x[i][1] == y[j][1] == "1.0":
                    ids = {x[i][0], y[j][0]}
                    all_matches.update(ids)
                    if close[i].sum() == close[:, j].sum() == 1:
                        unique.update(ids)
                        disputed.add(day)
    assert len(unique) == 92 and len(disputed) == 3 and unique.isdisjoint(MORE)
    print("dual credits", len(unique), "with manual", len(unique | MORE),
          "ambiguous included", len(all_matches | MORE))
    return disputed, unique, all_matches


def count(view, drop):
    # Columns are near, local and total including 60 s. Positive = wearer later.
    a = [r[2] for r in view if r[1] == "1.0" and r[0] not in drop]
    b = [r[2] for r in view if r[1] == "0.0"]
    delta = np.subtract.outer(np.asarray(a, dtype=int), np.asarray(b, dtype=int)).ravel()
    out = []
    for z in (abs(delta), -delta[delta < 0], delta[delta > 0]):
        n = ((z >= 1500) & (z < 10000)).sum()
        d = ((z >= 30000) & (z < 100000)).sum()
        out.append([n, d, (z <= 600000).sum()])
    return np.array(out)


def stats(rows):
    rows = rows[rows[:, 2] > 0]
    n, d, _ = rows.sum(axis=0)
    delete = (n - rows[:, 0]) * (7 / .85) / (d - rows[:, 1])
    assert len(rows) >= 2 and np.all(np.isfinite(delete)) and (delete > 0).all()
    v = n * (7 / .85) / d
    logs = np.log(delete)
    se = np.std(logs) * math.sqrt(len(logs) - 1)
    return np.array([n, d, len(rows), v, se, v * math.exp(-1.96 * se), v * math.exp(1.96 * se),
                     delete.min(), delete.max()])


def limits(est, name):
    n, d, lo, hi = ARRAY[name]
    value = n * (7 / .85) / d / .938
    width = math.log(hi / lo) / 3.92
    quotient = est[:, 3] / value
    mult = np.exp(1.96 * np.hypot(width, est[:, 4]))
    return np.stack([quotient, quotient / mult, quotient * mult], axis=1)


def fmt(x):
    return " ".join("%.6f" % a for a in x)


def run(data, label, drop, omit):
    # Put the most annotated view first. Even a tag with no pairs is an admissible choice.
    daily = [[count(v[t], drop) for t in sorted(v, key=lambda tag: (-len(v[tag]), tag))]
             for day, v in sorted(data.items()) if day not in omit]
    combinations = np.array(list(itertools.product(*daily)))
    print(label, len(combinations), "choices")
    for k, side in enumerate(("pooled", "wearer-first", "wearer-second")):
        e = np.stack([stats(rows[:, k]) for rows in combinations])
        print(side, "fixed", fmt(e[0]))
        print("range days,J,lower", fmt(e[:, [2, 3, 5]].min(0)), "/", fmt(e[:, [2, 3, 5]].max(0)))
        if k == 0:
            for name in ARRAY:
                q = limits(e, name)
                print(name, "fixed", fmt(q[0]), "range", fmt(q.min(0)), "/", fmt(q.max(0)),
                      "lower<=1", int((q[:, 1] <= 1).sum()))


def main(path):
    data = read(path)
    disputed, unique, all_matches = credits(data)
    print("fields near local days J logSE lo hi deletionMin deletionMax")
    for label, drop in [("parent", set()), ("credit-only", unique | MORE)]:
        full = np.array([sum(count(z, drop) for z in v.values()) for v in data.values()])
        if not drop:
            assert tuple(full.sum(0)[0, :2]) == (537, 3104)
            assert round(stats(full[:, 0])[4], 6) == .072317
        print(label, fmt(stats(full[:, 0])))
    run(data, "primary", unique | MORE, set())
    run(data, "omit-disputed-days", unique | MORE, disputed)
    run(data, "veto-ambiguous", all_matches | MORE, set())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
