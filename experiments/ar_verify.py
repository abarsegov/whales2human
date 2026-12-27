"""Independent scalar reference for adaptive recipient offsets."""

import math
import numpy as np


def _sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def audit(z, base, marks, logits, targets, precision):
    """Return independently bisected offsets and included counts per target."""
    z, base, marks, logits, targets = map(np.asarray, (z, base, marks, logits, targets))
    if any(a.ndim != 1 for a in (z, base, marks, logits, targets)):
        raise ValueError('inputs must be one-dimensional')
    if not (len(z) == len(base) == len(marks) == len(logits)):
        raise ValueError('minute arrays must have equal lengths')
    if not math.isfinite(precision) or precision <= 0:
        raise ValueError('precision must be finite and positive')
    offsets = np.zeros(len(targets), dtype=float)
    counts = np.zeros(len(targets), dtype=int)
    for i, target in enumerate(targets):
        k = int(target)
        if k != target or not 0 < k <= len(z):
            raise ValueError('target must be an in-range positive integer')
        if not math.isfinite(z[k - 1]) or z[k - 1] < 20:
            continue
        rows = []
        for j in range(k - 2, -1, -1):
            if not (math.isfinite(z[j]) and z[j] >= 20 and base[j]
                    and math.isfinite(marks[j]) and marks[j] in (0, 1)):
                break
            if math.isfinite(logits[j]):
                rows.append((float(logits[j]), float(marks[j])))
        counts[i] = len(rows)
        if not rows:
            continue

        def score(b):
            return precision * b + math.fsum(_sigmoid(x + b) - y for x, y in rows)

        # The likelihood derivative lies in [-n, n], giving a guaranteed bracket.
        limit = len(rows) / precision
        lo, hi = -limit, limit
        for _ in range(200):
            mid = lo + (hi - lo) / 2
            if mid == lo or mid == hi:
                break
            if score(mid) > 0:
                hi = mid
            else:
                lo = mid
        offsets[i] = lo + (hi - lo) / 2
    return offsets, counts


def _test():
    z = np.array([21., 21., 5., 21., 21., 21., 21., 21.])
    base = np.ones(8, dtype=bool)
    marks = np.array([1., 1., 1., 0., 1., 1., 0., 1.])
    logits = np.array([0., 0., 0., 0., np.nan, 0., 999., -999.])
    b, n = audit(z, base, marks, logits, [1, 3, 6, 7], 1.)
    assert n.tolist() == [0, 0, 1, 2]
    assert b[0] == b[1] == 0 and b[2] < 0 and abs(b[3]) < 1e-14
    # Last boundary and later rows are never used as training rows.
    changed = marks.copy(); changed[5:] = 1 - changed[5:]
    changed_logits = logits.copy(); changed_logits[5:] = -1000
    assert np.array_equal(audit(z, base, changed, changed_logits, [6], 1.)[0], b[2:3])
    # Invalid mark or base ends the walk; NaN logit does not.
    marks[4] = np.nan
    assert audit(z, base, marks, logits, [7], 1.)[1][0] == 1
    marks[4] = 1; base[5] = False
    assert audit(z, base, marks, logits, [7], 1.)[1][0] == 0
    base[5] = True; z[5] = np.nan
    assert audit(z, base, marks, logits, [7], 1.)[1][0] == 0
    z[6] = np.nan
    assert audit(z, base, marks, logits, [7], 1.)[1][0] == 0
    x, n = audit([20, 20, 20], [1, 1, 1], [1, 1, 1], [1000, -1000, 0], [3], 0.5)
    assert n[0] == 2 and abs(x[0] - 2) < 1e-12
    x, n = audit([20, 20], [1, 1], [0, 0], [0, 0], [2], 1.)
    assert n[0] == 1 and abs(x[0] + _sigmoid(x[0])) < 1e-14
    for bad in (0, -1, float('nan')):
        try:
            audit([20], [1], [1], [0], [1], bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid precision accepted')
    print('ar_verify: synthetic tests passed')


if __name__ == '__main__':
    _test()
