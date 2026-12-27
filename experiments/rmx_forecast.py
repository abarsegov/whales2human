"""RMX-02. Retrospective prefix forecast with linked unit holdouts."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from math import log1p
import sys
from typing import NamedTuple

import numpy as np
import gqa_benchmark as base
from role_mixture import GROUPS
import rmx_check

HALF = Decimal("0.5")
LABELS = {t: g for g, ts in GROUPS.items() for t in ts}


def early(row):
    # Once a required click is unavailable the rest of the prefix is censored.
    out = [0, 0, .5, .5]
    elapsed = Decimal(0)
    for j in range(2):
        try:
            gap = Decimal(row["ICI"+str(j+1)])
        except (InvalidOperation, ValueError):
            break
        if not gap.is_finite() or gap <= 0 or elapsed+gap > HALF:
            break
        elapsed += gap
        out[j] = 1
        out[j+2] = float(elapsed)
    return tuple(out)


def history(prev, t):
    """Features at t before reading the new credit. Times relative to t."""
    n = len(prev)
    prior = (1+sum(v for s, v in prev))/(2+n)
    last = prev[-1][1] if n else 0
    before = prev[-2][1] if n >= 2 else 0

    def seconds(x):
        return log1p(min(60, float(x)))

    def since(credit):
        return seconds(next((t-s for s, v in reversed(prev) if v == credit), 60))

    gap = seconds(t-prev[-1][0] if n else 60)
    old = seconds(prev[-1][0]-prev[-2][0] if n >= 2 else 60)
    change = sum(x[1] != y[1] for x, y in zip(prev, prev[1:]))
    rate = (1+change)/(2+max(0, n-1))
    return (log1p(n), prior, last, before, int(n == 0), int(n < 2),
            gap, old, since(0), since(1), rate)


class Data(NamedTuple):
    tag: np.ndarray
    unit: np.ndarray
    credit: np.ndarray
    target: np.ndarray
    context: np.ndarray
    added: np.ndarray
    clicks: np.ndarray

    def subset(self, mask):
        return Data(*(x[mask] for x in self))


def panel(path):
    blocks = base.read(path)
    raw = defaultdict(list)
    by_time = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag, t = row["Tag"][2:], Decimal(row["TsTo"])
            raw[tag].append(t)
            by_time[tag, t] = row
    allowed = set()
    for tag, times in raw.items():
        times.sort()
        for j, t in enumerate(times):
            if j+1 == len(times) or times[j+1]-t > HALF:
                allowed.add((tag, t))
    entries = []
    for tag, block in blocks:
        prev = []
        for j, (t, bit) in enumerate(block):
            who = int(bit)
            if (tag, t) in allowed:
                f = history(prev, t)
                extra = (who, who*f[1], who*f[2], who*f[6])
                clicks = early(by_time[tag, t])
                outcome = int(block[j+1][1]) if j+1 < len(block) else 2
                entries.append((tag, LABELS.get(tag, "?"), who, outcome, f, extra, clicks))
            prev.append((t, who))
    data = Data(*(np.array(x) for x in zip(*entries)))
    ref = rmx_check.triggers(path)
    for tag in base.TAGS:
        z = data.subset(data.tag == tag)
        counts = key(z)+key(z.subset(z.credit == 0))+tuple(z.clicks[z.credit == 0, :2].sum(axis=0))
        assert counts == ref[tag]
    assert np.isfinite(data.context).all()
    assert (data.clicks[:, 1] <= data.clicks[:, 0]).all()
    assert not (data.clicks[:, 2] > data.clicks[:, 3]).any()
    return data.subset(data.unit != "?")


def key(data):
    return tuple(np.bincount(data.target, minlength=3))


def weights(tags):
    # Each represented group, date within group, and row within date gets equal weight.
    n = Counter(tags)
    count = Counter(LABELS[t] for t in n)
    w = np.array([1/(len(count)*count[LABELS[t]]*n[t]) for t in tags])
    assert abs(w.sum()-1) < 1e-10
    return w


def forecast(X, y, tags, units, verify=False):
    preds = np.full(len(y), np.nan)
    means = np.full(len(y), np.nan)
    for group in GROUPS:
        test = units == group
        train = ~test
        assert set(units[train]) == set(GROUPS)-{group} and test.any()
        assert not set(tags[train]) & set(tags[test])
        w = weights(tags[train])
        mu = w @ X[train]
        scale = np.maximum(.1, np.sqrt(w @ ((X[train]-mu)**2)))
        z = (X-mu)/scale
        fit = z[train]
        p = w @ y[train]
        k = X.shape[1]
        coef = np.linalg.solve((fit.T*w) @ fit+.02*np.eye(k), fit.T @ (w*(y[train]-p)))
        raw = p+z[test] @ coef
        if verify:
            # Check with an augmented least-squares fit including an unpenalized intercept.
            x = np.column_stack((np.ones(len(y)), z))
            aug = np.vstack((np.sqrt(w[:, None])*x[train], np.sqrt(.02)*np.eye(k+1)[1:]))
            rhs = np.concatenate((np.sqrt(w)*y[train], np.zeros(k)))
            alt = np.linalg.lstsq(aug, rhs, rcond=None)[0]
            assert np.max(np.abs(x[test] @ alt-raw)) < 1e-9
        preds[test] = raw.clip(0, 1)
        means[test] = p
    assert np.isfinite(preds).all()
    return preds, means


def compare(d, outside, add=None, planted=None, verify=False):
    if outside:
        assert not d.credit.any()
    y = (d.target == 1).astype(float) if planted is None else planted
    if add is None:
        add = d.clicks if outside else d.added
    left, m = forecast(d.context, y, d.tag, d.unit, verify)
    right, _ = forecast(np.column_stack((d.context, add)), y, d.tag, d.unit, verify)
    return (np.column_stack((m, left, right))-y[:, None])**2


def summary(d, losses, show=False):
    res = {}
    for label in ["all", *GROUPS, *base.TAGS]:
        if label == "all":
            use = np.ones(len(losses), dtype=bool)
        else:
            use = d.unit == label if label in GROUPS else d.tag == label
        if not use.any():
            continue
        z = d.subset(use)
        mean, base_loss, new_loss = weights(z.tag) @ losses[use]
        res[label] = (mean, base_loss, new_loss, base_loss-new_loss)
        if show:
            print(label, len(z.tag), *key(z), " ".join("%.8f" % x for x in res[label]))
    return res


def report(path):
    data = panel(path)
    for outside in (False, True):
        d = data.subset(data.credit == 0) if outside else data
        print("outside early clicks" if outside else "all current credit")
        print("set n next0 next1 end mean base extended gain")
        scores = summary(d, compare(d, outside, verify=True), True)
        m, b, c, gain = scores["all"]
        print("passes gain, groups, mean", gain >= .005, all(scores[g][3] > 0 for g in GROUPS), c < m)
    no_single = data.subset(data.tag != "114a")
    print("extra diagnostic all without 114a gain", "%.8f" % summary(no_single, compare(no_single, False))["all"][3])
    print("PASS trigger and censor counts, linked folds and augmented ridge checks")


if __name__ == "__main__":
    report(sys.argv[1])
