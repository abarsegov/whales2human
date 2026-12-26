"""Independent, standard-library reference for held-date forecasts."""

from collections import Counter
from math import fsum, isfinite


def reference(rows, timing):
    """Return six forecasts per row, fitting each model on the other dates."""
    if len(rows) != len(timing):
        raise ValueError("rows and timing must have equal length")
    if any(not isfinite(t) or t < 0 for t in timing):
        raise ValueError("timing must contain finite nonnegative values")
    dates = {row[0] for row in rows}
    if len(dates) != 3:
        raise ValueError("exactly three distinct dates are required")
    if any(len(row) != 7 or any(not isfinite(v) for v in row[1:]) for row in rows):
        raise ValueError("each row must contain a date and six finite values")

    result = [None] * len(rows)
    for held in dates:
        train = [i for i, row in enumerate(rows) if row[0] != held]
        counts = Counter(rows[i][0] for i in train)
        weights = [1.0 / (len(counts) * counts[rows[i][0]]) for i in train]

        def moment(left, right):
            return fsum(w * a * b for w, a, b in zip(weights, left, right))

        models = []
        for h_index, j_index, y_index in ((1, 3, 5), (2, 4, 6)):
            h = [rows[i][h_index] for i in train]
            z = [rows[i][h_index] * timing[i] for i in train]
            residual = [rows[i][y_index] - rows[i][j_index] for i in train]
            hh = moment(h, h)
            zz = moment(z, z)
            bh = moment(h, residual) / hh if hh > 1e-12 else 0.0
            bz = moment(z, residual) / zz if zz > 1e-12 else 0.0
            projection = moment(h, z) / hh if hh > 1e-12 else 0.0
            orthogonal = [zi - projection * hi for hi, zi in zip(h, z)]
            oo = moment(orthogonal, orthogonal)
            bo = moment(orthogonal, residual) / oo if oo > 1e-12 else 0.0
            models.append((bh, bz, projection, bo, h_index, j_index))

        for i, row in enumerate(rows):
            if row[0] != held:
                continue
            forecasts = []
            for bh, bz, projection, bo, h_index, j_index in models:
                h = row[h_index]
                z = h * timing[i]
                baseline = row[j_index]
                forecasts.extend(max(0.0, baseline + 0.8 * correction) for correction in (
                    bh * h, bz * z, bh * h + bo * (z - projection * h)
                ))
            result[i] = tuple(forecasts)
    return result


def _tests():
    from math import isclose

    def close(a, b):
        assert isclose(a, b, rel_tol=1e-10, abs_tol=1e-10), (a, b)

    # Equal date weights despite unequal row counts; held observations cannot fit themselves.
    rows = [('a', 1., 1., 0., 0., 100., 100.),
            ('b', 1., 1., 0., 0., 2., 2.),
            ('b', 1., 1., 0., 0., 2., 2.),
            ('c', 1., 1., 0., 0., 4., 4.)]
    out = reference(rows, [1., 1., 1., 1.])
    for value in out[0]:
        close(value, 2.4)
    changed = rows.copy()
    changed[0] = ('a', 1., 1., 0., 0., -999., -999.)
    assert reference(changed, [1., 1., 1., 1.])[0] == out[0]
    # Distinct timings recover the two-column correction; B is independently fitted.
    rows = [('a', 1., 1., 1., 1., 0., 0.),
            ('b', 1., 1., 1., 1., 3., -9.),
            ('c', 1., 1., 1., 1., 5., -9.)]
    out = reference(rows, [3., 1., 2.])[0]
    close(out[2], 5.8)
    close(out[5], 0.)
    # A zero interaction column is unsupported and does not affect the joint fit.
    out = reference(rows, [0., 0., 0.])[0]
    close(out[1], 1.)
    close(out[0], out[2])
    print('synthetic tests passed')


if __name__ == '__main__':
    _tests()
