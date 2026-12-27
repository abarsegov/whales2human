"""Post-run check of receiver_switch.py using rational arithmetic after feature extraction."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import itertools
import runpy
import sys

import numpy as np

path = Path(__file__)
sw = runpy.run_path(str(path.with_name('receiver_switch.py')))
days = sw['DATES']
guard = F(1, 10000)  # mm


def exact(raw, transcript):
    date, base, y, z, _, edges = raw[:6]
    b, a = [list(map(lambda r: F(float(r)), x)) for x in (base, y)]
    keys = list(itertools.product(range(2), repeat=2))
    m = [{k: F(float(x[k])) for k in keys} for x in z]
    date_ids = {d: [i for i, s in enumerate(date) if s == d] for d in days}

    def optimum(indices, costs, op):
        # Independent recursive value-only implementation.
        children = defaultdict(list)
        nodes, nonroots = set(), set()
        for i in indices:
            u, v = edges[i]
            nodes.update((u, v))
            assert v not in nonroots
            nonroots.add(v)
            children[u].append((i, v))
        visited = set()
        def solve(u):
            assert u not in visited
            visited.add(u)
            tails = [(i, solve(v)) for i, v in children[u]]
            return [sum((op(costs[i][p, q]+s[q] for q in (0, 1)) for i, s in tails), F(0))
                    for p in (0, 1)]
        ans = sum(op(solve(u)) for u in sorted(nodes-nonroots))
        assert nodes == visited
        return ans

    def one(d):
        test = date_ids[d]
        train = [i for i in range(len(a)) if date[i] != d]
        n = {i: {k: F(4, 5)*(a[i]-b[i])*m[i][k]/len(date_ids[date[i]]) for k in keys}
             for i in train}
        h = {i: {k: m[i][k]**2/len(date_ids[date[i]]) for k in keys} for i in train}
        assert optimum(train, h, min) > F(2, 10**12)
        original = sum(n[i][0, 0] for i in train)/sum(h[i][0, 0] for i in train)
        def residual(rate, op):
            return optimum(train, {i: {k: n[i][k]-rate*h[i][k] for k in keys} for i in train}, op)
        # Widen outward on a decimal grid, then prove the signs exactly.
        ref = next(line for line in transcript.splitlines() if line.startswith(d+' ')).split()
        lo, hi = F(ref[2])-F(1, 10**6), F(ref[3])+F(1, 10**6)
        assert residual(lo, min) >= 0 and residual(hi, max) <= 0
        assert lo <= original <= hi
        knots = {lo, hi}
        for i in test:
            for value in m[i].values():
                if value:
                    knots.update(x for x in (-b[i]/value, (a[i]-b[i])/value) if lo < x < hi)

        def best(rate, op):
            return optimum(test, {i: {k: abs(a[i]-b[i])-abs(a[i]-max(0, b[i]+rate*m[i][k]))
                                      for k in keys} for i in test}, op)*1000/len(test)
        frozen = [best(original, op) for op in (min, max)]
        relaxed = [op(best(r, op) for r in knots) for op in (min, max)]
        for value, decimal in zip(frozen+relaxed, ref[4:], strict=True):
            assert abs(value-F(decimal)) < guard
        print(d, 'knots', len(knots), 'frozen', outward(frozen), 'refit', outward(relaxed))
        return frozen, relaxed

    records = list(map(one, days))
    for j, group in enumerate(('all', 'last_two')):
        values = records[j:]
        frozen, relaxed = [[sum(v[i][k] for v in values)/len(values) for k in (0, 1)] for i in (0, 1)]
        row = next(line for line in transcript.splitlines() if line.startswith(group+' ')).split()
        for val, decimal in zip(frozen+relaxed, row[2:4]+row[5:7], strict=True):
            assert abs(val-F(decimal)) < guard
        print(group, 'frozen', outward(frozen), 'refit', outward(relaxed))
        if j == 0:
            assert relaxed[0]-guard > F('11.145')
        else:
            assert relaxed[1]+guard < 0
    assert records[0][1][0] > guard
    assert all(row[1][1] < -guard for row in records[1:])
    print('SW-05 exact comparisons passed on computed inputs with 0.0001 mm decision cushion')


def outward(pair):
    lo, hi = pair
    return '%.4f %.4f' % ((lo*10000//1)/10000, -(-hi*10000//1)/10000)


if __name__ == '__main__':
    original, csv, mat, updated = map(Path, sys.argv[1:])
    data = sw['reconstruct'](original, csv, mat)
    exact(data, path.with_name('receiver-switch.txt').read_text())
    load = sw['reconstruct']
    load.__globals__['PINS'] = sw['PINS'].replace(
        '7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139',
        '092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225')
    alt = load(updated, csv, mat)
    for x, y in zip(data, alt, strict=True):
        if isinstance(x, np.ndarray):
            np.testing.assert_array_equal(x, y)
        else:
            assert x == y
    print('SW-06 788960b1d newer sensor loader, paired features and target, baseline, reference predictions and slopes identical')
