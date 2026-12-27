"""FP-02. Earlier split on an integer-ms grid preserving the original links."""
from dataclasses import replace
from decimal import Decimal as D
from fractions import Fraction
from itertools import accumulate
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np

import fourth_scalar
import fourth_position as fp

MS = D(".001")
EDGE = D(".002000000001")
LO, HI = D(".015"), D(".600")
GRID = frozenset(range(-585, 586))


def change(mark, shift):
    a, b, c, d = mark.gaps
    return replace(mark, gaps=(a, b, c+shift*MS, d-shift*MS))


def at_four(mark):
    return mark.start + sum(mark.gaps[:3])


def inside(gaps):
    return all(LO <= t <= HI for t in gaps[-2:])


def clipped(lo, hi):
    return set(range(max(-585, ceil(lo/MS)), min(585, floor(hi/MS))+1))


def allowed(model, pair, streams):
    """Intersect constraints. Each extra link or collision excludes a closed interval."""
    if any(not inside(c.gaps) for c in pair):
        return {0}
    domain = set(GRID)
    for i, mark in enumerate(pair):
        a, b, c, d = mark.gaps
        domain &= clipped(max(LO-c, d-HI), min(HI-c, d-LO))
        # Each of the last three comparisons is an affine strict inequality.
        for intercept, slope in ((d-c, -2), (b+c-a-d, 2), (b+d-a-c, -2)):
            domain = {n for n in domain if (intercept+slope*n*MS > 0) == (intercept > 0)}
        for r in streams[1-i]:
            if r.line == pair[1-i].line or len(r.gaps) != 4 or min(r.gaps) <= 0:
                continue
            j, k, u, v = r.gaps
            if max(abs(a-j), abs(b-k)) > EDGE:
                continue
            touch = clipped(max(u-c, d-v)-EDGE, min(u-c, d-v)+EDGE)
            domain = domain & touch if 0 in touch else domain - touch
        anchor = at_four(mark)
        for r in streams[i]:
            if r.line == mark.line:
                continue
            for t in accumulate(r.gaps, initial=r.start):
                z = t-anchor
                if abs(z) <= 587*MS:
                    touch = clipped(z-2*MS, z+2*MS)
                    domain = domain & touch if 0 in touch else domain - touch
    assert 0 in domain
    return domain


def audit(model, pair, streams, domain):
    """Independently enumerate shifts with the parent's exact predicates."""
    flags, same = model["flags"], model["ctx"]["same"]
    def shape(m, others):
        return {r.line for r in others if len(r.gaps) == 4 and
                min(r.gaps) > 0 and same(m, r)}
    def coincidences(m, stream):
        return {(r.line, j) for r in stream if r.line != m.line
                for j, t in enumerate(accumulate(r.gaps, initial=r.start))
                if abs(t-at_four(m)) <= D(".002")}
    def signature(p):
        return [(m.start, m.end, flags(m.gaps), shape(m, [r for r in streams[1-i]
                 if r.line != p[1-i].line]+[p[1-i]]), coincidences(m, streams[i]))
                for i, m in enumerate(p)]
    sig = signature(pair)
    # No valid shift can change either initial gap or exceed 585 ms.
    local = []
    for i, m in enumerate(pair):
        others = [r for r in streams[1-i] if r.line != pair[1-i].line and len(r.gaps) == 4
                  and min(r.gaps) > 0 and all(abs(a-b) <= EDGE
                                             for a, b in zip(m.gaps[:2], r.gaps[:2]))]
        clicks = [t for r in streams[i] if r.line != m.line
                  for t in accumulate(r.gaps, initial=r.start) if abs(t-at_four(m)) <= D(".587")]
        local.append((others, clicks))
    def accept(n):
        if not n:
            return True
        if not all(inside(m.gaps) for m in pair):
            return False
        for i, m in enumerate(pair):
            alt = change(m, n)
            if not inside(alt.gaps) or flags(alt.gaps) != flags(m.gaps):
                return False
            others, clicks = local[i]
            if any(same(m, r) != same(alt, r) for r in others):
                return False
            if any((abs(t-at_four(m)) <= 2*MS) != (abs(t-at_four(alt)) <= 2*MS)
                   for t in clicks):
                return False
        return True
    assert domain == {n for n in GRID if accept(n)}
    def check(n):
        modified = tuple(change(m, n) for m in pair)
        assert signature(modified) == sig and same(*modified)
    return check


def closest(mark, ref, domain):
    c, d = map(Fraction, mark.gaps[-2:])
    u, v = map(Fraction, ref.gaps[-2:])
    aim = 1000*((c+d)*u/(u+v)-c)
    best = min(domain, key=lambda n: (abs(n-aim), abs(n), n))
    distance = abs(aim-best)
    ordered = sorted(domain, key=lambda n: (abs(n), n))
    assert best == min(ordered, key=lambda n: abs((c+Fraction(n, 1000))/(c+d)-u/(u+v)))
    return best, distance <= Fraction(1, 2), aim


def candidates(model, root, records):
    tags = model["ctx"]["markers"](root)
    byline = {m.line: group for group in tags.values() for m in group}
    choices, spaces, aims, near = [], [], [], []
    for pair, ref in records:
        streams = [byline[m.line] for m in pair]
        domain = allowed(model, pair, streams)
        validate = audit(model, pair, streams, domain)
        shift, reached, aim = closest(pair[1], ref[1], domain)
        validate(shift)
        spaces.append(sorted(domain))
        choices.append(shift)
        near.append(reached)
        aims.append(float(aim))
    sizes = list(map(len, spaces))
    print("grid sizes min median max, frozen, ineligible gaps", min(sizes), np.median(sizes),
          max(sizes), sizes.count(1), sum(any(not inside(m.gaps) for m in p) for p, _ in records))
    print("unchanged, median absolute shift ms, within 0.5 ms", choices.count(0),
          np.median(np.abs(choices)), sum(near))
    print("third 078 target ms %.6f chosen, allowed min max count" % aims[2],
          choices[2], min(spaces[2]), max(spaces[2]), sizes[2])
    return choices, spaces


def main(source, parent, csv, mat):
    if not __debug__:
        raise ValueError("Enable assertions")
    root = fp.Inputs(csv, mat)
    runner, model, _, data, records = fp.get_panel(source, parent, root)
    dates, x, m, signs, j, y = (data[k] for k in (1, 2, 3, 4, 6, 8))
    choices, spaces = candidates(model, root, records)
    weights, motion = .5**(data[16]/5), signs[1]*m[:, 6]
    def feature(i, n):
        c, d = change(records[i][0][1], n).gaps[-2:]
        return (np.log(float(d)/float(c))-weights[i]*data[10][i, 3])*motion[i]
    z0 = x[:, 3]*motion
    z1 = np.array([feature(i, n) for i, n in enumerate(choices)])
    truth = y[:, 8]
    actual, missing = fp.fit(runner, model, dates, j, y, z0, z0)
    assert not missing
    error = {"actual": 1000*abs(actual-truth), "speed": 1000*abs(j[:, 8]-truth)}
    assert round(fp.gains(dates, error["actual"], np.ones(len(dates), bool)).mean(), 2) == 60.49
    current = [list(map(float, change(pair[1], n).gaps))
               for (pair, _), n in zip(records, choices)]
    previous = [list(map(float, ref[1].gaps)) for _, ref in records]
    # The fixed fit sees original training rows, edited test rows only.
    original = [list(map(float, pair[1].gaps)) for pair, _ in records]
    for label, train in (("matched", z0), ("matched-refit", z1)):
        pred, missing = fp.fit(runner, model, dates, j, y, train, z1)
        assert not missing
        for day in fp.DAYS:
            patched = [c if label == "matched-refit" or d == day else a
                       for a, c, d in zip(original, current, dates)]
            scalar = fourth_scalar.predict(dates.tolist(), patched, previous,
                                           weights.tolist(), motion.tolist(), j.tolist(),
                                           y.tolist(), "actual", False)
            np.testing.assert_allclose(pred[dates == day], np.asarray(scalar)[dates == day],
                                       rtol=0, atol=fp.TOL)
        error[label] = 1000*abs(pred-truth)
        checks = []
        for n in spaces[2]:
            alternate = z1.copy()
            alternate[2] = feature(2, n)
            test, _ = fp.fit(runner, model, dates, j, y, train, alternate)
            checks.append(test[2])
        assert abs(checks[spaces[2].index(choices[2])]-pred[2]) < fp.TOL
        differences = 1000*abs(np.asarray(checks)-truth[2])
        print(label, "ties vs actual", int(sum(abs(pred-actual) <= fp.TOL)),
              "focus min selected max absolute error mm",
              fp.fmt([min(differences), error[label][2], max(differences)]),
              "focus prediction span mm %.6f" % (1000*np.ptp(checks)))
    # Every tested alternative has the original four flags on both copies.
    passed = fp.report(dates, error, np.ones(len(dates), bool))
    print("support and gain criteria", bool(passed))
    print("Both grids, full signatures, nearest choices and 136 scalar forecasts agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
