"""PT-04. Check the one trimmed, capped exception across the original offsets."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from itertools import pairwise
import sys

import numpy as np
import posture_range as pr
from posture_range import pt, ov, F, STEP


def check_row(row, both):
    def values(h):
        result = pr.score(row, h, direct=True)
        return result if both else result[:1]
    knots = sorted({F(0)} | {v for _, d, y, a, b in row for v in (d, y, a, b) if v > 0})
    cuts = set(knots)
    for lo, hi in pairwise(knots):
        for a, b in zip(values(lo), values(hi)):
            if a * b < 0:
                cuts.add(lo - a * (hi-lo)/(b-a))
    cuts = sorted(cuts)
    selected = []
    for a, b in zip(cuts, cuts[1:]+[None]):
        midpoint = a+1 if b is None else (a+b)/2
        if min(values(midpoint)) > 0:
            if selected and selected[-1][1] == a and min(values(a)) > 0:
                a = selected.pop()[0]
            selected.append((a, b))
    return selected


def check(rows):
    out = []
    for both in (False, True):
        common = [(F(0), None)]
        for row in rows:
            valid = check_row(row, both)
            following = []
            for x, y in common:
                for a, b in valid:
                    lo = max(x, a)
                    hi = b if y is None else y if b is None else min(b, y)
                    if hi is None or lo < hi:
                        following.append((lo, hi))
            common = following
        out.append(common)
    assert pr.bounded(rows) == out
    return out


def corrected(pair, x, original):
    ctrl, later = sorted(pair, key=lambda t: t.start)
    assert later == pair[0] and later.state[0] and ctrl.state[0]
    post = ov.windows(ctrl)[3]
    ref = ov.windows(later)[0]
    assert post[0] < ref[0] and post[1] - ref[0] == 29 and ref[1] - post[1] == 271
    u = x[slice(*ref)]
    ref271 = (u.sum() - u[:29].sum()) / 271
    change = (ref271-u.mean())/2
    t, c = pr.averages(x, later), pr.averages(x, ctrl)
    revised = pr.averages(x, later, range(*post))
    assert t[-1] == revised[-1] == c[-1]
    assert original == tuple(pr.rounded(v) for v in (t[0]-c[0], t[1]-c[1], t[2], t[3]))
    propagated = [t[i]-change for i in range(4)]
    assert max(abs(a-b) for a, b in zip(propagated, revised[:4])) < 1e-11
    return tuple(pr.rounded(v) for v in (revised[0]-c[0], revised[1]-c[1], *revised[2:4]))


def main(ref, data, more):
    if not __debug__:
        raise ValueError("Enable assertions")
    reader = pt.source(ref)
    root = pt.Inputs(data, more)
    with redirect_stdout(StringIO()):
        panels, values, previous = pr.recover(reader, root)
    s06 = reader["s06"]
    record = s06.loadmat(reader["inputs"](root)[ov.DAY], repair=s06.ALL + ("posture",),
                         blame="acc", squeeze_me=True)
    x = np.cos(record["pitch"]) * np.cos(record["roll"])
    cohort = []
    keys = set()
    for shift in (0, -1, 1):
        dates = panels[shift]
        assert len(dates[ov.DAY]) == 1
        group, = dates[ov.DAY]
        pair, = group
        keys.add(tuple(t.line for t in pair))
        new = corrected(pair, x, values[pair])
        rows = pr.groups(dates, {**values, pair: new})
        assert len(rows) == {0: 18, -1: 18, 1: 24}[shift]
        results = check(rows)
        if shift == 0:
            assert previous[pair] == new
            assert results[1] == [(F(1834146223, 30000000000), F(255303277, 3750000000))]
        pr.summary("offset " + str(shift), rows)
        cohort.extend(rows)
    assert len(keys) == 1
    check(cohort)
    pr.summary("joint", cohort)
    print("Same March 26 pair and membership retained. Both corrections and interval checks agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
