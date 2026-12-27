"""PT-01. All positive increments, using the original four-date selection."""
from contextlib import redirect_stdout
from fractions import Fraction as F
import hashlib
from io import StringIO
from itertools import product
from pathlib import Path
import runpy
import sys

import posture_verify

STEP = F(24, 1000)


class Inputs:
    def __init__(self, data, more):
        self.data = data
        self.more = more

    def __truediv__(self, name):
        p = self.data / name
        return p if p.is_file() else self.more / Path(name).name


def source(ref):
    p = ref / "experiments/posture-once/replay.py"
    h = hashlib.sha256(p.read_text(encoding="utf8").strip().encode()).hexdigest()
    assert h == "a4b8afe405f792b6ea46289d14f41ff4e765563e4e6815d66452c7795b55d0cf"
    mod = runpy.run_path(str(p))
    mod["test"]()
    return mod


def pair_values(t, c, n=10):
    return tuple(F(f"{v:.{n}f}") for v in (t.residual-c.residual, t.earlier-c.earlier))


def panels(reader, days, mode="measured", n=10, verbose=False):
    # Each row is one possible maximum configuration across the eligible dates.
    choices = {}
    for tag, rows in days.items():
        sets = reader["largest"](rows, mode)
        if sets:
            choices[tag] = sets
            if verbose:
                pairs = {p for group in sets for p in group}
                values = [pair_values(*p, n) for p in pairs]
                tied = [(d, y) for d, y in values if clip(d, STEP) == clip(y, STEP)]
                permanent = sum(max(d, 0) == max(y, 0) for d, y in tied)
                direction = [sum(v == (int(d > y)-int(d < y)) for d, y in values)
                             for v in (-1, 0, 1)]
                print(tag, len(sets[0]), len(sets), len(values), len(tied), permanent,
                      len(tied)-permanent, *direction)
    if not choices:
        return []
    return [[(F(1, len(chosen) * len(rows)), *pair_values(*pair, n))
             for rows in chosen for pair in rows] for chosen in product(*choices.values())]


def clip(x, h):
    return min(h, max(0, x))


def scores(group, h):
    g = t = F(0)
    for w, d, y in group:
        p = 2 * clip(d, h)
        g += w * (p - h)
        t += w * (p - 2 * clip(y, h))
    return t, g


def intervals(groups):
    # On each segment all constraints are affine. Intersect their strict
    # half-lines together. Beyond all kinks T is constant and G decreases.
    knots = sorted({F(0)} | {v for row in groups for _, d, y in row for v in (d, y) if v > 0})
    knots.append(2 * knots[-1] + 1)
    runs = [[], []]
    left = [scores(row, F(0)) for row in groups]
    for a, b in zip(knots, knots[1:]):
        right = [scores(row, b) for row in groups]
        lo, hi, open_at_a = a, b, True
        for k, pool in enumerate(runs):
            for v, u in zip(left, right):
                x, y = v[k], u[k]
                open_at_a = open_at_a and x > 0
                if max(x, y) <= 0:
                    hi = a
                    break
                if min(x, y) <= 0:
                    root = a + (b-a)*x/(x-y)
                    if x <= 0:
                        lo = max(lo, root)
                    else:
                        hi = min(hi, root)
            if hi <= lo:
                break
            end = hi
            if b == knots[-1] and hi == b:
                assert k == 0
                end = None
            if pool and pool[-1][1] == lo and a == lo and open_at_a:
                lo_prev, _ = pool.pop()
                pool.append((lo_prev, end))
            else:
                pool.append((lo, end))
        left = right
    return tuple(map(tuple, runs))


def assess(name, groups):
    if not groups:
        print(name, "no support")
        return
    diff = [sum(w*(d-y) for w, d, y in row) for row in groups]
    t = [scores(row, STEP)[0] for row in groups]
    result = intervals(groups)
    assert result == posture_verify.verify(groups)
    print(name, len(groups), "signed %.9f %.9f" % (min(diff), max(diff)),
          "T positive/tie/negative", sum(v > 0 for v in t), t.count(0), sum(v < 0 for v in t))
    for title, row in zip(("T", "TG"), result):
        print(title, " ".join("(%s,%s)" % (a, b if b is not None else "inf")
                              for a, b in row) or "empty")


def main(ref, data, more):
    if not __debug__:
        raise ValueError("Enable assertions")
    posture_verify.selfcheck()
    for d, y in ((1, 0), (0, 1), (1, 1), (-1, -2), (4, 1)):
        groups = [[(F(1), F(d), F(y))]]
        assert intervals(groups) == posture_verify.verify(groups)
    reader = source(ref)
    with redirect_stdout(StringIO()):
        shifted = reader["reconstruct"](Inputs(data, more))
    central = shifted[0]
    assert sum(map(len, central.values())) == 31
    daily = [reader["average"](data) for data in central.values()]
    e = [sum(vals)/len(daily) for vals in zip(*daily)][:2]
    print("31 pairs, errors %.8f %.8f" % tuple(e))
    assert [round(v, 8) for v in e] == [0.18632034, 0.17687397]
    groups = panels(reader, central)
    assert len(groups) == 18
    t = [scores(row, STEP)[0] for row in groups]
    assert (sum(v > 0 for v in t), t.count(0), sum(v < 0 for v in t)) == (10, 6, 2)
    print("date size choices unique tied all_h_ties size_ties D<Y D=Y D>Y")
    assert panels(reader, central, verbose=True) == groups
    assess("measured", groups)
    for flag in (True, False):
        part = {k: v for k, v in central.items() if (k in reader["FORK"]) == flag}
        assess("repeated" if flag else "other", panels(reader, part))
    pooled = list(groups)
    for lag in (-1, 1):
        block = panels(reader, shifted[lag])
        assess("shift"+str(lag), block)
        pooled.extend(block)
    assess("joint", pooled)
    assess("full", panels(reader, central, "full"))
    for n in (9, 11):
        assess("digits"+str(n), panels(reader, central, n=n))
    print("Direct absolute-error verifier agrees on all intervals.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
