"""REF29-02. Delete complete raw days, including days without forecasts.

The geometry is fixed. A deletion can make a reference unsupported, never
make an unsupported one available. Hence a subset of the original candidate
indices suffices. All values and source shares are recomputed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections import Counter

import numpy as np
import cases
from cases import F
from crossed import moments, results, from_cases, DIAGONAL

DEV = "2018-2019"


def day_key(x):
    stem, date = x["recording"].split(".")[:2]
    return x["site"] + stem + date[:8]


class Curves:
    def __init__(self):
        rows = [x for x in cases.rows(DEV) if x["depth"]]
        self.site = np.array([x["site"] for x in rows])
        self.days = np.array([day_key(x) for x in rows])
        self.distance = np.array([float(x["range"]) / 1000 for x in rows])
        self.depth = np.array([float(x["depth"]) for x in rows])

    def fit(self, drop):
        def curve(p):
            ok = (self.site == p) & (self.days != drop)
            assert len(np.unique(self.distance[ok])) >= 3
            return np.polyfit(self.distance[ok], self.depth[ok], 2)
        return {p: curve(p) for p in ("ble", "sav", "wil")}


def expand(c, field):
    if not c:
        return np.array([], dtype=int), np.array([], dtype=int)
    group = np.repeat(np.arange(len(c)), [len(x.sources[field]) for x in c])
    return group, np.concatenate([x.sources[field] for x in c]).astype(int)


def reduce(n, g, v):
    keep = np.isfinite(v)
    g, v = g[keep], v[keep]
    size = np.bincount(g, minlength=n)
    mean = np.bincount(g, v, minlength=n) / np.maximum(size, 1)
    var = np.bincount(g, (v - mean[g])**2, minlength=n) / np.maximum(size, 1)
    return mean, var, size > 0


def previous(v, i, m):
    last = v[i, m-1]
    first = np.where(m >= 2, v[i, m-2], np.nan)
    return np.where(np.isfinite(first + last), (first + last) / 2,
                    np.where(np.isfinite(last), last, first))


class Table:
    def __init__(self, name):
        self.name = name
        v, _, _, _, rec, site = cases.data(name)
        self.v = v
        self.r = np.full_like(v, np.nan)
        self.days = np.array([s + r.split(".")[1][:8] for s, r in zip(site, rec)])
        hour = F.stamp(rec)
        self.prior = ((site[:, None] == site[None, :])
                      & (hour[None, :] < hour[:, None] - 1e-6)
                      & (hour[None, :] >= hour[:, None] - 720)).astype(float)
        self.stations = np.array([s.split("AMAR")[0] for s in site])
        key = {}
        for x in cases.rows(name):
            i = key.setdefault((x["recording"], x["whale"]), len(key))
            m = int(x["minute"])
            if m < 30 and x["depth"]:
                self.r[i, m] = float(x["range"]) / 1000
                assert self.days[i] == day_key(x)
        assert np.array_equal(np.isfinite(v), np.isfinite(self.r))
        self.cases = list(cases.build(name, "A"))
        self.i = np.array([c.key[1] for c in self.cases], dtype=int)
        self.m = np.array([c.key[2] for c in self.cases], dtype=int)
        self.rec, self.day = rec[self.i], self.days[self.i]
        self.c_group, self.j = expand(self.cases, 0)
        self.e_group, self.h = expand(self.cases, 1)

    def inputs(self, drop, curves):
        v = self.v.copy()
        if curves is not None:
            for p, poly in curves.items():
                loc = self.stations == p
                v[loc] -= np.polyval(poly, self.r[loc])
        if drop and self.name == DEV:
            v[self.days == drop] = np.nan
        n = np.isfinite(v).sum(1)
        whole = np.nansum(v, 1) / np.maximum(n, 1)
        prior_n = self.prior @ (n > 0).astype(float)
        center = (self.prior @ whole) / np.maximum(prior_n, 1)
        center[(prior_n < 5) | (n == 0)] = np.nan
        v -= center[:, None]
        whole -= center
        i, m = self.i, self.m
        past = previous(v, i, m)
        change = np.where(m >= 2, v[i, m-1] - v[i, m-2], np.nan)
        # Reverse the minute axis to get the following pair with the same rule.
        outcome = previous(v[:, ::-1], i, 29 - m)
        cg, eg = self.c_group, self.e_group
        c, cv, cok = reduce(len(m), cg, previous(v, self.j, m[cg]))
        e, ev, eok = reduce(len(m), eg, whole[self.h])
        ok = np.isfinite(past) & np.isfinite(outcome) & cok & eok
        mean = np.column_stack((past, np.nan_to_num(change), e, c, outcome))
        return self.rec[ok], self.day[ok], mean[ok], np.column_stack((ev, cv))[ok]


def pool(tables, drop, curves):
    x = [t.inputs(drop, curves) for t in tables]
    rec, day, mean, var = (np.concatenate(arrays) for arrays in zip(*x))
    labels, m = moments(rec, day, mean, var)
    return len(day), labels, m


def fit(x, y):
    g, beta = results(x.sum(0, keepdims=True), y.sum(0, keepdims=True))
    return np.r_[g[0], beta[0, 1]]


def checkbase(kind, training, testing):
    x = from_cases(cases.roster("development", kind))
    y = from_cases(cases.roster("test", kind))
    for (days, q), (n, actual, v), total in ((x, training, 698), (y, testing, 1551)):
        assert n == total and np.array_equal(days, actual)
        np.testing.assert_allclose(v, q, atol=1e-6, rtol=1e-10)
    np.testing.assert_allclose(fit(x[1], y[1])[[0, 3]], DIAGONAL[kind], rtol=0, atol=5e-6)


def audit():
    curves = Curves()
    dev = [Table(DEV)]
    test = [Table(name) for name in F.FILES["test"][0]]
    days = sorted(set(curves.days))
    fitted = Counter(dev[0].day)
    assert len(days) == 103 and len(fitted) == 18 and set(fitted) <= set(days)
    out, stats = {}, {}
    base_train, base_test = {}, {}
    for drop in [""] + days:
        out[drop] = {}
        for kind, poly in (("A", None), ("B", curves.fit(drop))):
            tr = pool(dev, drop, poly)
            te = base_test["A"] if drop and kind == "A" else pool(test, "", poly)
            n, dates, x = tr
            nt, _, y = te
            assert n <= 698 - fitted[drop] and nt == 1551
            if not drop:
                checkbase(kind, tr, te)
                base_train[kind], base_test[kind] = tr, te
            _, original, before = base_train[kind]
            fitted_only = fit(before[original != drop], base_test[kind][2])
            out[drop][kind] = (fit(x, y), fitted_only, n)
            stats[drop] = (fitted[drop], 698 - fitted[drop] - n, n, len(dates))
        assert out[drop]["A"][2] == out[drop]["B"][2]
    return days, fitted, out, stats


def show(days, fitted, out, stats):
    print("Raw development day removals. Percent of OE squared error removed by adding C.")
    groups = {"forecast": [d for d in days if fitted[d]], "context": [d for d in days if not fitted[d]]}
    for kind in ("A", "B"):
        base = out[""][kind][0]
        for group, keys in groups.items():
            for mode in range(2 if group == "forecast" else 1):
                v = np.array([out[d][kind][mode] for d in keys])
                for j in (0, 3):
                    diff = v[:, j] - base[j]
                    i = np.argmax(abs(diff))
                    print(kind, group, ["raw", "fit-only"][mode], ["RR", "DD"][j == 3],
                          f"min {v[:, j].min():+.6f} max {v[:, j].max():+.6f}",
                          f"largest {keys[i]} {diff[i]:+.6f} pp",
                          f"reversals {(base[j]*v[:, j] < 0).sum()}/{len(keys)}",
                          f"at least 1pp {(abs(diff) >= 1).sum()}")
    for label, keys in groups.items():
        extra = [stats[d][1] for d in keys]
        print(label, "days causing extra loss", np.count_nonzero(extra), "maximum additional lost", max(extra))
    print("day direct extra targets fitted-days",
          " ".join(f"{k}_{m}_{v}" for k in "AB" for m in ("raw", "fit") for v in ("RR", "RD", "DR", "DD", "betaD")))
    for d in [""] + days:
        print(d or "intact", *stats[d], *(f"{z:+.9f}" for k in "AB" for v in out[d][k][:2] for z in v))


if __name__ == "__main__":
    show(*audit())
