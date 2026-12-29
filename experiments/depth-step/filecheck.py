"""Independent FL36b fixed-threshold file-mean verification; NumPy only."""
import numpy as np


def _maximum_mean(mandatory, optional):
    """Root of mandatory deviations plus positive optional deviations.

    A file with no mandatory rows may be absent, contributing zero.
    No contribution sorting or selection by rank is used.
    """
    mandatory = np.asarray(mandatory, dtype=np.longdouble)
    optional = np.asarray(optional, dtype=np.longdouble)
    values = np.concatenate((mandatory, optional))
    if not len(values):
        return 0.0
    low, high = np.min(values), np.max(values)
    for _ in range(160):
        trial = (low+high)/2
        deviation = np.sum(mandatory-trial) + np.sum(np.maximum(optional-trial, 0))
        if deviation > 0:
            low = trial
        else:
            high = trial
    result = float((low+high)/2)
    return max(0.0, result) if not len(mandatory) else result


def file_margins(actual, own, full, file):
    """Return each input file's optimal mean advantage minus .05 own loss.

    actual contains depth changes, with NaNs marking optional outcomes.
    All finite outcomes are mandatory. Missing residuals are completed at
    (full-own)/.05 and their contributions scored by actual squared errors.
    Returned margins omit the common represented-file-count divisor.
    """
    actual, own, full = [np.asarray(v, dtype=np.longdouble) for v in (actual, own, full)]
    file = np.asarray(file)
    if any(v.ndim != 1 for v in (actual, own, full, file)):
        raise ValueError('All inputs must be one-dimensional')
    if not (len(actual) == len(own) == len(full) == len(file)):
        raise ValueError('Input lengths must match')
    if not np.issubdtype(file.dtype, np.integer) or np.any((file < 0) | (file > 328)):
        raise ValueError('File indices must be integers in 0..328')
    if not np.all(np.isfinite(own)) or not np.all(np.isfinite(full)) or np.any(np.isinf(actual)):
        raise ValueError('Predictions must be finite; outcomes must be finite or NaN')
    missing = np.isnan(actual)
    completed = actual.copy()
    threshold = np.longdouble('0.05')
    completed[missing] = own[missing] + (full[missing]-own[missing])/threshold
    own_loss = (completed-own)**2
    full_loss = (completed-full)**2
    contribution = own_loss-full_loss-threshold*own_loss
    result = {}
    for label in np.unique(file):
        selected = file == label
        result[int(label)] = _maximum_mean(contribution[selected & ~missing],
                                          contribution[selected & missing])
    return result


def synthetic():
    """Exhaust all optional subsets on constructed and random tiny files."""
    rng = np.random.default_rng(3602)
    cases = [
        ([2., np.nan, np.nan, np.nan], [0., 0., 0., 0.], [1., 2., 0., -1.], [0, 0, 1, 1]),
        ([1., np.nan, np.nan], [0., 0., 0.], [0., 0., 0.], [0, 0, 1]),
        ([1., 2.], [0., 0.], [1., -1.], [2, 2]),
    ]
    for _ in range(50):
        actual = rng.normal(size=8)
        actual[rng.random(8) < .65] = np.nan
        cases.append((actual, rng.normal(size=8), rng.normal(size=8), [0, 1, 0, 1, 2, 2, 3, 3]))
    for actual, own, full, labels in cases:
        actual, own, full = [np.asarray(v, dtype=float) for v in (actual, own, full)]
        labels = np.asarray(labels)
        received = file_margins(actual, own, full, labels)
        for label in np.unique(labels):
            mandatory = np.flatnonzero((labels == label) & ~np.isnan(actual))
            optional = np.flatnonzero((labels == label) & np.isnan(actual))
            best = -np.inf
            for mask in range(1 << len(optional)):
                chosen = [optional[j] for j in range(len(optional)) if mask & (1 << j)]
                ids = np.array(list(mandatory)+chosen, dtype=int)
                if not len(ids):
                    score = 0.
                else:
                    outcomes = actual[ids].copy()
                    missing = np.isnan(outcomes)
                    outcomes[missing] = own[ids[missing]] + (full[ids[missing]]-own[ids[missing]])/.05
                    lo = np.mean((outcomes-own[ids])**2)
                    lf = np.mean((outcomes-full[ids])**2)
                    score = lo-lf-.05*lo
                best = max(best, score)
            np.testing.assert_allclose(received[int(label)], best, rtol=1e-12, atol=1e-10)
    # Directly test the optional-only absent-file case with negative values.
    assert _maximum_mean([], [-3., -1.]) == 0.
    assert _maximum_mean([], [0., 0.]) == 0.
    print('fl36-filecheck: exhaustive synthetic subset checks passed')


if __name__ == '__main__':
    synthetic()
