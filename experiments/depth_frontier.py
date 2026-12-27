"""Deletion sensitivity of the depth likeness in T-3834. See depth-frontier.md."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import lcm
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "two-sizes"), str(ROOT)]
import numpy as np
import sizes
from df_check import build, validate


def inputs():
    path = ROOT / "two-sizes" / "ranged.csv"
    assert sha256(path.read_bytes()).hexdigest() == (
        "216c70425b6ec663a3e021d9045aac382a5a07c68cdc4ce5265d18f2f15e375e")
    w = sizes.Whales("depth", path)
    z = w.plain()
    i, j = w.pairs(1, 45)
    top = z[i]*z[j]
    low = (z[i]**2 + z[j]**2) / 2
    assert len(j) == 1994 and len(set(j)) == 754 and np.all(low > 0)
    ri, rj, u, v = build(path)
    np.testing.assert_array_equal(i, ri)
    np.testing.assert_array_equal(j, rj)
    for a, b in [(top, u), (low, v)]:
        np.testing.assert_allclose(a, b, rtol=0, atol=1e-9)
    print("independent ordered pair and term checks passed", len(j), len(set(j)))
    return j, top, low, w.date[j]


def assess(data, drop, seed=42):
    j, top, low, date = data
    keep = np.ones(len(j), bool)
    keep[list(drop)] = False
    assert (~keep).sum() == len(drop)
    w = 1 / np.bincount(j[keep])[j[keep]]
    days, day = np.unique(date[keep], return_inverse=True)
    a = np.bincount(day, w*top[keep])
    b = np.bincount(day, w*low[keep])
    point = a.sum() / b.sum()
    draws = np.random.default_rng(seed).integers(len(a), size=(100000, len(a)))
    lo, hi = np.percentile(a[draws].sum(1)/b[draws].sum(1), [2.5, 97.5])
    loo = (a.sum()-a)/(b.sum()-b)
    print(f"seed {seed} drop {len(drop)} targets {len(set(j[keep]))} days {len(days)}",
          f"point {point:+.9f} interval {lo:+.6f} {hi:+.6f}",
          f"omit {loo.min():+.6f} ({days[loo.argmin()]}) {loo.max():+.6f} ({days[loo.argmax()]})")
    return np.array([point, lo, hi])


def examples(data):
    j, top, _, date = data
    order = np.argsort(-(1/np.bincount(j)[j]) * top, kind="stable")
    return (order[:100], order[date[order] != "20191105"][:100])


def reproduce(data):
    sorted_out, spared = examples(data)
    print("full")
    a = assess(data, [])
    print("sorted")
    b = assess(data, sorted_out)
    print("spare 20191105 then sort")
    c = assess(data, spared)
    assert round(a[0], 2) == .40
    assert round(b[0], 3) == .202
    assert np.array_equal(np.round(c, 3), [.245, .053, .434])


if __name__ == "__main__" and sys.argv[1] == "examples":
    reproduce(inputs())
