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


class Bound:
    def __init__(self, data):
        self.j, top, low, self.date = data
        groups = {}
        for k, t in enumerate(self.j):
            groups.setdefault(t, []).append(k)
        self.groups = list(groups.values())
        assert all(len(set(self.date[g])) == 1 for g in self.groups)
        ratios = [float(x).as_integer_ratio() for x in list(top) + list(low)]
        scale = max(b for a, b in ratios)  # binary denominators are powers of two
        nums = [a*(scale//b) for a, b in ratios]
        n = len(top)
        self.a, self.b = nums[:n], nums[n:]
        self.L = lcm(*range(1, max(map(len, self.groups)) + 1))
        self.unit = self.L * scale
        assert min(self.b) > 0

    def evaluate(self, removed):
        a = b = 0
        for g in self.groups:
            keep = [k for k in g if k not in removed]
            if keep:
                w = self.L // len(keep)
                a += sum(self.a[k] for k in keep) * w
                b += sum(self.b[k] for k in keep) * w
        assert b > 0
        return Fraction(a, b)

    def solve(self, r, cap, mode="free"):
        # Each state is the minimum for EXACTLY that many omissions so far.
        num, den = r.numerator, r.denominator
        z = [a*den - b*num for a, b in zip(self.a, self.b)]
        best = [0]
        path = []
        for group in self.groups:
            g = sorted(group, key=z.__getitem__)
            n = len(g)
            limit = n - int(mode == "keep-all-targets")
            if mode == "spare" and self.date[g[0]] == "20191105":
                limit = 0
            costs = [0] * (n+1)
            running = 0
            for k, ix in enumerate(g, 1):
                running += z[ix]
                costs[n-k] = running * (self.L // k)
            size = min(cap+1, len(best)+limit)
            val = [None]*size
            how = [0]*size
            for d in range(min(limit, cap)+1):
                for u in range(min(len(best), size-d)):
                    test = best[u] + costs[d]
                    if val[u+d] is None or test < val[u+d]:
                        val[u+d], how[u+d] = test, d
            path.append((g, how))
            best = val

        def witness(total):
            used = set()
            for g, how in reversed(path):
                d = how[total]
                used.update(g[len(g)-d:])
                total -= d
            assert total == 0
            return used
        return best, witness

    def minimum(self, cap, mode="free", exact=False):
        r = Fraction(1)
        for ix in range(1, 100):
            f, witness = self.solve(r, cap, mode)
            k = cap if exact else min(range(len(f)), key=f.__getitem__)
            removed = witness(k)
            trial = self.evaluate(removed)
            assert len(removed) == k and trial <= r
            if f[k] == 0:
                assert trial == r
                return trial, removed, ix
            assert f[k] < 0 and trial < r
            r = trial
        raise AssertionError("no certificate")


def fixtures():
    rng = np.random.default_rng(383402)
    for _ in range(8):
        j = np.array([1, 1, 1, 2, 2, 3, 4, 4])
        x, y = rng.normal(size=(2, len(j)))
        obj = Bound((j, x*y, (x*x+y*y)/2, np.where(j == 2, "20191105", "d")))
        table = [(set(s), obj.evaluate(set(s))) for k in range(5)
                 for s in combinations(range(len(j)), k)]
        for mode in ("free", "spare", "keep-all-targets"):
            def ok(s):
                if mode == "spare":
                    return s.isdisjoint({3, 4})
                if mode == "keep-all-targets":
                    return all(set(g)-s for g in obj.groups)
                return True
            for eq in (False, True):
                direct = min(v for s, v in table if ok(s) and (not eq or len(s) == 4))
                assert obj.minimum(4, mode, eq)[0] == direct
    print("48 optima agree exactly with exhaustive enumeration")


def emit(label, removed):
    print(label, "zero-based indices in sizes.py pairs order")
    print(*sorted(removed))


def certify(data):
    fixtures()
    obj = Bound(data)
    r, s, it = obj.minimum(100)
    eq, se, _ = obj.minimum(100, exact=True)
    assert r <= eq
    print("at most", len(s), "passes", it, "ratio", r, "exact minimum cost 0")
    print("exactly 100", f"{float(eq):+.12f}", "same set", s == se)
    check = validate(*data[:3], float(r))
    assert abs(check) < 1e-9
    print("second minimum transformed sum within 1e-9 of zero")
    point = assess(data, s)
    assert abs(point[0] - float(r)) < 1e-12
    emit("point optimum", s)
    print("omissions per later date")
    print(*[f"{day}={n}" for day, n in sorted(Counter(data[3][list(s)]).items())])
    for q in [Fraction(7, 100), Fraction(0)]:
        f, witness = obj.solve(q, 339)
        k = next((i for i, z in enumerate(f) if z <= 0), None)
        if k is None:
            print("threshold", q, "requires more than 339")
            continue
        assert k and min(f[:k]) > 0
        u = witness(k)
        assert obj.evaluate(u) <= q
        prev = min(f[:k]) / (obj.unit * q.denominator)
        current = f[k] / (obj.unit * q.denominator)
        print("threshold", q, "first at", k, "transformed minimum before / at",
              f"{prev:+.9f}", f"{current:+.9f}", "witness ratio", f"{float(obj.evaluate(u)):+.9f}")
        for budget, target in [(k-1, prev), (k, current)]:
            assert abs(validate(*data[:3], float(q), budget) - target) < 1e-9
        emit("threshold witness", u)


if __name__ == "__main__" and sys.argv[1] == "bound":
    certify(inputs())


def intervals(data):
    obj = Bound(data)
    for label, drop in zip(("sorted", "review"), examples(data)):
        print(label)
        for seed in (42, 3834):
            assess(data, drop, seed)
    for mode in ("free", "spare", "keep-all-targets"):
        print(mode)
        ratio, drop, _ = obj.minimum(100, mode)
        assert len(drop) <= 100
        if mode == "spare":
            assert "20191105" not in data[3][list(drop)]
        if mode == "keep-all-targets":
            assert all(set(g)-drop for g in obj.groups)
        for seed in (42, 3834):
            estimate = assess(data, drop, seed)
            assert abs(estimate[0]-float(ratio)) < 1e-12
        if mode != "free":
            emit("constrained point optimum", drop)


if __name__ == "__main__" and sys.argv[1] == "intervals":
    intervals(inputs())
