"""Deterministic date-dependent stress test for T-91. Do not treat hidden labels as data."""
from collections import defaultdict
from dataclasses import replace
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, median
import runpy
import sys

refit = runpy.run_path(str(Path(__file__).with_name("midpoint_retraining.py")))
clamp, minimum = refit["clamp"], refit["minimum"]


def augment(pool, labels):
    updated = defaultdict(list, {k:list(v) for k, v in pool.items()})
    for g, y in labels.items():
        assert g.y is None and minimum(g) <= y <= 500000
        updated[g.k].append(replace(g, y=y))
    return updated


def scenario(a, t, pool, unknown, donor, high, induced):
    labels = {g:(500000 if high else minimum(g)) for g in unknown
              if g.k == 5 and g.b.day == donor}
    initial = augment(pool, labels) if induced else pool
    for g in unknown:
        if g in labels:
            continue
        h = a["predict"](g, initial[g.k])
        labels[g] = g.p if h is None else round(clamp(g, (3*F(h)+2*g.x)/4))
    assert len(labels) == 48
    completed = augment(pool, labels)
    daily = defaultdict(list)
    for g in t:
        h = a["predict"](g, completed[g.k])
        # A separate ordering and unrounded median provide a direct check.
        z = sorted((refit["rank"](g, c), c.y) for c in completed[g.k] if c.b.day != g.b.day)
        if len(z) < 5:
            assert h is None
            continue
        h2 = clamp(g, median([F(y) for _, y in z[:15]]))
        assert h2 == h
        y = labels.get(g, g.y)
        moved = clamp(g, (3*h2+2*g.x)/4)
        reverse = clamp(g, (5*h2-2*g.x)/4)
        daily[g.b.day].append([abs(y-q)-abs(y-moved) for q in (h2, reverse, g.p)])
    assert sum(map(len, daily.values())) == 186
    means = [[mean(col) for col in zip(*daily[d])] for d in sorted(daily)]
    hvec = [row[0] for row in means]
    flips = sum(sum(v for v, b in zip(hvec, bits) if b) <= 0 for bits in product((0, 1), repeat=7))
    print(donor, "high" if high else "low", "induced" if induced else "original",
          *[round(float(mean(col))/1000, 6) for col in zip(*means)],
          round(float((sum(hvec)-max(hvec))/6)/1000, 6), flips)
    if mean(hvec) >= 2000:
        print("witness daily", [round(float(v)/1000, 6) for v in hvec])


if __name__ == "__main__":
    filename = Path(__file__).with_name("midpoint.py")
    assert refit["sha256"](filename.read_bytes()).hexdigest() == (
        "ce479d05205f925801ce70bac2c994ec65a6a5b5d724059e760fe1206472a16d")
    a = runpy.run_path(str(filename))
    t, pool = a["opportunities"](list(a["read_calls"](Path(sys.argv[1]))))
    unknown = [g for g in t if g.y is None]
    print("donor, direction, assignment, gains/history/reverse/repeat ms, minimum after deletion, sign count")
    for d in sorted({g.b.day for g in unknown if g.k == 5}):
        for high, induced in product((False, True), repeat=2):
            scenario(a, t, pool, unknown, d, high, induced)
