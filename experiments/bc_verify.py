"""Independent Poisson-binomial likelihood verification."""

import itertools

import numpy as np


def losses(logits, labels):
    """Return arrangement, cardinality, and conditional negative log likelihoods."""
    x = np.asarray(logits, dtype=float)
    y = np.asarray(labels)
    if x.ndim != 2 or not np.isfinite(x).all():
        raise ValueError("logits must be a finite two-dimensional array")
    n, m = x.shape
    if y.shape != (n,) or not np.isin(y, (0, 1)).all():
        raise ValueError("labels must contain n binary values")
    k = int(y.sum())
    log_left = -np.logaddexp(0.0, -x)
    log_right = -np.logaddexp(0.0, x)
    total = -np.where(y[:, None] == 1, log_left, log_right).sum(axis=0)

    # Keep only counts that can still reach the observed total. Each row is a
    # log probability formed from normalized Bernoulli probabilities.
    previous = np.full((k + 1, m), -np.inf)
    previous[0] = 0.0
    for i in range(n):
        current = previous + log_right[i]
        current[1:] = np.logaddexp(current[1:], previous[:-1] + log_left[i])
        previous = current
    count = -previous[k]
    return total, count, total - count


def _test():
    x = np.array([[0.0, 1.5, -1200.0, 1200.0],
                  [2.0, 1.5, 1200.0, -1200.0],
                  [-3.0, 1.5, -1000.0, -1000.0],
                  [0.3, 1.5, 1000.0, 1000.0]])
    for offset in (0.0, 5.0, -5.0):
        for sign in (1.0, -1.0):
            z = sign * x + offset
            for bits in itertools.product((0, 1), repeat=len(z)):
                y = np.array(bits)
                total, count, conditional = losses(z, y)
                scores = []
                for candidate in itertools.product((0, 1), repeat=len(z)):
                    if sum(candidate) == sum(bits):
                        c = np.array(candidate)[:, None]
                        scores.append(np.where(c, -np.logaddexp(0, -z),
                                               -np.logaddexp(0, z)).sum(axis=0))
                expected = -np.logaddexp.reduce(np.array(scores), axis=0)
                np.testing.assert_allclose(count, expected, rtol=1e-12, atol=1e-10)
                np.testing.assert_allclose(conditional, total - expected, rtol=1e-12, atol=1e-10)
                assert np.all(conditional >= -1e-10)
    for y in ([0], [1]):
        total, count, conditional = losses(np.array([[-1000.0, 1000.0]]), y)
        np.testing.assert_allclose(total, count)
        np.testing.assert_allclose(conditional, 0.0, atol=1e-12)
    print("bc_verify: synthetic enumeration passed")


if __name__ == "__main__":
    _test()
