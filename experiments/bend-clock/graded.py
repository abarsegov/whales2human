"""FL250. Give each date and each clock an outcome-aware monotone rule."""
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sweep
import verify


def grid(rows):
    x, d, b, y = np.array(sorted(rows), float).T
    knots = np.unique(np.r_[0., d*(y-b), -d*b])
    group = np.flatnonzero(np.r_[True, x[1:] != x[:-1]])
    cost = np.abs(np.maximum(0., b[:, None]+d[:, None]*knots)-y[:, None])
    return x[group], knots, np.add.reduceat(cost, group, axis=0)


def optimum(rows):
    x, knots, losses = grid(rows)
    const = np.min(losses.sum(axis=0))
    # Equal ratios are one block. The two rows of dp are anchored and free.
    dp = np.zeros((2, len(knots)))
    for t, cost in zip(x, losses):
        dp = np.minimum.accumulate(dp, axis=1)+cost
        if t <= 1.:
            dp[0, knots > 0] = np.inf
        if t >= 1.:
            dp[0, knots < 0] = np.inf
    fixed, free = dp.min(axis=1)
    assert free <= min(fixed, const)+1e-8
    return np.array([fixed, free, const])/len(rows)


def check(rows, answer):
    for i, anchor in enumerate([True, False]):
        assert abs(verify.minimum(rows, anchor)/len(rows)-answer[i]) < 1e-8
    knots = {v for x, d, b, y in rows for v in (0., -d*b, d*(y-b))}
    cost = min(sum(abs(max(0., b+d*t)-y) for x, d, b, y in rows) for t in knots)
    assert abs(answer[2]-cost/len(rows)) < 1e-8


def fixtures():
    for rows in [[(.5, -1, 5, 6), (2, 1, 2, 4)],
                 [(1, 1, -2, 1), (1, 1, 2, 1), (3, -1, 5, 0)],
                 [(.5, -1, 10, 0), (.6, 1, 1, 12), (2., 1, -9, 8)]]:
        check(rows, optimum(rows))
    assert optimum([(.5, -1, 5, 6), (2, 1, 2, 4)])[0] == 0


def fmt(v):
    return " ".join("%.8f" % x for x in v)


def study(codas, tracks, pair):
    day, _, _, mid, _ = pair
    ratios = {r.row: Fraction(r.intervals[0])/Fraction(r.intervals[-1])
              for group in codas.values() for r in group}
    # Only order, ties and position relative to 1 enter the optimization.
    rank = {v: j for j, v in enumerate(sorted(set(ratios.values()) | {Fraction(1)}))}
    scaled = {i: 1+(rank[v]-rank[Fraction(1)])/65536 for i, v in ratios.items()}
    assert min(scaled.values()) > 0
    def design(state):
        return [(scaled[i], d, b, y) for i, (_, d, b, y, _) in state.items()]

    cells = list(sweep.snapshots(codas, tracks, pair))
    cache, output = {}, []
    nominal = None
    for j, (k, z, state) in enumerate(cells):
        rows = design(state)
        key = tuple(sorted(rows))
        if key not in cache:
            cache[key] = optimum(rows)
        result = cache[key]
        baseline = np.mean([item[4] for item in state.values()], axis=0)
        assert result[0] <= min(baseline[0], baseline[1])+1e-8
        output.append([*result, baseline[0], baseline[5]])
        if k <= sweep.encode(mid) < z:
            nominal = j
    scores = np.array(output)
    gains = (scores[:, [3, 4, 2], None]-scores[:, None, :2]).transpose(0, 2, 1).reshape(len(cells), 6)
    checks = {nominal, *gains.argmin(axis=0), *gains.argmax(axis=0),
              *scores.argmin(axis=0), *scores.argmax(axis=0)}
    for i in checks:
        check(design(cells[i][2]), scores[i])
    print(day, "cells designs checked", len(cells), len(cache), len(checks))
    print(day, "nominal", fmt(scores[nominal]))
    print(day, "lower", fmt(gains.min(axis=0)))
    print(day, "upper", fmt(gains.max(axis=0)))
    return scores[nominal], gains.min(axis=0), gains.max(axis=0)


def main(args):
    fixtures()
    codas, tracks = sweep.inputs(args)
    print("errors anchored free constant travel recent")
    print("gains anchored vs travel recent constant, free vs travel recent constant")
    panels = [study(codas, tracks, pair) for pair in sweep.cfg.PAIRS]
    for omit in (None, 0, 1, 2):
        parts = [v for j, v in enumerate(panels) if j != omit]
        nominal, lo, hi = [np.mean(v, axis=0) for v in zip(*parts)]
        name = "all" if omit is None else "drop_"+sweep.cfg.PAIRS[omit][0]
        print(name, "nominal", fmt(nominal))
        print(name, "low", fmt(lo))
        print(name, "high", fmt(hi))


if __name__ == "__main__":
    main(sys.argv[1:])
