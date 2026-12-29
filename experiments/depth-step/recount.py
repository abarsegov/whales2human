"""Independent FL36 verification; NumPy only, no data reads or side effects.

verify(rows) accepts roster.assemble(roster.tables())[0]. Outcomes are depths;
models predict depth change. Extrema are found by bisection of direct completed
array loss differences, not by solving the quadratic for the limiting score.
"""
import numpy as np


def _weights(rows):
    keys = [(r['rec'], r['file']) for r in rows]
    counts = {}
    for key in keys:
        counts[key] = counts.get(key, 0) + 1
    return np.array([1.0 / (len(counts) * counts[k]) for k in keys])


def _predict(train, later, full):
    def design(rr):
        return np.array([list(r['x']) + ([r['a']] if full else [])
                         for r in rr], dtype=float)
    x, z = design(train), design(later)
    y = np.array([r['y'] - r['x'][0] for r in train], dtype=float)
    w = _weights(train)
    center = np.sum(w[:, None] * x, axis=0)
    scale = np.sqrt(np.sum(w[:, None] * (x-center)**2, axis=0))
    active = np.ptp(x, axis=0) != 0
    x = np.column_stack((np.ones(len(x)), (x[:, active]-center[active])/scale[active]))
    z = np.column_stack((np.ones(len(z)), (z[:, active]-center[active])/scale[active]))
    coefficient, _, rank, _ = np.linalg.lstsq(x*np.sqrt(w[:, None]), y*np.sqrt(w), rcond=None)
    if rank != x.shape[1]:
        raise ValueError('Rank loss in independently fitted main model')
    return z @ coefficient


def _extrema(o, f, changes, weights, lower=None, groups=None):
    """Find sharp infimum/supremum; zero can be an unattained limit.

    For trial t, extremize saving_loss - t*own_loss. The missing
    residual stationary value is (f-o)/t, projected to the requested
    common-residual space or clipped to its physical lower bound.
    Evaluate that completed array by its two actual squared losses.
    """
    o, f, changes, weights = [np.asarray(v, dtype=float) for v in (o, f, changes, weights)]
    missing = np.isnan(changes)
    known = ~missing
    if not np.any(known) or np.sum(weights[known]*(changes[known]-o[known])**2) <= 0:
        raise ValueError('Positive observed own loss required')
    if not np.any(missing):
        a = np.sum(weights*(changes-o)**2)
        return (float(1-np.sum(weights*(changes-f)**2)/a),)*2
    delta = (f-o)[missing]
    wm = weights[missing]
    if groups is not None:
        group_labels = list(groups)
        index, names = [], {}
        for label in group_labels:
            if label not in names:
                names[label] = len(names)
            index.append(names[label])
        index = np.asarray(index)
        mean = np.bincount(index, weights=wm*delta)/np.bincount(index, weights=wm)
        direction = mean[index]
    else:
        direction = delta
    floor = None if lower is None else np.asarray(lower, dtype=float)

    def evaluate(t):
        residual = direction/t
        if floor is not None:
            residual = np.maximum(residual, floor)
        completed = changes.copy()
        completed[missing] = o[missing]+residual
        # Extended precision keeps the direct difference stable at small t.
        completed = completed.astype(np.longdouble)
        own = np.sum(weights.astype(np.longdouble)*(completed-o)**2)
        full = np.sum(weights.astype(np.longdouble)*(completed-f)**2)
        saving = own-full
        return float((saving-t*own)/own), float(saving/own)

    answers = []
    for sign in (-1., 1.):
        # At a positive trial: maximum objective; negative: minimum.
        # Find a bracket in absolute ratio units, including the limit 0.
        hi = 1.
        for _ in range(1024):
            objective, _ = evaluate(sign*hi)
            if sign*objective <= 0:
                break
            hi *= 2.
        else:
            raise ArithmeticError('Could not bracket fractional extremum')
        lo = 0.
        for _ in range(150):
            mid = (lo+hi)/2
            objective, _ = evaluate(sign*mid)
            if sign*objective > 0:
                lo = mid
            else:
                hi = mid
        if lo == 0:
            answers.append(0.)
        else:
            _, actual_score = evaluate(sign*((lo+hi)/2))
            answers.append(actual_score)
    return tuple(answers)


def verify(rows):
    train = [r for r in rows if r['side'] == 0 and r['x'] is not None and r['y'] is not None]
    later = [r for r in rows if r['side'] == 1 and r['x'] is not None]
    if not train or not later:
        raise ValueError('Need observed training rows and current-depth evaluation rows')
    o, f = _predict(train, later, False), _predict(train, later, True)
    changes = np.array([np.nan if r['y'] is None else r['y']-r['x'][0] for r in later])
    missing = np.isnan(changes)
    weights = _weights(later)
    floor = -np.array([r['x'][0] for r in later], dtype=float)[missing]-o[missing]
    labels = [(r['rec'], r['file']) for r, miss in zip(later, missing) if miss]
    return {
        'free': _extrema(o, f, changes, weights),
        'nonnegative': _extrema(o, f, changes, weights, lower=floor),
        'file': _extrema(o, f, changes, weights, groups=labels),
        'global': _extrema(o, f, changes, weights, groups=[0]*sum(missing)),
        'equal': _extrema(o, f, changes, np.full(len(later), 1./len(later))),
    }


def _synthetic_checks():
    # One observed residual 1; one missing; d=1 only at missing row.
    # Known mathematical roots (-1 +/- sqrt(5))/2, independently of search.
    expected = ((-1-np.sqrt(5))/2, (-1+np.sqrt(5))/2)
    result = _extrema([0, 0], [0, 1], [1, np.nan], [.5, .5])
    np.testing.assert_allclose(result, expected, atol=1e-12)
    assert result[1] > .05
    physical = _extrema([0, 0], [0, 1], [1, np.nan], [.5, .5], lower=[0])
    np.testing.assert_allclose(physical, (-1, expected[1]), atol=1e-12)
    # Repeated file labels share the same residual, even nonadjacently.
    args = ([0]*4, [0, 1, -1, 1], [1, np.nan, np.nan, np.nan], [.25]*4)
    free = _extrema(*args)
    by_file = _extrema(*args, groups=['a', 'b', 'a'])
    global_ = _extrema(*args, groups=['a']*3)
    assert free[0] <= by_file[0] <= global_[0] <= global_[1] <= by_file[1] <= free[1]
    np.testing.assert_allclose(free, by_file, atol=1e-12)
    # Zero projected direction: finite negative extremum, supremum zero.
    zero = _extrema([0]*3, [0, 1, -1], [1, np.nan, np.nan], [1/3]*3, groups=[0, 0])
    np.testing.assert_allclose(zero, (-2, 0), atol=1e-12)
    # Exact independent WLS recovery, including a constant design column.
    rng = np.random.default_rng(36)
    rows = []
    for i in range(120):
        x = list(rng.normal(size=3)) + [7.]
        a = float(rng.normal())
        y = x[0] + 2 + 3*x[1] - x[2] + .2*a
        rows.append(dict(x=x, a=a, y=y, side=int(i >= 90), rec='r', file=str(i//3)))
    predictions = _predict(rows[:90], rows[90:], True)
    np.testing.assert_allclose(predictions, [r['y']-r['x'][0] for r in rows[90:]], atol=1e-12)
    print('fl36-recount: synthetic root, constraint, grouping and fit checks passed')


if __name__ == '__main__':
    _synthetic_checks()
