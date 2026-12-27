"""AF3748-02. Reachability between measured headings, conditional on the proxy time."""
from collections import Counter
from math import atan2, ceil, cos, floor, hypot, isfinite, pi, radians, sin
from pathlib import Path
import runpy
from statistics import mean
import sys
from types import SimpleNamespace

af = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("arrival_frame.py"))))


def votes(vector, heading, turn, lo, hi):
    north, east = vector
    radius = hypot(north, east)
    if not isfinite(radius):
        raise ValueError("No offset")
    bearing = atan2(east, north)
    start, stop = sorted(radians(heading + f * turn) for f in (lo, hi))
    left, right = bearing - stop, bearing - start
    # sin has an extremum every pi radians beginning at pi/2.
    values = [radius * sin(left), radius * sin(right)]
    for k in range(ceil((left - pi / 2) / pi), floor((right - pi / 2) / pi) + 1):
        values.append(radius * (-1 if k % 2 else 1))
    low, high = min(values), max(values)
    # Discretise via the perpendicular dot product. Its derivative is bounded by radius.
    n = 4096 if stop > start else 1
    step = (stop - start) / n
    grid = [east * cos(start + i * step) - north * sin(start + i * step)
            for i in range(n + 1)]
    if max(abs(min(grid) - low), abs(max(grid) - high)) > radius * step / 2 + 1e-7:
        raise ArithmeticError("Arc verification failed")
    if min(abs(abs(v) - 2000) for v in (low, high)) < 1e-7:
        raise ArithmeticError("Resolve threshold tie explicitly")
    # The image of a closed interval under a continuous function is an interval.
    return tuple(range(af.sgn(low), af.sgn(high) + 1))


def bracket(sc, tracks, r):
    tag = r.grade.call.tag
    nxt = next((v for v in tracks[tag] if v.start > r.e.start), None)
    if not nxt or nxt.start > r.i.start or not sc.valid(nxt):
        return False
    gap = (nxt.start - r.e.start) / 1000
    u = r.age / gap
    angle = sc.wrap(nxt.h - r.e.h)
    if not 0 <= u <= 1 or abs(angle) == 180:
        return False
    early = sc.vector(r.e, r.a)
    late = sc.vector(nxt, r.a)
    if not all(map(isfinite, late)):
        raise ValueError("No second position for linear sensitivity")
    moved = tuple((1 - u) * x + u * y for x, y in zip(early, late))
    limited = max(0, 2 * u - 1), min(1, 2 * u)
    full = (0, 1) if 0 < u < 1 else (u, u)
    r.bracket = tag, r.e.key, nxt.key
    r.options = {
        "observed_early": (r.early,), "observed_issue": (r.initial,),
        "constant": votes(early, r.e.h, angle, u, u),
        "twice": votes(early, r.e.h, angle, *limited),
        "monotone": votes(early, r.e.h, angle, *full),
        "twice_moving": votes(moved, r.e.h, angle, *limited),
    }
    if not set(r.options["constant"]) <= set(r.options["twice"]) <= set(r.options["monotone"]):
        raise ArithmeticError("Vote sets are not nested")
    r.gap, r.u = gap, u
    return True


def describe(choices, r):
    # S same as carried-forward side, O opposite, ? no side
    return "".join(label for side, label in ((r.early, "S"), (0, "?"), (-r.early, "O"))
                   if side in choices)


def gain(sc, r, v):
    context = r.grade.call.predictions()[0]
    delta = r.grade.actual - context
    return abs(sc.wrap(delta)) - abs(sc.wrap(delta - 10 * v))


def report(sc, day, rows):
    repeated = sum(n - 1 for n in Counter(r.bracket for r in rows).values())
    print(day, "bracketed", len(rows), "additional uses of shared brackets", repeated)
    for r in rows:
        if r.flip:
            print("switch", r.i.key, "gap_s %.3f time_fraction %.5f" % (r.gap, r.u),
                  *(describe(r.options[k], r) for k in ("constant", "twice", "monotone", "twice_moving")))
    if not rows:
        return
    for key in rows[0].options:
        sets = [r.options[key] for r in rows]
        values = [[gain(sc, r, v) for v in opts] for r, opts in zip(rows, sets)]
        print(key, "gain_deg %+.5f %+.5f" % (mean(map(min, values)), mean(map(max, values))),
              "both", sum(-1 in x and 1 in x for x in sets),
              "forced_same", sum(x == (r.early,) for x, r in zip(sets, rows)),
              "zero_possible", sum(0 in x for x in sets))


def main():
    sc = af.load(sys.argv[1])
    tracks = sc.read(Path(sys.argv[2]))
    print("Switch columns constant twice monotone twice_moving. S early, O opposite, ? indeterminate")
    switches = []
    for d in ("182", "186"):
        _, _, cases = af.panel(sc, tracks, d, 0)
        rows = []
        for r in cases:
            af.compute(sc, r)
            if bracket(sc, tracks, r):
                rows.append(r)
                if r.flip:
                    switches.append(r)
        print(d, "comparable", len(cases), "lost", len(cases) - len(rows))
        report(sc, d, rows)
    print("bracketed switches", len(switches))
    for name in ("constant", "twice", "monotone", "twice_moving"):
        print(name, "switch patterns", dict(Counter(describe(r.options[name], r) for r in switches)))


if __name__ == "__main__":
    main()
