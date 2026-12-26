"""Forecast calibration with and without the stretched-ending flag in T-3336."""
from collections import Counter
from contextlib import redirect_stdout
from math import copysign
from pathlib import Path
import os
import runpy
import subprocess
import sys
import tempfile

import numpy as np
from scipy.optimize import linprog

PARENT = 'f71fad680e91b8aeb8887baac70b5907e01b1b31'
FILES = ['experiments/' + f for f in (
    'paired_once.py', 'paired_context.py', 'paired_quiet.py', 'paired_swing.py',
    'inputs.sha256', 'recipient-pace.sha256')] + ['tools/s06.py']


class Inputs:
    def __init__(self, table, pressure):
        self.table, self.pressure = table, pressure

    def __truediv__(self, name):
        return (self.pressure if str(name).endswith('.mat') else self.table) / name


def weights(rows):
    sizes = Counter(r.date for r in rows)
    return np.array([1.0 / (len(sizes) * sizes[r.date]) for r in rows])


def show(v):
    return ' '.join(f'{x:.9f}' for x in v)


def parent(repo, table, pressure, verbose):
    inputs = Inputs(table, pressure)
    with tempfile.TemporaryDirectory() as d, open(os.devnull, 'w') as null, redirect_stdout(null):
        for rel in FILES:
            loc = Path(d) / rel
            loc.parent.mkdir(exist_ok=True)
            loc.write_bytes(subprocess.check_output(
                ['git', '-C', str(repo), 'cat-file', 'blob', PARENT + ':' + rel]))
        api = runpy.run_path(str(Path(d) / FILES[0]))
        ctx = api['ctx']
        calls = ctx['markers'](inputs)
        depths = {tag: ctx['sensors'](inputs, tag) for tag in calls}
        rows = api['cohort'](calls, depths)
        scores = api['score'](rows, calls)
        summary = api['summary']('main', scores)
        api['planted'](rows)
    assert len(rows) == len(set(r.key for r in rows)) == 81
    assert sum(r.flag for r in rows) == 29
    assert len(calls) == 6 and len(set(r.date for r in rows)) == 3
    ticks = set()
    for r in rows:
        a = depths[r.tag]
        assert api['history'](a[:r.t+1], r.t, False) == (r.w, r.b, r.c)
        ix = {(r.tag, i) for i in range(r.t + 1, r.t + 51)}
        assert ticks.isdisjoint(ix)
        ticks.update(ix)
        assert np.median(a[r.t+41:r.t+51]) - np.median(a[r.t+1:r.t+11]) == r.y
    err = []
    for r in rows:
        h = r.c + 0.5 * (r.c - r.b)
        step = copysign(.10, r.c)
        err.append([abs(v - r.y) for v in (h, h - step * r.flag, r.c, h - step)])
    err = np.array(err)
    counts = [(err[:, 0] > err[:, 1]).sum(), (err[:, 0] == err[:, 1]).sum(),
              (err[:, 0] < err[:, 1]).sum()]
    assert counts == [16, 52, 13]
    losses = weights(rows) @ err
    np.testing.assert_array_equal(np.round(losses, 6), [.368370, .359609, .287241, .357933])
    np.testing.assert_allclose(losses, [summary[k] for k in ('H', 'primary', 'persistence', 'always')],
                               rtol=0, atol=1e-12)
    if verbose:
        print('verified sources', 1 + len(calls), 'retained', len(rows), 'stretches', sum(r.flag for r in rows))
        print('wins ties losses', *counts, 'distinct recipient target ticks', len(ticks))
        print('parent H primary persistence always', show(losses))
        for date in sorted(set(r.date for r in rows)):
            sub = [r for r in rows if r.date == date]
            print('day', date, 'n', len(sub), 'stretches', sum(r.flag for r in sub))
    return rows


def design(rows):
    b, c, y = np.array([(r.b, r.c, r.y) for r in rows]).T
    flag = np.array([r.flag for r in rows], dtype=bool)
    return np.column_stack((c - b, -np.sign(c) * ~flag, -np.sign(c) * flag)), y - c


def loss(rows, theta):
    x, z = design(rows)
    return float(weights(rows) @ np.abs(z - x @ theta))


def solve(rows, extra):
    n = len(rows)
    x, z = design(rows)
    e = np.eye(n)
    # theta = k, r, s. Each slack bounds the magnitude of one signed error.
    gap = np.r_[0., -1., 1., np.zeros(n)]
    a = np.vstack([np.c_[x, -e], np.c_[-x, -e], -gap])
    b = np.r_[z, -z, 0.]
    bounds = [(0, 1), (0, .20), (0, .20)] + [(0, None)] * n
    objectives = [np.r_[np.zeros(3), weights(rows)]]
    if extra:
        objectives.append(gap)
    objectives.extend(np.eye(n + 3)[:2])
    constraints, targets = ([], []) if extra else ([gap], [0.])
    optimal = []
    for obj in objectives:
        fit = linprog(obj, A_ub=a, b_ub=b, A_eq=np.array(constraints) if constraints else None,
                      b_eq=np.array(targets) if targets else None, bounds=bounds, method='highs',
                      options={'primal_feasibility_tolerance': 1e-9, 'dual_feasibility_tolerance': 1e-9})
        if not fit.success:
            raise RuntimeError(fit.message)
        optimal.append(fit.fun)
        constraints.append(obj)
        targets.append(fit.fun)
    theta = fit.x[:3].copy()
    theta[np.abs(theta) < 1e-12] = 0.
    k, r, s = theta
    assert -1e-8 <= k <= 1 + 1e-8 and min(r, s) >= -1e-8 and max(r, s) <= .2 + 1e-8
    assert r <= s + 1e-8 and (extra or abs(s - r) <= 1e-8)
    np.testing.assert_allclose(np.array(constraints) @ fit.x, targets, rtol=0, atol=1e-8)
    v = loss(rows, theta)
    assert abs(v - optimal[0]) < 1e-8 and abs(v - minimum(rows, extra)) < 1e-8
    return theta


def fit_pair(rows):
    u, f = [solve(rows, extra) for extra in (False, True)]
    assert loss(rows, f) <= loss(rows, u) + 1e-8 <= loss(rows, np.zeros(3)) + 2e-8
    return u, f


def scores(test, pair):
    u, f, p = [loss(test, theta) for theta in (*pair, np.zeros(3))]
    return np.array([u, f, p, u - f, p - f])


def run(rows, stage):
    global minimum
    minimum = runpy.run_path(str(Path(__file__).with_name('be_weighted.py')))['minimum']
    if stage == 2:
        pair = fit_pair(rows)
        print('all dates U k r s', show(pair[0]), 'F k r s', show(pair[1]))
        result = scores(rows, pair)
        print('oracle U F P U-F P-F', show(result))
        print('below 0.01 m', bool(result[3] < .01))
    elif stage == 3:
        cross(rows, 'observed')
    else:
        challenges(rows)


def cross(rows, label):
    print(label, 'order of scores U F P U-F P-F')
    output = []
    for day in sorted(set(r.date for r in rows)):
        train = [r for r in rows if r.date != day]
        test = [r for r in rows if r.date == day]
        assert not {r.date for r in train}.intersection(r.date for r in test)
        pair = fit_pair(train)
        values = scores(test, pair)
        output.append(values)
        print('day', day, 'N', len(test), 'U k r s', show(pair[0]), 'F k r s', show(pair[1]),
              'scores', show(values))
    a = np.array(output)
    assert len(a) == 3
    omitted = (a.sum(axis=0) - a) / 2
    print(label, 'mean', show(a.mean(axis=0)))
    print('omit scored date U-F min max', show([min(omitted[:, 3]), max(omitted[:, 3])]),
          'P-F min max', show([min(omitted[:, 4]), max(omitted[:, 4])]))
    return a


def challenges(rows):
    variants = {
        'earlier': [r._replace(b=r.w, c=r.b, y=r.c) for r in rows],
        'displaced': [r._replace(flag=r.shifted) for r in rows],
        'planted': [r._replace(y=r.c - copysign(.20, r.c) * r.flag) for r in rows],
        'null': [r._replace(y=r.c) for r in rows]
    }
    results = {k: cross(v, k) for k, v in variants.items()}
    print('positive control', bool(results['planted'][:, 3].mean() >= .01))
    print('zero control', bool(np.max(np.abs(results['null'][:, 3])) < 1e-8))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    stage = int(sys.argv[1])
    assert stage in (1, 2, 3, 4)
    rows = parent(*map(Path, sys.argv[2:]), stage == 1)
    if stage > 1:
        run(rows, stage)
