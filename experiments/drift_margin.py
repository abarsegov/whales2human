"""PDR-02. Can finer target angles meet the original four forecast requirements?"""
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from random import Random
from statistics import fmean

import drift_recount
from drift_resolution import inputs, restore, sign


def cells(r):
    return [((r["rec"], r["file"], r["m"]+j, r[k]), c)
            for j, k, c in ((4, "B", 1), (4, "C", -1), (3, "B", -1), (3, "C", 1))]


def adjusted(r, delta):
    assert abs(r["later"]) < 1798  # cannot cross the wrap cut
    return sign(r["later"]*100000 + sum(c * delta.get(key, 0) for key, c in cells(r)))


def values(rows, target):
    days, groups = defaultdict(list), defaultdict(list)
    for r in rows:
        v = r["vote"]
        # 400 times gain, linear in target sign even for expected gain
        raw = 20*v*target(r) - 4*v*sign(r["early"]) - v*v
        days[r["block"], r["date"]].append(F(raw, 400))
    for (run, _), g in sorted(days.items()):
        groups[run].append(sum(g)/len(g))
    return {name: sum(g)/len(g) for name, g in sorted(groups.items())}


def summary(label, scores):
    exact = list(scores.values())
    n = len(exact)
    assert n == 15
    wins = sum(v > F(1, 10**12) for v in exact)
    tail = F(sum(math.comb(n, k) for k in range(wins, n+1)), 2**n)
    drop = float((sum(exact) - max(exact))/(n-1))
    avg = float(sum(exact)/n)
    rng = Random(3245)
    g = list(map(float, exact))
    lower = sorted(fmean(rng.choices(g, k=n)) for _ in range(20000))[499]
    passed = avg > 0 and tail <= F(1, 20) and lower > 0 and drop > 0
    print(f"{label} mean={avg:+.8f} wins={wins} tail={float(tail):.8f} "
          f"lower={lower:+.8f} min_drop={drop:+.8f} pass={passed}")
    return passed, (tuple(g), wins, lower, drop)


def witness(rows, label, delta):
    assert all(type(v) is int and abs(v) < 50000 for v in delta.values())
    assert delta.keys() <= {k for r in rows for k, _ in cells(r)}
    scores = values(rows, lambda r: adjusted(r, delta))
    passed, stats = summary(label, scores)
    other = drift_recount.check(rows, delta)
    assert stats == other
    print("checked cells", sum(v != 0 for v in delta.values()),
          "changed labels", sum(adjusted(r, delta) != sign(r["later"]) for r in rows))
    return passed, scores


def example(rows):
    delta = {}
    for rec, file, j, b, c, direction, readings in [
        ("BLE2018-384", "20181125T054618Z", 4, 2, 4, 1, (1267, 1623, 1269, 1626)),
        ("BLE2019-705", "20200615T185958Z", 5, 0, 2, -1, (1574, 1220, 1573, 1218)),
    ]:
        r, = [r for r in rows if (r["rec"], r["file"], r["m"]+3, r["B"], r["C"])
              == (rec, file, j, b, c)]
        assert tuple(r["angles"][i, k] for i in (3, 4) for k in "BC") == readings
        delta.update({key: direction * v * 40000 for key, v in cells(r)})
    return delta


def relaxed(rows, limit):
    return values(rows, lambda r: r["vote"] if abs(r["later"]) < limit else sign(r["later"]))


def neutral(r):
    # Four independent uniform (-.05,.05) offsets with signs absorbed.
    # A printed +/-0.1 reverses with probability P(sum of four U(0,1)<1) = 1/24.
    return sign(r["later"]) * (F(11, 12) if abs(r["later"]) == 1 else 1)


def main(root):
    reader, issued, rows = restore(root)
    inputs(reader, issued)
    _, printed = witness(rows, "printed", {})
    _, previous = witness(rows, "parent example", example(rows))
    assert round(float(sum(previous.values())/15), 5) == .00203 and sum(v > 0 for v in previous.values()) == 9
    counts = Counter(abs(r["later"]) for r in rows)
    print("absolute printed changes 0, 0.1, 0.2", counts[0], counts[1], counts[2])
    expected = values(rows, neutral)
    summary("uniform expected", expected)
    table = [printed, previous, expected]
    for limit, radius in ((1, 25000), (2, 50000)):
        high = relaxed(rows, limit)
        assert all(high[b] >= printed[b] for b in high)
        table.append(high)
        passed, _ = summary(f"upper <{radius} microdegrees", high)
        if passed:
            seek(rows, limit, radius, high)
        else:
            print("STOP upper bound rules out a candidate")
    print("run printed parent_example uniform_expected upper025 upper050")
    for b in printed:
        print(b, *(f"{float(v[b]):+.8f}" for v in table))
    print("PASS shared target checks and independent gain and bootstrap recount")


def optimize(group, limit, radius):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, linprog, milp

    ambiguous = [r for r in group if abs(r["later"]) < limit and r["vote"]]
    if not ambiguous:
        return {}, "fixed"
    idx = {k: i for i, k in enumerate(sorted({k for r in ambiguous for k, _ in cells(r)}))}
    m, n = len(ambiguous), len(idx)
    a = np.zeros((m, n))
    offset = np.zeros(m)
    for i, r in enumerate(ambiguous):
        offset[i] = r["later"]*100000*r["vote"]
        for k, c in cells(r):
            a[i, idx[k]] = c*r["vote"]

    def materialize(x):
        return {k: round(float(x[i])) for k, i in idx.items()}

    # A 4 microdegree margin absorbs rounding of each of the four coordinates.
    bound = radius - 1
    fit = linprog(np.zeros(n), -a, offset-4, bounds=(-bound, bound), method="highs")
    if fit.success:
        delta = materialize(fit.x)
        if all(adjusted(r, delta) == r["vote"] for r in ambiguous):
            return delta, "linear"
    # Reward a tie once and a win twice. Fixed contributions cancel.
    day = Counter(r["date"] for r in group)
    reward = np.array([1/day[r["date"]] for r in ambiguous])
    big = 400001
    matrix = np.block([[a, -big*np.eye(m), np.zeros((m, m))],
                       [a, np.zeros((m, m)), -big*np.eye(m)]])
    objective = np.r_[np.zeros(n), -reward, -reward]
    bounds = Bounds(np.r_[np.full(n, -bound), np.zeros(2*m)],
                    np.r_[np.full(n, bound), np.ones(2*m)])
    constraint = LinearConstraint(matrix, np.r_[-offset-big, 1-offset-big], np.inf)
    result = milp(objective, integrality=np.ones(n+2*m), bounds=bounds,
                  constraints=constraint, options={"time_limit": 60, "mip_rel_gap": 0})
    if result.x is None:
        return {}, "no solution returned"
    return materialize(result.x), "integer"


def seek(rows, limit, radius, high):
    delta = {}
    methods = Counter()
    for name in high:
        d, method = optimize([r for r in rows if r["block"] == name], limit, radius)
        assert not d.keys() & delta.keys()
        delta.update(d)
        methods[method] += 1
    assert all(abs(v) < radius for v in delta.values())
    print("methods", sorted(methods.items()))
    passed, attained = witness(rows, "shared solution", delta)
    assert all(attained[b] <= high[b] for b in high)
    print("attains upper", attained == high, "existence", "yes" if passed else "unresolved")


if __name__ == "__main__":
    assert __debug__
    main(sys.argv[1])
