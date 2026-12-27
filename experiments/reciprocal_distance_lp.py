"""Independent linear-program feasibility checks for signed path observations."""
import math

import numpy as np
from scipy.optimize import linprog


def solve(rows, r=1., e=1.5, d=0.075, fixed=None, maximum=None):
    rows = list(rows)
    if not rows or min(r, e, d) < 0:
        raise ValueError('rows must be nonempty and tolerances nonnegative')
    n = len(rows)
    ids = [row[0] for row in rows]
    if len(set(ids)) != n or any(row[3] not in (-1, 1) or row[4] < 0 for row in rows):
        raise ValueError('invalid row identifiers, signs, or depths')
    if any(not all(math.isfinite(float(x)) for x in row) for row in rows):
        raise ValueError('nonfinite row')
    if any(rows[i][1] > rows[i+1][1] for i in range(n-1)):
        raise ValueError('rows must be sorted by time')
    if fixed is not None and (fixed[0] not in ids or fixed[1] < 0):
        raise ValueError('invalid fixed anchor')
    if maximum is not None and maximum not in ids:
        raise ValueError('invalid maximum anchor')
    a, b = [], []
    def add(entries, bound):
        vec = np.zeros(2*n)
        for idx, value in entries:
            vec[idx] += value
        a.append(vec)
        b.append(bound)
    for i, (_, _, y, sign, depth) in enumerate(rows):
        # sign*(y-clock) lies in [-R, R] and above R-2r, up to error.
        add([(i, -1), (n+i, -sign)], e-sign*y)
        add([(i, -1), (n+i, sign)], e+sign*y)
        add([(i, 1), (n+i, sign)], e+2*r+sign*y)
    for i in range(n-1):
        limit = d * (rows[i+1][1]-rows[i][1])
        add([(n+i+1, 1), (n+i, -1)], limit)
        add([(n+i+1, -1), (n+i, 1)], limit)
    bounds = [(float(row[4]), None) for row in rows] + [(None, None)]*n
    if fixed is not None:
        j = ids.index(fixed[0])
        distance = math.hypot(fixed[1], rows[j][4])
        bounds[j] = (distance, distance)
    objective = np.zeros(2*n)
    if maximum is not None:
        objective[ids.index(maximum)] = -1
    result = linprog(objective, A_ub=np.asarray(a), b_ub=np.asarray(b), bounds=bounds, method='highs')
    if result.status == 2:
        return 'infeasible', None
    if result.status == 3:
        return 'unbounded', None
    if not result.success:
        raise RuntimeError('linear program failed: ' + result.message)
    ranges = result.x[:n].tolist()
    clocks = result.x[n:].tolist()
    tol = 1e-7
    for i, (_, _, y, sign, depth) in enumerate(rows):
        R, c = ranges[i], clocks[i]
        z = sign*(y-c)
        if R < depth-tol or z > R+e+tol or z < max(-R, R-2*r)-e-tol:
            raise RuntimeError('invalid LP witness at row {}'.format(ids[i]))
        if i and abs(c-clocks[i-1]) > d*(rows[i][1]-rows[i-1][1])+tol:
            raise RuntimeError('invalid clock drift witness')
    if fixed is not None and abs(ranges[ids.index(fixed[0])]-math.hypot(fixed[1], rows[ids.index(fixed[0])][4])) > tol:
        raise RuntimeError('invalid fixed-distance witness')
    return 'ok', (ranges, clocks)


def selftest():
    rows = [(1, 0., 0., 1, 0.), (2, 1., 0., -1, 0.)]
    status, witness = solve(rows, r=0, e=0, d=0, maximum=1)
    assert status == 'ok' and abs(witness[0][0]) < 1e-7
    shifted = [(i, t, y+123456., s, z) for i, t, y, s, z in rows]
    assert solve(shifted, r=0, e=0, d=0, maximum=1)[0] == 'ok'
    assert solve(rows, r=1, e=0, d=0, fixed=(1, 3.))[0] == 'ok'
    assert solve(rows, r=1, e=0, d=0, fixed=(1, 3.001))[0] == 'infeasible'
    assert solve([(1, 0., 0., 1, 0.), (2, 0., 10., -1, 0.)], r=0, e=0, d=0)[0] == 'infeasible'
    assert solve([(1, 0., 0., 1, 0.), (2, 1., 0., 1, 0.)], maximum=1)[0] == 'unbounded'
    assert solve([(1, 0., 0., 1, 3.), (2, 0., 0., -1, 0.)], r=0, e=0, d=0)[0] == 'infeasible'
    return True


if __name__ == '__main__':
    selftest()
    print('synthetic selftest passed')
