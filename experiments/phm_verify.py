import numpy as np


def check(y, X, groups, rec):
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    groups = np.asarray(groups)
    rec = np.asarray(rec)
    if y.ndim != 1 or X.ndim != 2 or groups.ndim != 1 or rec.ndim != 1 or not (len(y) == len(X) == len(groups) == len(rec)):
        raise ValueError('incompatible input shapes')
    if len(np.unique(groups)) < 2:
        raise ValueError('at least two groups are required')
    out = np.empty(len(y), dtype=float)
    for group in np.unique(groups):
        test = groups == group
        train = ~test
        _, inv, counts = np.unique(rec[train], return_inverse=True, return_counts=True)
        weights = 1.0 / counts[inv]
        root = np.sqrt(weights)
        a = np.vstack((X[train] * root[:, None], np.sqrt(1e-6) * np.eye(X.shape[1])))
        b = np.concatenate((y[train] * root, np.zeros(X.shape[1])))
        coef = np.linalg.lstsq(a, b, rcond=None)[0]
        out[test] = X[test] @ coef
    return out


def _peaks(value):
    result = []
    for item in value.split():
        ms, strength = item.split('/')
        result.append((float(ms), float(strength)))
    return result


def _main(peaks):
    eligible = [p for p in peaks if 4.3 < p[0] < 9.0]
    if not eligible or eligible[0][1] < 12:
        return None
    if len(eligible) > 1 and eligible[0][1] < 2 * eligible[1][1]:
        return None
    return eligible[0]


def classify(target, previous):
    a, b = _peaks(target), _peaks(previous)
    ma, mb = _main(a), _main(b)
    if ma is None or mb is None:
        return 0
    gap = abs(ma[0] - mb[0])
    if gap < 0.1:
        return 1
    if gap <= 0.3:
        return 0
    if any(abs(p[0] - mb[0]) < .12 and p[1] >= max(4.0, .15 * ma[1]) for p in a):
        return 0
    if any(abs(p[0] - ma[0]) < .12 and p[1] >= max(4.0, .15 * mb[1]) for p in b):
        return 0
    return -1


if __name__ == '__main__':
    y = np.array([1., 3., 3., 3., 5., 7.])
    x = np.ones((6, 1))
    groups = np.array([0, 1, 1, 1, 1, 2])
    rec = np.array(['a', 'b', 'b', 'b', 'c', 'd'])
    result = check(y, x, groups, rec)
    assert np.isclose(result[0], 5., atol=3e-6)
    changed = y.copy()
    changed[0] = 999
    assert check(changed, x, groups, rec)[0] == result[0]
    assert classify('5/20', '5.05/20') == 1
    assert classify('5/20', '6/20') == -1
    assert classify('5/20 6/4', '6/20') == 0
    assert classify('4.3/20', '6/20') == 0
    assert classify('5/20 5.5/11', '6/20') == 0
    print('phm_verify: synthetic fixtures passed')
