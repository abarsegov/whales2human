"""Test whether the pulse pause predicts start timing without looking at later clicks."""
from bisect import bisect_left, bisect_right
from fractions import Fraction
import math
from pathlib import Path
import runpy
import sys

import numpy as np

may = runpy.run_path(str(Path(__file__).with_name("may_origin.py")))
origin, Model = may["origin"], may["Model"]


def last_before(seq, t):
    pos = bisect_left(seq, t)
    return seq[pos - 1] if pos else None


def prefix(calls, e, t, unit):
    latest = max((v for seq in calls if seq[0] > e
                  if (v := last_before(seq, t)) is not None), default=None)
    return (latest is not None and 4 * (t - latest) >= unit and t - latest < 2 * unit,
            latest is not None and 4 * (t - latest) < unit)


def self_test():
    # Same observed prefix, different future. Only the oracle knows the eventual end.
    one = [(1, 2, 3)]
    two = [(1, 2, 3, 5)]
    assert prefix(one, 0, 4, 4) == prefix(two, 0, 4, 4) == (True, False)
    assert one[0][-1] < 4 < two[0][-1]
    assert prefix([(1, 2, 3, 4)], 0, 4, 4) == (True, False)
    assert prefix([(2, 3)], 0, 11, 4) == (False, False)
    assert prefix([(2, 3)], 2, 4, 4) == (False, False)
    assert prefix([(1, 3), (2, 4)], 0, 5, 8) == (False, True)


def design(data, local=False):
    api, iv, other, own = data
    u = api["U"]
    calls = {k: sorted(series) for k, series in api["series"].items()}
    starts = {k: [s[0] for s in series] for k, series in calls.items()}
    for k, v in other.items():
        assert sorted(v) == sorted((s[0], s[-1]) for s in calls[k])
    rs = api["risk_sets"](iv, local=local)
    at, dates, rows = [], [], []
    for i, candidates, elapsed in rs:
        at.append(len(rows))
        dates.append(iv[i]["date"])
        for j in [i] + [r for r in candidates if r != i]:
            tag = iv[j].get("stem", iv[j]["tag"])
            e = iv[j]["E"]
            t = e + elapsed
            on, self_ends = starts[tag], own[tag]
            fresh = calls[tag][bisect_right(on, e):bisect_left(on, t)]
            q, active = prefix(fresh, e, t, u)
            # Recompute both flags without the binary-search cut or final-click label.
            seen = [p for s in fresh for p in s if p < t]
            check = max(seen) if seen else None
            assert q == (check is not None and u <= 4 * (t - check) < 8 * u)
            assert active == (check is not None and 4 * (t - check) < u)
            # Compare with the actual last marked clicks, holding the active veto fixed.
            oracle = not active and any(u <= 4 * (t - s[-1]) < 8*u for s in fresh)
            o1, o2, o3 = (bisect_right(on, t - h*u) for h in (1, 2, 3))
            history = math.log1p(o2 - bisect_right(on, t - 60*u))
            w = math.log1p(bisect_left(self_ends, t) - bisect_right(self_ends, t - 60*u))
            # Record ties/future clicks only for the retrospective information audit.
            later = [s[-1] for s in fresh if check is not None and check in s]
            rows.append((q, history, w, bisect_left(on, t) > o1, active,
                         o1 > o2, o2 > o3, oracle, t in later, any(z > t for z in later)))
    x, at, dates = np.asarray(rows, float), np.array(at), np.array(dates)
    assert len(at) == sum(v["event"] for v in iv)
    return x, at, dates


def support(data):
    x, at, dates = data
    counts = np.diff(np.r_[at, len(x)])
    for d in np.unique(dates):
        mask = dates == d
        z = x[:, 0]
        varying = (np.maximum.reduceat(z, at) != np.minimum.reduceat(z, at))
        print(d, "n", mask.sum(), "varying", varying[mask].sum(),
              "Q observed", int(z[at][mask].sum()),
              "expected", round((np.add.reduceat(z, at)/counts)[mask].sum(), 6))
    for tag, v in [("Q only", x[:, 0] > x[:, 7]), ("oracle only", x[:, 0] < x[:, 7])]:
        print(tag, "rows and starts", v.sum(), v[at].sum())


def models(data, extra=False):
    x, at, dates = data
    used = x[:, :7 if extra else 5]
    return Model(used, at), Model(used[:, 1:], at), dates


def train(data, extra=False):
    full, base, days = models(data, extra)
    gain, deleted = [], []
    for day in np.unique(days):
        tr = days != day
        bf, bn = full.fit(tr), base.fit(tr)
        delta = (full.logp(bf) - base.logp(bn))[~tr]
        deleted.append(bf[0])
        gain.append(delta)
        print("S19A", day, "gain", round(delta.mean(), 9), "omit HR", round(math.exp(bf[0]), 6))
    include = np.ones(len(days), bool)
    bf, bn = full.fit(include), base.fit(include)
    se = np.sqrt((len(gain)-1) * np.var(deleted))
    print("S19A fit", bf, bn)
    print("S19A HR, 95%", np.exp(bf[0]), np.exp(bf[0] + np.array([-1,1]) * 1.96*se),
          "per start", np.concatenate(gain).mean(), "per date", np.mean([g.mean() for g in gain]))
    return bf, bn


def transfer(data, locked, extra=False):
    full, base, days = models(data, extra)
    delta = full.logp(locked[0]) - base.logp(locked[1])
    for day in np.unique(days):
        print("May", day, "mean gain", delta[days == day].mean())
    print("May pooled", delta.mean())


if __name__ == "__main__":
    self_test()
    args = list(map(Path, sys.argv[1:]))
    s19 = design(origin["input465"](*args[:3]))
    assert len(s19[1]) == 959
    support(s19)
    locks = [train(s19, extra) for extra in (False, True)]
    inputs = may["may"](*args[3:])[1:]
    for local in (False, True):
        print("May local", local)
        sample = design(inputs, local)
        assert len(sample[1]) == 234
        support(sample)
        for extra, params in zip((False, True), locks):
            print("extra onset bands", extra)
            transfer(sample, params, extra)
