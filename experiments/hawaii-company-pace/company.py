"""Do companies of sperm whales off Hawaii differ in click pace, beyond the number of whales? plan.md

    python3 company.py table.csv

Score, chance and intervals are those of ../pacific-pace/score.py: 1 if two whales heard together always share a pace, 0 if they are as different as
whales of other encounters. A day of an encounter counts by its number of pairs up to five. Whole encounters are drawn for the interval."""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pacific-pace"))
import score as Q

PART = 0.4                                             # share of steady intervals among the clicks of a line, less is a mixture of whales
SMALL = (2.5, 5.0)                                     # ms, pulse spacing of females and young whales


def read(path):
    d = Q.read([path])
    r = list(csv.DictReader(open(path)))
    clicks, steady = (np.array([int(x[k]) for x in r]) for k in ("clicks", "steady"))
    d["count"] = np.array([(d["file"] == f).sum() for f in d["file"]])                             # all lines of the window
    d["good"] = steady >= PART * clicks
    d["pitch"] = np.array([float(x["pitch"]) for x in r])
    return d


def without(d, k, y, *columns):
    """Take columns out of y with a straight line, every day of an encounter counted once"""
    i = np.unique(d["day"][k], return_inverse=True)[1]
    r = np.sqrt(1 / np.bincount(i)[i])[:, None]
    X = np.c_[np.ones(len(k)), np.array([c[k] - c[k].mean() for c in columns]).T]
    b = np.linalg.lstsq(X * r, y[k] * r[:, 0], rcond=None)[0]
    out = y.copy()
    out[k] = y[k] - X @ b
    return out, b[1:]


def later(d, k, lo, hi):
    """Two whales with company of one encounter, heard lo to hi hours apart"""
    return np.array([(i, j) for i in k for j in k if i < j and d["encounter"][i] == d["encounter"][j] and lo <= abs(d["hour"][i] - d["hour"][j]) < hi], int).reshape(-1, 2)


def main(path):
    d = read(path)
    p = Q.pairs(d)
    p = p[d["good"][p].all(1)]
    k, y = np.unique(p), np.log(d["pace"])
    z = Q.centred(d, k, y)
    print(f"{path}: {len(y)} lines, {d['good'].sum()} whales, {len(k)} with company, {len(np.unique(d['encounter'][k]))} encounters")

    def score(name, z, p):
        if len(p) < 2:
            return print(f"  {name:42s} {len(p)} pairs, too few")
        s, v = Q.line(name, d, z, p), Q.strangers(d, z, p)
        if s is not None:
            print(f"  {'    whales of other encounters':42s} {v.mean():+.2f}  95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")

    print("With a vote")
    r, b = without(d, k, y, np.log(d["count"]))
    score("1. together, number of whales taken out", Q.centred(d, k, r), p)
    small = (d["clear"] == 1) & (d["spacing"] > SMALL[0]) & (d["spacing"] < SMALL[1])
    q = p[small[p].all(1)]
    score("2. together, both small", Q.centred(d, np.unique(q), y), q)
    score("3. half an hour to two hours apart", z, later(d, k, 0.5, 2))
    print("Without a vote")
    score("together, as it is", z, p)
    print(f"      pace {2 ** b[0] - 1:+.0%} when the number doubles")
    if len(p) < 3:
        return
    for name, c in (("noise and loudness", ("noise", "loud")), ("pitch", ("pitch",))):
        Q.line(name + " taken out", d, Q.centred(d, k, without(d, k, y, *(d[x] for x in c))[0]), p)
    q = p[(d["pace"][p] < 1.2).all(1)]
    Q.line("both faster than 1.2 s", d, Q.centred(d, np.unique(q), y), q)
    Q.line("two hours apart or more", d, z, later(d, k, 2, 99))
    for e in np.unique(d["encounter"][k]):
        m = k[d["encounter"][k] == e]
        c = m[d["clear"][m] == 1]
        print(f"    {e:9s} {len(m):4d} whales, {np.median(d['count'][m]):3.0f} at once, pace {' '.join(f'{x:.2f}' for x in np.percentile(d['pace'][m], [25, 50, 75]))} s, pitch {np.median(d['pitch'][m]):.1f} kHz, "
              f"spacing {np.median(d['spacing'][c]) if len(c) else np.nan:.1f} ms ({len(c)})")


if __name__ == "__main__":
    main(sys.argv[1])
