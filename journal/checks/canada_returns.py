"""T-4020: how much of the likeness could be one whale that came back and was read with another size? Own code, from the published table only.

    python3 canada_returns.py clear-trains.csv.gz      # canada_returns.txt. Table: experiments/pace-hours-canada of pull request 4020, SHA-256 a0cbb036...

Near pairs are a mixture: whales that came back, and different whales. How far two readings of ONE whale lie apart is taken from trains of one recording that follow each other,
how far two DIFFERENT ones lie apart from trains of one recorder 5 to 30 days apart. Some trains of one recording are of two whales in turn, and whales of one day may be of like size,
which makes the share of returns too large. But if a whale reads less steadily hours later than within a minute, it is too small: see the last lines. The surplus of nearly equal sizes among near pairs then gives the share of returns.
A returned whale is taken to be as alike to itself as trains of one recording with nearly equal size. Pairs weigh as in T-4020."""
import csv
import gzip
import sys

import numpy as np

R = list(csv.DictReader(gzip.open(sys.argv[1], "rt")))
f = lambda k: np.array([float(r[k]) for r in R])   # noqa: E731
name, rec = np.unique([r["recorder"] for r in R], return_inverse=True)
file = np.unique([r["file"] for r in R], return_inverse=True)[1]
h, size, start, end, y = f("hour"), f("spacing"), f("start"), f("end"), np.log(f("pace"))
ok = (f("jitter") < 0.045) & (f("pace") < 1.2) & (f("peak") > 5) & (f("peak") > 1.3 * f("second")) & (size > 2.2) & (size < 9)
rec, file, h, size, start, end, y = (v[ok] for v in (rec, file, h, size, start, end, y))
y = y - (np.bincount(rec, y) / np.bincount(rec))[rec]
rng = np.random.default_rng(0)


def pairs(lo, hi, most=None):
    I, J = [], []
    for r in range(len(name)):
        k = np.flatnonzero(rec == r)
        k = k[np.argsort(h[k], kind="stable")]
        for i in range(len(k)):
            j = np.arange(np.searchsorted(h[k], h[k[i]] + lo), np.searchsorted(h[k], h[k[i]] + hi))
            if most and len(j) > most:
                j = rng.choice(j, most, replace=False)
            I += [k[i]] * len(j)
            J += list(k[j])
    return np.array(I), np.array(J)


def like(i, j):
    n = np.bincount(np.r_[i, j], minlength=len(y))
    w = 1 / np.sqrt(n[i] * n[j])
    return (w * y[i] * y[j]).sum() / (w * (y[i] ** 2 + y[j] ** 2) / 2).sum()


near, days = pairs(0.5, 3.1), pairs(120, 720, 40)
one = np.array([(a, b) for x in np.flatnonzero(np.bincount(file) > 1) for k in [np.flatnonzero(file == x)] for n, a in enumerate(k) for b in k[:n]
                if min(end[a], end[b]) <= max(start[a], start[b])]).T
gap = lambda p: abs(size[p[0]] - size[p[1]])   # noqa: E731
cut = lambda p, m: (p[0][m], p[1][m])   # noqa: E731
print(f"{ok.sum()} trains, {len(near[0])} pairs 0.5 to 3.1 h apart, {len(one[0])} pairs of one recording, one after the other")
print("sizes apart by, ms   near pairs   5 to 30 days   one recording   likeness of near pairs, of one recording")
E = [0, 0.04, 0.08, 0.15, 0.3, 0.6, 1, 2, 7]
for a, b in zip(E, E[1:]):
    m, d, s = (((gap(p) >= a) & (gap(p) < b)) for p in (near, days, one))
    print(f"  {a:.2f} to {b:.2f}        {m.mean():6.1%}       {d.mean():6.1%}        {s.mean():6.1%}         {like(*cut(near, m)):+.2f}   {like(*cut(one, s)):+.2f}")
same = like(*cut(one, gap(one) < 0.15))
print(f"one whale is alike to itself by {same:+.2f} (one recording, sizes within 0.15 ms)")
for q in (0.04, 0.08, 0.15):
    n, d, s = ((gap(p) < q).mean() for p in (near, days, one))
    r = (n - d) / (s - d)
    print(f"returns by sizes within {q:.2f} ms: {r:.0%} of all near pairs")
    for x in (0.15, 0.3, 1.0, 2.0):
        m = gap(near) >= x
        c = r * (gap(one) >= x).mean() / m.mean()
        a = like(*cut(near, m))
        print(f"   pairs {x:.2f} ms or more apart: likeness {a:+.2f}, {c:.1%} of them could be one whale, which would give {c * same:.2f}. The others then have {(a - c * same) / (1 - c):+.2f}")
# how unsteadily would one whale have to read, hours later, for returns to make all of the likeness?
n, d, s = ((gap(p) < 0.15).mean() for p in (near, days, one))
a = like(*cut(near, gap(near) >= 0.15))
need = a / same * (gap(near) >= 0.15).mean()                                 # share of near pairs that are one whale read 0.15 ms or more apart
u = (n - d + need * d) / (n - d + need)                                      # from r (1 - u) = need and r (u - d) = n - d
print(f"For returns to make all of it, one whale would have to agree with itself within 0.15 ms in only {u:.0%} of cases (one recording: {s:.0%}), and {(n - d) / (u - d):.0%} of all near pairs would be returns")
