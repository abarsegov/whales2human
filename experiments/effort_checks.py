"""Offline checks for ELV-04 score attribution and disjoint-control bounds."""

from itertools import combinations
import numpy as np


def verify(score, bounds):
    """Check supplied functions on deterministic toy and exhaustive small cases.

    Returns JSON-compatible counts; raises AssertionError on any mismatch.
    This does not perform the real-data reconstruction or clean-export checks.
    """
    counts = {"attribution_cases": 0, "scale_cases": 0, "bounds_cases": 0}

    def check_score(B, A, b, a, expected):
        result = score(B, A, np.asarray(b, dtype=float), np.asarray(a, dtype=float))
        assert isinstance(result, np.ndarray) and result.shape == (len(b), 5)
        np.testing.assert_allclose(result, np.asarray(expected, dtype=float), rtol=1e-12, atol=1e-12)
        counts["attribution_cases"] += 1

    check_score(1, 2, [1], [1], [[.5, 0, .5, .5, 0]])
    check_score(1, 1, [2], [1], [[0, .5, .5, 0, .5]])
    check_score(1, 1, [1], [1], [[0, 0, 0, 0, 0]])
    # Ties in the change, later level, and baseline respectively.
    check_score(2, 4, [1, 1, 2], [2, 4, 1],
                [[.5, -.5, 0, .5, -.5], [0, -.5, -.5, 0, -.5],
                 [.5, 0, .5, .5, 0]])
    b = np.array([1., 2., 3., 4.])
    a = np.array([2., 4., 1., 5.])
    original = score(2., 4., b, a)
    for factor in (0.125, 3., 100.):
        scaled = score(2. * factor, 4. * factor, b * factor, a * factor)
        assert isinstance(scaled, np.ndarray) and scaled.shape == (4, 5)
        np.testing.assert_allclose(scaled, original, rtol=1e-12, atol=1e-12)
        counts["scale_cases"] += 1

    def check_bounds(q, x):
        q = np.asarray(q, dtype=int)
        x = np.asarray(x, dtype=float)
        choices = []
        for size in range(1, len(q) + 1):
            for idx in combinations(range(len(q)), size):
                if all(q[j] - q[i] >= 51 for i, j in zip(idx, idx[1:])):
                    choices.append((size, x[list(idx)].mean(axis=0)))
        largest = max(size for size, _ in choices)
        means = np.array([v for size, v in choices if size == largest])
        actual = bounds(q.copy(), x.copy())
        assert isinstance(actual, (tuple, list)) and len(actual) == 3
        n, low, high = actual
        assert n == largest
        assert isinstance(low, np.ndarray) and isinstance(high, np.ndarray)
        assert low.shape == high.shape == (x.shape[1],)
        np.testing.assert_allclose(low, means.min(axis=0), rtol=1e-12, atol=1e-12)
        np.testing.assert_allclose(high, means.max(axis=0), rtol=1e-12, atol=1e-12)
        counts["bounds_cases"] += 1

    check_bounds([0], [[2, -1]])
    check_bounds([0, 50], [[1, 4], [3, -2]])
    check_bounds([0, 51], [[1, 4], [3, -2]])
    check_bounds([0, 50, 51, 100, 102], [[0, 3], [4, -1], [-2, 7], [9, 0], [1, 5]])
    check_bounds([0, 0, 51, 101, 102], [[2, 9], [7, -3], [0, 2], [4, 6], [-5, 8]])
    rng = np.random.default_rng(70941)
    for _ in range(80):
        n = int(rng.integers(1, 10))
        q = np.sort(rng.integers(0, 240, size=n))
        x = rng.integers(-20, 21, size=(n, 4)).astype(float) / 7
        check_bounds(q, x)
    return counts
