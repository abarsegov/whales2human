"""FL258. Hold relative weights fixed while restoring four missing histories."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prior
import shares
import check


def contrast(rows):
    # Extremal prior-minus-current error per unit borrowing.
    # After division the value on the first linear piece equals
    # the limit at zero, so its right endpoint suffices too.
    steps = {Q(1)}
    active = []
    for r, d, w, c, p in rows:
        if c != p:
            a, b = Q(r), Q(d)
            active.append((a, b, w*(p-c)))
            if b and 0 < a/b < 1:
                steps.add(a/b)
    values = [sum(w*(abs(r-u*d)-abs(r)) for r, d, w in active)/u for u in steps]
    slope = sum(w*(abs(d) if not r else (d if r < 0 else -d)) for r, d, w in active)
    assert min(values) <= slope <= max(values)
    total = sum(row[2] for row in rows)
    return min(values)/total, max(values)/total


def compare(rows, label):
    bounds = [contrast(r) for r in rows]
    lo, hi = min(a for a, _ in bounds), max(b for _, b in bounds)
    print(label, "prior minus current per share", "%.12f %.12f" % (float(lo), float(hi)))
    return lo, hi


def main(args):
    calls, depths = prior.read(args)
    pair = prior.cfg.PAIRS[1]
    rows, _ = prior.select(pair, calls, depths)
    assert len(rows) == 22 and pair[0] == "2014-04-24"
    current, past, common, *_ = prior.flags(rows)
    tags = np.array([r.recipient for r in rows])
    grid, ticks = prior.probes(rows, pair[-1])
    ticks = np.unique(ticks, axis=0)
    assert len(ticks) == 881
    residual, delta, _ = prior.arrays(rows, depths, ticks)
    source = np.flatnonzero(~common)
    assert len(source) == 4
    print("boundary rows and bits", [(rows[i].current.line, int(current[i])) for i in source])
    all_idx = np.arange(len(rows))
    good = np.flatnonzero(common)

    def pack(keep, first=False):
        _, starts, sizes, count = prior.weights(tags[keep], ticks[:, keep])
        return [[(float(residual[j, i]), float(delta[j, i]),
                  Q(1, int(count[j])*(1 if first else int(sizes[j, k]))),
                  int(current[i]), int(past[i])) for k, i in enumerate(keep)
                 if not first or starts[j, k]] for j in range(len(ticks))]
    full = pack(all_idx)
    regrouped = pack(good)
    compare(full, "full")
    compare([[r[i] for i in good] for r in full], "fixed")
    compare(regrouped, "rebuilt")
    compare(pack(good, True), "first")
    assert not any(shares.win(r)[0] for r in regrouped)
    necessary = set(source)
    feasible = []
    for k in range(5):
        for take in combinations(source, k):
            keep = sorted([*good, *take])
            results = []
            for j, r in enumerate(full):
                inputs = [r[i] for i in keep]
                valid = shares.win(inputs)[0]
                if valid:
                    if not results:
                        assert check.intervals(inputs) == valid
                    results.append((j, valid))
            if results:
                necessary.intersection_update(take)
                feasible.append(k)
            if k == 4:
                assert len(results) == 71
            print("added", k, [rows[i].current.line for i in take], "possible states", len(results))
    print("minimum", min(feasible), "necessary", sorted(rows[i].current.line for i in necessary))
    print("verified regrouped and full decisions, independent feasible examples")


if __name__ == "__main__":
    main(sys.argv[1:])
