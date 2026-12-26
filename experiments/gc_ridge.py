"""Small independent scorer for the gap-clock panels.

The fitting rule is deliberately local: every test block is omitted from its
fit.  Rows in each remaining block have equal total weight, and the predictors
are standardized with those same weights before a ridge fit.
"""

import numpy as np


_RIDGE = 0.1


def _features(rows, both):
    """Return a numeric feature matrix made from Issue records."""
    if not rows:
        return np.empty((0, 0), dtype=float)
    own = np.asarray([row.own for row in rows], dtype=float)
    if own.ndim == 1:
        own = own[:, None]
    if not both:
        return own
    other = np.asarray([row.other for row in rows], dtype=float)
    if other.ndim == 1:
        other = other[:, None]
    if len(other) != len(own):
        raise ValueError("own and other feature rows have different lengths")
    return np.column_stack((own, other))


def _row_weights(groups):
    """Give every block the same total weight, and every row in it its share."""
    groups = np.asarray(groups)
    unique, inverse, counts = np.unique(groups, return_inverse=True,
                                        return_counts=True)
    if not len(unique):
        raise ValueError("cannot fit with no training rows")
    return 1.0 / (len(unique) * counts[inverse])


def _fit_one(x, y, groups):
    """Fit one weighted, standardized ridge model and return its parameters."""
    w = _row_weights(groups)
    level = float(w @ y)
    mean = w @ x
    scale = np.sqrt(w @ (x - mean) ** 2)
    scale = np.where(scale < 1e-9, 1.0, scale)
    z = (x - mean) / scale

    # Augmenting the weighted least-squares system avoids a matrix inverse and
    # remains well behaved when predictors are collinear.
    root_w = np.sqrt(w)
    lhs = np.vstack((z * root_w[:, None], np.sqrt(_RIDGE) * np.eye(x.shape[1])))
    rhs = np.concatenate((root_w * (y - level), np.zeros(x.shape[1])))
    beta, _, _, _ = np.linalg.lstsq(lhs, rhs, rcond=None)
    return level, mean, scale, beta


def fit(train, test, both=True):
    """Predict outcomes for ``test`` using block-held-out fits.

    ``train`` and ``test`` are sequences of ``(Issue, float)`` pairs.  For
    each test block, all rows in that block are omitted from training.  The
    test block is required to occur in ``train`` so that a missing-group typo
    cannot silently turn into an in-sample prediction.
    """
    if not train:
        raise ValueError('empty training sample')
    if not test:
        return np.empty(0, dtype=float)
    train_rows = [pair[0] for pair in train]
    train_y = np.asarray([pair[1] for pair in train], dtype=float)
    train_g = np.asarray([row.group for row in train_rows])
    test_rows = [pair[0] for pair in test]
    test_g = np.asarray([row.group for row in test_rows])
    known = set(train_g.tolist())
    if any(group not in known for group in set(test_g.tolist())):
        raise ValueError("every test group must occur in train")
    x = _features(train_rows, both)
    tx = _features(test_rows, both)
    prediction = np.empty(len(test), dtype=float)
    for group in np.unique(test_g):
        held_out = test_g == group
        use = train_g != group
        if not np.any(use):
            raise ValueError("a test group has no other training blocks")
        level, mean, scale, beta = _fit_one(x[use], train_y[use], train_g[use])
        prediction[held_out] = level + ((tx[held_out] - mean) / scale) @ beta
    return prediction


def weights(test):
    """Return normalized block-by-sign evaluation weights for ``test``."""
    rows = [pair[0] if isinstance(pair, (tuple, list)) and len(pair) == 2 else pair
            for pair in test]
    if not rows:
        return np.empty(0, dtype=float)
    groups = np.asarray([row.group for row in rows])
    signs = np.asarray([row.sign for row in rows])
    result = np.zeros(len(rows), dtype=float)
    for group in np.unique(groups):
        in_group = groups == group
        if set(signs[in_group].tolist()) != {-1, 1}:
            continue
        for sign in (-1, 1):
            selected = in_group & (signs == sign)
            result[selected] = 0.5 / selected.sum()
    total = result.sum()
    if total <= 0:
        raise ValueError("test has no block containing both signs")
    return result / total
