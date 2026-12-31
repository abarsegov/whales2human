"""FL251. Held-date calibration on the previously examined three paired days."""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sweep
import verify


def learn(days, anchored=False, by_call=False):
    # Integer multiplicities give each training date equal total weight.
    size = lcm(*(len(rows) for rows in days))
    data = defaultdict(list)
    expanded = []
    knots = {F(0)}
    for rows in days:
        m = 1 if by_call else size//len(rows)
        expanded.extend(rows*m)
        for x, d, b, y in rows:
            b, y = F(b), F(y)
            data[x].append((d, b, y, m))
            knots.update((-d*b, d*(y-b)))
    if anchored:
        data[F(1)]
    ratios = sorted(data)
    knots = sorted(knots)
    # Exact training losses. Key breaks ties by L1 of the step heights,
    # then lexicographically on the reversed vector of heights.
    previous = [(0, 0, ()) for _ in knots]
    totals = [0 for _ in knots]
    for x in ratios:
        current = []
        best = None
        for j, step in enumerate(knots):
            loss = sum(m*abs(max(0, b+d*step)-y) for d, b, y, m in data[x])
            totals[j] += loss
            if previous[j] is not None and (best is None or previous[j] < best):
                best = previous[j]
            if best is None or (anchored and x == 1 and step != 0):
                current.append(None)
            else:
                current.append((best[0]+loss, best[1]+abs(step), (step,)+best[2]))
        previous = current
    err, _, rev = min(v for v in previous if v is not None)
    flat, _, shift = min((v, abs(t), t) for v, t in zip(totals, knots))
    assert abs(float(err)-verify.minimum(expanded, anchored)) < 1e-7
    assert not anchored or rev[::-1][ratios.index(1)] == 0
    assert list(rev[::-1]) == sorted(rev)
    assert anchored or err <= flat
    assert flat == sum(abs(max(0, F(b)+d*shift)-F(y)) for _, d, b, y in expanded)

    def predict(x):
        return rev[-1-max(0, bisect_right(ratios, x)-1)]
    return predict, shift


def fixtures():
    train = [[(F(2), 1, 4, 6)], [(F(3), -1, 9, 6), (F(3), 1, 8, 11)]]
    free, shift = learn(train)
    assert shift == 2 and free(F(1)) == 2 and free(F(5, 2)) == 2 and free(100) == 3
    fixed, shift = learn(train, True, True)
    assert shift == 3 and fixed(1) == fixed(F(3, 2)) == 0 and fixed(2) == 2
    # Signed 0.5 and -0.5 are both optimal. Zero is a knot and also optimal.
    fit, shift = learn([[(F(1), 1, 2, 1.5), (F(1), 1, 2, 2.5)]])
    assert fit(1) == shift == 0
    # Mean permutation loss by explicit assignments vs all matrix entries.
    from itertools import permutations
    cost = np.array([[1, 4, 2], [0, 6, 1], [8, 1, 2]])
    permuted = [np.mean([cost[i, j] for i, j in enumerate(p)]) for p in permutations(range(3))]
    assert np.isclose(np.mean(permuted), cost.mean())


def design(state, ratios):
    return [(ratios[line], d, b, y) for line, (_, d, b, y, _) in state.items()]


def evaluate(rows, offsets, constant):
    d, b, y, travel, recent = np.array([(v[1], v[2], v[3], v[4][0], v[4][5])
                                        for v in rows.values()]).T
    step = np.array([offsets[line] for line in rows])
    err = np.abs(np.maximum(0., b[:, None]+d[:, None]*step)-y[:, None])
    mae = np.diag(err).mean()
    flat = np.abs(np.maximum(0., b+d*constant)-y).mean()
    return np.array([mae, flat, recent.mean(), travel.mean(), err.mean()])


def fmt(array):
    return " ".join("%.8f" % x for x in array)


def main(args):
    fixtures()
    codas, tracks = sweep.inputs(args)
    ratios = {c.row: F(c.intervals[0])/F(c.intervals[-1])
              for group in codas.values() for c in group}
    pairs = sweep.cfg.PAIRS
    panels = [list(sweep.snapshots(codas, tracks, pair)) for pair in pairs]
    centres = [next(i for i, (k, z, _) in enumerate(cells) if k <= sweep.encode(pair[3]) < z)
               for cells, pair in zip(panels, pairs)]
    nominal = [cells[j][2] for cells, j in zip(panels, centres)]
    assert sum(map(len, nominal)) == len(set().union(*nominal)) == 57
    print("MAE graded constant recent travel shuffled")
    print("gain vs constant recent travel shuffled")
    for by_call in (False, True):
        for anchor in (False, True):
            print("weight", "call" if by_call else "date", "anchored", anchor)
            scores = []
            for j, (pair, cells, centre) in enumerate(zip(pairs, panels, centres)):
                train = [design(r, ratios) for i, r in enumerate(nominal) if i != j]
                fit, flat = learn(train, anchor, by_call)
                steps = {line: float(fit(x)) for line, x in ratios.items()}
                vals = np.array([evaluate(st, steps, float(flat)) for _, _, st in cells])
                gains = vals[:, 1:]-vals[:, :1]
                scores.append([vals[centre], gains.min(axis=0), gains.max(axis=0)])
                print(pair[0], "nominal", fmt(vals[centre]))
                print(pair[0], "low", fmt(gains.min(axis=0)))
                print(pair[0], "high", fmt(gains.max(axis=0)))
            errors, low, high = [np.mean(v, axis=0) for v in zip(*scores)]
            print("all MAE", fmt(errors))
            print("all nominal gain", fmt(errors[1:]-errors[0]))
            print("all low", fmt(low))
            print("all high", fmt(high))


if __name__ == "__main__":
    main(sys.argv[1:])
