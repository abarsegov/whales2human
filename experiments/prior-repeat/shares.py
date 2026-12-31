"""FL257. Exact strict comparisons for all mixing shares at every clock."""
from collections import defaultdict
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prior
import check

ONE = F(1)
FULL = [(F(0), ONE, True)]


def union(pieces):
    # All left endpoints open, last component may include share 1.
    out = []
    for a, b, included in sorted(pieces):
        if a >= b:
            continue
        if out and (a < out[-1][1] or (a == out[-1][1] and out[-1][2])):
            l, h, closed = out[-1]
            out[-1] = (l, max(h, b), (h >= b and closed) or (h <= b and included))
        else:
            out.append((a, b, included))
    return out


def intersection(left, right):
    return union((max(a, x), min(b, y), closed and yes)
                 for a, b, closed in left for x, y, yes in right)


def contains(regions, w):
    return any(a < w < b or (w == b and end) for a, b, end in regions)


def clipped(lo, hi, intercept, slope):
    # Intersect the segment with the three strict gain half-lines.
    for c, s in zip(intercept, slope):
        if s > 0:
            lo = max(lo, F(-c, s))
        elif s < 0:
            hi = min(hi, F(-c, s))
        elif c <= 0:
            return []
    if lo >= hi:
        return []
    return [(lo, hi, all(c*hi.denominator+s*hi.numerator > 0
                         for c, s in zip(intercept, slope)))]


def win(rows):
    # Scale binary residuals to a common integer grid, and clear
    # denominators of the burst weights. All signs are exact thereafter.
    values = [(r.as_integer_ratio(), d.as_integer_ratio(), w, cur, prev)
              for r, d, w, cur, prev in rows]
    scale = max(max(r[1], d[1]) for r, d, *_ in values)
    factor = lcm(*(w.denominator for _, _, w, _, _ in values))
    knots = defaultdict(lambda: [0, 0, 0])
    slope = [0, 0, 0]
    intercept = [0, 0, 0]
    for (a, b), (c, f), weight, current, previous in values:
        assert scale % b == scale % f == 0
        r, d = a*(scale//b), c*(scale//f)
        mult = weight.numerator*(factor//weight.denominator)
        if not d:
            continue
        start = abs(d) if not r else (d if r < 0 else -d)
        jump = knots[F(r, d)] if r*d > 0 and abs(r) < abs(d) else None
        for j, v in enumerate((previous-current, -current, 1-current)):
            slope[j] += v*mult*start
            if jump is not None:
                jump[j] += v*mult*2*abs(d)
    derivative = F(-slope[1], factor*scale)
    last, pieces = F(0), []
    for q, jumps in sorted(knots.items()):
        pieces.extend(clipped(last, q, intercept, slope))
        for j, change in enumerate(jumps):
            assert change % q.denominator == 0
            intercept[j] -= (change//q.denominator)*q.numerator
            slope[j] += change
        last = q
    pieces.extend(clipped(last, ONE, intercept, slope))
    return union(pieces), derivative


def fixtures():
    examples = [[(1, 1, F(1), 1, 0), (0, 1, F(1), 0, 1)],
                [(1, 5, F(1), 1, 0), (0, 1, F(1), 0, 1)],
                [(1, 1, F(1), 1, 1)]]
    from random import Random
    rng = Random(257)
    for _ in range(16):
        examples.append([(rng.randint(-4, 4), rng.randint(-8, 8), F(1, rng.randint(1, 5)),
                          rng.randrange(2), rng.randrange(2)) for j in range(8)])
    for rows in examples:
        assert win(rows)[0] == check.intervals(rows)
    assert win(examples[1])[0] == [(F(0), F(2, 5), False)]
    assert not intersection([(0, F(1, 2), False)], [(F(1, 2), 1, True)])


def summary(regions):
    return " ".join(f"({float(a):.10f},{float(b):.10f}"+("]" if inc else ")")
                    for a, b, inc in regions) or "empty"


def panel(name, day, grid, tags, ticks, arrays, current, past):
    r, d = arrays
    frac, _, sizes, count = prior.weights(tags, ticks)
    # Collapse equivalent probes. Each representative still uses one
    # offset for both directions, including exact endpoint choices.
    unique = sorted(np.unique(ticks, axis=0, return_index=True)[1])
    j = grid.index(0)
    take = set(unique) | {j}
    flags = list(zip(current.astype(int).tolist(), past.astype(int).tolist()))
    def pack(i):
        return [(float(a), float(b), F(1, int(s)*int(count[i])), c, p)
                for a, b, s, (c, p) in zip(r[i], d[i], sizes[i], flags)]
    diff = np.abs(r-d/2)-np.abs(r)
    gains = np.column_stack([(frac*diff*v).sum(axis=1) for v in
                             (past.astype(int)-current, -current.astype(int), 1-current)])
    deriv = (frac*np.where(r == 0, abs(d), -np.sign(r)*d)*current).sum(axis=1)
    solutions = {}
    for i in sorted(take):
        ans, slope = win(pack(i))
        assert abs(float(slope)-deriv[i]) < 1e-12
        if min(abs(gains[i])) > 1e-12:
            assert contains(ans, F(1, 2)) == bool(np.all(gains[i] > 0))
        else:
            delta = [abs(F(a)-F(b)/2)-abs(F(a)) for a, b, *_ in pack(i)]
            assert contains(ans, F(1, 2)) == all(
                sum(v*w*([p, 0, 1][h]-c) for v, (_, _, w, c, p) in zip(delta, pack(i))) > 0
                for h in range(3))
        solutions[i] = ans
    possible = union(seg for ans in solutions.values() for seg in ans)
    robust = FULL
    for ans in solutions.values():
        robust = intersection(robust, ans)
    audit = {j, unique[0], unique[-1], min(take, key=lambda i: deriv[i]),
             max(take, key=lambda i: deriv[i])}
    for x, y, _ in possible:
        audit.add(next(i for i, ans in solutions.items() if any(a == x for a, _, _ in ans)))
        audit.add(next(i for i, ans in solutions.items() if any(b == y for _, b, _ in ans)))
    for i in audit:
        assert check.intervals(pack(i)) == solutions[i]
    print(name, day, "distinct clocks / nonempty / half / audits", len(unique),
          sum(bool(solutions[i]) for i in unique),
          sum(contains(solutions[i], F(1, 2)) for i in unique), len(audit))
    print("nominal", summary(solutions[j]))
    print("possible", summary(possible), "all clocks", summary(robust))
    return possible, robust, solutions, pack, grid


def witness(weight, output):
    _, _, solutions, pack, grid = output
    i = next(i for i, ans in solutions.items() if contains(ans, weight))
    data = pack(i)
    assert contains(check.intervals(data), weight)
    gains = [sum((abs(F(r)-weight*F(d)*[p, 0, 1][h])-abs(F(r)-weight*F(d)*c))*w
                 for r, d, w, c, p in data) for h in range(3)]
    assert min(gains) > 0
    print("offset seconds", "%.10f" % (grid[i]/(10*prior.UNIT)),
          "gains vs prior own always", *(f"{float(v):.10f}" for v in gains))


def main(argv):
    check._tests()
    fixtures()
    calls, depths = prior.read(argv)
    output = {"all": [], "triple": []}
    for pair in prior.cfg.PAIRS:
        rows, _ = prior.select(pair, calls, depths)
        if not rows:
            continue
        grid, ticks = prior.probes(rows, pair[-1])
        residual, delta, _ = prior.arrays(rows, depths, ticks)
        current, past, triple, *_ = prior.flags(rows)
        tags = np.array([r.recipient for r in rows])
        for name, take in (("all", np.ones(len(rows), dtype=bool)), ("triple", triple)):
            output[name].append(panel(name, pair[0], grid, tags[take], ticks[:, take],
                                      (residual[:, take], delta[:, take]), current[take], past[take]))
    for key, (left, right) in output.items():
        joint = intersection(left[0], right[0])
        robust = intersection(left[1], right[1])
        print(key, "both possible", summary(joint), "both robust", summary(robust))
        if joint:
            a, b, _ = joint[0]
            w = (a+b)/2
            print("interior share", w, "%.11f" % float(w))
            witness(w, left)
            witness(w, right)


if __name__ == "__main__":
    main(sys.argv[1:])
