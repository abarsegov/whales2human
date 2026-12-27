"""PT-03. Fixed matched rows. Change only the reference or the forecast ceiling."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from math import fsum
from pathlib import Path
import sys

import numpy as np
import posture_overlap as ov
import posture_transfer as pt
from posture_transfer import F, STEP


def rounded(v):
    return F(f"{v:.10f}")


def averages(x, case, drop=None):
    u, e, p, c = ov.windows(case)
    def mean(bounds):
        a, b = bounds
        return fsum(map(float, x[a:b]))/(b-a)
    before, prior, later = mean(p), mean(e), mean(c)
    keep = [i for i in range(*u) if drop is None or i not in drop]
    if drop is not None:
        assert len(keep) == 271
    ref = fsum(float(x[i]) for i in keep) / len(keep)
    is_own = case.state[0]
    base = (before + ref)/2 if is_own else before
    old = (prior + ref)/2 if is_own else prior
    d, y = later-base, before-old
    if drop is None:
        assert abs(d-case.residual) < 1e-10 and abs(y-case.earlier) < 1e-10
        assert (ref > before) == case.state[3]
    assert -1 <= base <= 1 and -1 <= old <= 1
    return d, y, 1-base, 1-old, ref > before


def gain(d, k):
    return 2 * min(k, max(0, d)) - k


def recover(reader, root):
    with redirect_stdout(StringIO()):
        panels = reader["reconstruct"](root)
    files = reader["inputs"](root)
    cohorts = {lag: ov.choices(reader, days, "measured") for lag, days in panels.items()}
    original, updated = {}, {}
    for tag in sorted(set().union(*cohorts.values())):
        s06 = reader["s06"]
        data = s06.loadmat(files[tag], repair=s06.ALL + ("posture",), blame="acc", squeeze_me=True)
        x = np.cos(data["pitch"]) * np.cos(data["roll"])
        for lag, dates in cohorts.items():
            for group in dates.get(tag, ()):
                for pair in group:
                    if pair in original:
                        continue
                    first, second = sorted(pair, key=lambda t: t.start)
                    def measure(drop):
                        t, c = [averages(x, v, drop if v == second else None) for v in pair]
                        return (rounded(t[0]-c[0]), rounded(t[1]-c[1]),
                                rounded(t[2]), rounded(t[3])), t[-1] == c[-1]
                    vals, matched = measure(None)
                    assert matched
                    original[pair] = vals
                    if tag == ov.DAY and lag == 0:
                        revised, ok = measure(range(*ov.windows(first)[3]))
                        updated[pair] = revised
                        print("later anchor is", "target" if second == pair[0] else "control",
                              "match retained", ok)
                        print("reference n D Y D-Y G L")
                        for n, (d, y, _, _) in ((300, vals), (271, revised)):
                            print(n, *(f"{float(v):.10f}" for v in
                                       (d, y, d-y, gain(d, STEP), gain(y, STEP))))
                        assert abs(float(vals[0]-vals[1]-revised[0]+revised[1])) <= 2e-10
        del data, x
    assert len(updated) == 1
    return cohorts, original, {**original, **updated}


def groups(dates, values):
    return [[(F(1, len(combo) * len(rows)), *values[pair]) for rows in combo for pair in rows]
            for combo in product(*dates.values())]


def score(row, h, direct=False):
    g = l = F(0)
    for w, d, y, a, b in row:
        if direct:
            g += w*(abs(d) - abs(d-min(h, a)))
            l += w*(abs(y) - abs(y-min(h, b)))
        else:
            g += w*gain(d, min(h, a))
            l += w*gain(y, min(h, b))
    return g-l, g


def bounded(rows):
    # Each row changes slope at a headroom limit or residual kink only.
    knots = sorted({F(0), STEP} | {v for row in rows for _, d, y, a, b in row
                                   for v in (a, b, min(a, d), min(b, y)) if v > 0})
    def check(h):
        result = [score(row, h) for row in rows]
        assert result == [score(row, h, True) for row in rows]
        return result

    ends = [[], []]
    left = check(knots[0])
    for x, z in zip(knots, knots[1:]):
        right = check(z)
        mid = check((x+z)/2)
        for u, v, m in zip(left, right, mid):
            assert all(a+b == 2*c for a, b, c in zip(u, v, m))
        for k, accepted in enumerate(ends):
            # Simultaneous strict inequalities: intersect half-lines.
            constraints = [(u[j], v[j]) for u, v in zip(left, right) for j in range(k+1)]
            if any(max(a, b) <= 0 for a, b in constraints):
                continue
            lo = max([x] + [x + (z-x)*a/(a-b) for a, b in constraints if a <= 0])
            hi = min([z] + [x + (z-x)*a/(a-b) for a, b in constraints if b <= 0])
            if lo >= hi:
                continue
            if accepted and accepted[-1][1] == lo == x and all(a > 0 for a, _ in constraints):
                lo = accepted.pop()[0]
            accepted.append((lo, hi))
        left = right
    assert check(knots[-1]+1) == left
    for k, accepted in enumerate(ends):
        if all(all(v > 0 for v in u[:k+1]) for u in left):
            assert accepted[-1][1] == knots[-1]
            accepted[-1] = accepted[-1][0], None
    return ends


def summary(label, rows):
    t, g = zip(*(score(row, STEP) for row in rows))
    print(label, len(rows), "G %.9f %.9f T %.9f %.9f" % (min(g), max(g), min(t), max(t)))
    for name, regions in zip(("T", "TG"), bounded(rows)):
        print(name, " ".join("(%s,%s)" % (a, b if b is not None else "inf")
                             for a, b in regions) or "empty")


def main(ref, data, more):
    if not __debug__:
        raise ValueError("Enable assertions")
    assert bounded([[(F(1), F(2), F(0), F(1), F(1))]]) == [[(F(0), None)]]*2
    assert bounded([[(F(1), F(0), F(1), F(1), F(1))]]) == [[], []]
    reader = pt.source(ref)
    choices, values, reduced = recover(reader, pt.Inputs(data, more))
    central = choices[0]
    raw = groups(central, values)
    assert len(raw) == 18
    by_target = {}
    for pool in central.values():
        for pairs in pool:
            for pair in pairs:
                caps = values[pair][2:]
                assert by_target.setdefault(pair[0].line, caps) == caps
    limit = min(min(v) for v in by_target.values())
    print("unique targets", len(by_target), "above one at .024 after earlier",
          *(sum(v[k] < STEP for v in by_target.values()) for k in range(2)))
    free = [[r[:3] for r in row] for row in raw]
    tg = pt.intervals(free)[1]
    assert tg == ((F(1066075603, 15000000000), F(7988911531, 30000000000)),)
    print("headroom %.10f any common feasible" % limit, any(a < limit for a, _ in tg))
    revised = groups(central, reduced)
    pt.assess("uncapped 271", [[r[:3] for r in row] for row in revised])
    summary("capped central", raw)
    for lag in (-1, 1):
        summary("capped shift " + str(lag), groups(choices[lag], values))
    summary("capped joint", sum((groups(v, values) for v in choices.values()), []))
    summary("capped omit", groups({k: v for k, v in central.items() if k != ov.DAY}, values))
    summary("capped 271", revised)
    print("Direct and piecewise checks agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
