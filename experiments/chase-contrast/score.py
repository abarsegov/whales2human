"""CCT29. A choice between marks with the estimated chance of ending unchanged."""

import argparse
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from math import fsum
from pathlib import Path
from statistics import mean
from types import ModuleType

GROUPS = tuple(range(6))
YEARS = (2005, 2017, 2017, 2019, 2019, 2019)
NAMES = ("shared", "to-mark", "to-other", "old-mark", "fixed", "fixed-old")
BASE, FIXED, OLD = 0, 4, 5


def source():
    path = Path(__file__).resolve().parents[1] / "brief-chase" / "score.py"
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != "905c80e60c3385a0db90965cb2ea1c6b0b504934b832540426e4752611b5e8e4":
        raise ValueError("parent scorer changed")
    module = ModuleType("brief_chase")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def device_shift(data):
    runs, minutes = data
    times = dict(minutes)
    times["259a"] = {t + 150000: v for t, v in minutes["259a"].items()}
    shifted = dict(runs)
    for k, items in runs.items():
        if k[0] == "259a":
            shifted[k] = [x._replace(start=x.start + 150000, end=x.end + 150000) for x in items]
    return shifted, times


def label(c):
    return 1 if c.transition else (2 if c.ended else 0)


def fit(cases, year=False):
    ordered = sorted(cases)
    split = YEARS if year else GROUPS
    bank = {g: [a for a in ordered if split[a.group] != split[g]] for g in GROUPS}
    rows = []
    for c in ordered:
        pool = bank[c.group]
        if len(pool) < 25:
            continue

        def distance(a):
            return fsum(abs(u - v) for u, v in zip(c.features, a.features))

        neighbors = sorted(pool, key=distance)[:25]
        counts = Counter(map(label, neighbors))
        p = tuple((counts[k] + 1) / 28 for k in range(3))
        h = p[1] + p[2]
        q = p[1] / h
        step = 0.1 * (c.short - mean(a.short for a in neighbors))
        stale = 0.1 * (c.stale - mean(a.stale for a in neighbors))

        def move(j, d):
            delta = max(-p[j], min(p[0], d))
            v = list(p)
            v[0] -= delta
            v[j] += delta
            return tuple(v)

        def fixed(d):
            updated = max(0, min(1, q + d))
            return (1 - h, h * updated, h * (1 - updated))

        forecasts = (p, move(1, step), move(2, step), move(1, stale), fixed(step), fixed(stale))
        for j, v in enumerate(forecasts):
            if min(v) < -1e-14 or abs(fsum(v) - 1) > 1e-14:
                raise ValueError("invalid forecast")
            if j >= FIXED and abs(v[1] + v[2] - h) > 1e-14:
                raise ValueError("end probability changed")
        rows.append((c, forecasts))
    return rows


def brier(p, y):
    return fsum((u - (j == y)) ** 2 for j, u in enumerate(p))


def parts(p, y):
    timing = 1.5 * (p[1] + p[2] - (y != 0)) ** 2
    contrast = 0.5 * (p[1] - p[2] - (y == 1) + (y == 2)) ** 2
    if abs(brier(p, y) - timing - contrast) > 1e-12:
        raise ValueError("decomposition")
    return timing, contrast


def scaled(p, y):
    return (p[1] / (p[1] + p[2]) - (y == 1)) ** 2


def buckets(rows):
    return {g: [(c, ps) for c, ps in rows if c.group == g] for g in sorted({c.group for c, _ in rows})}


def macro(groups, metric):
    return mean(mean(metric(c, ps) for c, ps in cases) for cases in groups.values() if cases)


def score(groups, i, fn=brier):
    return macro(groups, lambda c, ps: fn(ps[i], label(c)))


def expected(groups, truth, i):
    return macro(groups, lambda c, ps: fsum(
        prob * brier(ps[i], y) for y, prob in enumerate(ps[truth])
    ))


def nominal(rows, parent):
    g = buckets(rows)
    counts = (len(rows), sum(c.short for c, _ in rows), sum(c.ended for c, _ in rows),
              sum(c.transition for c, _ in rows))
    if counts != (398, 63, 129, 74) or len(g) != 6:
        raise ValueError(("margins", counts))
    print("cases short ends marked", *counts)
    reference = (0.41136421, 0.41136153, 0.41476652, 0.41074166)
    losses = [score(g, i) for i in range(6)]
    if any(abs(u - v) > 1e-8 for u, v in zip(losses, reference)):
        raise ValueError(("parent mismatch", losses))
    print("model        Brier      timing      contrast     gain     timing-gain   contrast-gain")
    for i, name in enumerate(NAMES):
        t, z = [score(g, i, lambda p, y: parts(p, y)[j]) for j in (0, 1)]
        if i == BASE:
            t0, z0 = t, z
        print(f"{name:10}", *(f"{v: .9f}" for v in
                              (losses[i], t, z, losses[0] - losses[i], t0 - t, z0 - z)))
    e = {k: [(c, ps) for c, ps in items if c.ended] for k, items in g.items()}
    print("group  n short ends marked short-ends  shared      fixed       fixed-old    gain")
    adequate = wins = 0
    for k, items in g.items():
        subset = {k: items}
        short = sum(c.short for c, _ in items)
        marked = sum(c.transition for c, _ in e[k])
        adequate += len(items) >= 10 and short >= 2 and 0 < marked < len(e[k])
        a, b, d = (score(subset, j) for j in (BASE, FIXED, OLD))
        wins += a > b
        print(parent.GROUPS[k][:3], len(items), short, len(e[k]), marked,
              sum(c.short for c, _ in e[k]), *(f"{v: .9f}" for v in (a, b, d, a-b)))
    cond = [score(e, i, scaled) for i in (BASE, FIXED, OLD)]
    print("conditional groups shared fixed fixed-old", sum(bool(v) for v in e.values()),
          *(f"{v:.9f}" for v in cond))
    gain = losses[BASE] - losses[FIXED]
    print("groups adequate wins relative-gain-pct", adequate, wins, f"{100*gain/losses[BASE]:+.6f}")
    print("expected-if shared-loss fixed-loss relative-gain-pct")
    for truth in (BASE, FIXED):
        base, alt = [expected(g, truth, j) for j in (BASE, FIXED)]
        print(NAMES[truth], f"{base:.9f} {alt:.9f} {100*(base-alt)/base:+.6f}")

    def delta(ps, y):
        return brier(ps[BASE], y) - brier(ps[FIXED], y)

    flips = [gain + (delta(ps, 3-label(c)) - delta(ps, label(c))) / (len(g)*len(g[k]))
             for k, cases in e.items() for c, ps in cases]
    print("worst gain after one type flip", f"{min(flips):+.9f}")
    return dict(support=adequate >= 5, magnitude=gain >= .01 * losses[BASE],
                groups=wins >= 5, stale=losses[FIXED] < losses[OLD],
                conditional=cond[1] < min(cond[0], cond[2]), flip=min(flips) > 0)


def stress(name, rows, required):
    g = buckets(rows)
    if not g:
        print(name, "no predictions")
        return False
    a, b, c = [score(g, j) for j in (BASE, FIXED, OLD)]
    print(f"{name:13} {len(rows):3} {len(g)} {a:.9f} {b:.9f} {c:.9f} {a-b:+.9f}")
    return len(g) == required and b < a


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    parent = source()
    with redirect_stdout(StringIO()):
        data = parent.load()
        cases = list(parent.issues(data, 0))
    rows = fit(cases)
    if args.cases:
        print(json.dumps([dict(group=c.group, b=c.b, time=c.time, rows=c.rows, label=label(c),
                               short=c.short, stale=c.stale, pred=ps) for c, ps in rows]))
        return
    gates = nominal(rows, parent)
    print("scenario      n groups shared fixed fixed-old gain")
    for name, offset, source_data in (("B-5s", -5000, data), ("B+5s", 5000, data),
                                      ("259a+150s", 0, device_shift(data))):
        with redirect_stdout(StringIO()):
            shifted = list(parent.issues(source_data, offset))
        gates[name] = stress(name, fit(shifted), 6)
    gates["year"] = stress("year", fit(cases, year=True), 6)
    for k in GROUPS:
        name = "omit-" + parent.GROUPS[k][:3]
        gates[name] = stress(name, fit(c for c in cases if c.group != k), 5)
    print("failed", *(k for k, passed in gates.items() if not passed))
    print("verdict", "under-supported" if not gates["support"] else
          "exploratory lead" if all(gates.values()) else "no robust gain")


if __name__ == "__main__":
    main()
