"""Independent aggregate locality identity and matched-cell checker."""

import numpy as np


def verify(d, f, m, at, keys, radius, expected):
    """Verify per-tick locality and the case-versus-cell aggregate contrast.

    Each occurrence in ``at`` is a case; repeated indices retain their weight.
    Control-cell means contain each eligible tick exactly once.
    Returns the computed contrast, or raises ValueError/AssertionError.
    """
    d, f, m = (np.asarray(x, dtype=float) for x in (d, f, m))
    if any(x.ndim != 1 or not np.all(np.isfinite(x)) for x in (d, f, m)):
        raise ValueError("d, f, and m must be finite one-dimensional arrays")
    n = len(d)
    if len(f) != n or len(m) != n or len(keys) != n:
        raise ValueError("tick arrays and keys must have equal lengths")
    indices = np.asarray(at)
    if indices.ndim != 1 or not np.issubdtype(indices.dtype, np.integer):
        raise ValueError("at must be a one-dimensional integer array")
    if not len(indices) or np.any(indices < 0) or np.any(indices >= n):
        raise ValueError("at must contain valid case indices")
    if not np.isfinite(radius) or radius <= 0 or not np.isfinite(expected):
        raise ValueError("radius must be positive and expected must be finite")

    def gain(t):
        return np.abs(t - f) - np.abs(t - m)

    q = gain(d) - (gain(d - radius) + gain(d + radius)) / 2
    independent = np.maximum(radius - np.abs(d - m), 0) - np.maximum(
        radius - np.abs(d - f), 0
    )
    np.testing.assert_allclose(q, independent, rtol=0, atol=1e-7)

    cells = {}
    for key, value in zip(keys, q):
        total, count = cells.get(key, (0.0, 0))
        cells[key] = (total + float(value), count + 1)
    controls = np.array([cells[keys[i]][0] / cells[keys[i]][1] for i in indices])
    contrast = float(np.mean(q[indices] - controls))
    np.testing.assert_allclose(contrast, expected, rtol=0, atol=1e-7)
    return contrast


def fixtures():
    """Exercise boundary, localization, grouping, and repeated-case behavior."""
    # At and outside the radius, including a target far from both endpoints.
    verify([0, 0, 100], [1, 2, 0], [0, 1, 1], [0, 1, 2],
           ["a", "a", "b"], 1, 0)
    # Equal, far-away movements cannot produce localized gain.
    verify([0, 0], [10, 20], [11, 21], [0], ["a", "a"], 1, 0)
    # An approach gives Q=1; its cell includes the zero-gain control.
    verify([0, 0], [2, 2], [0, 2], [0], ["a", "a"], 1, 0.5)
    # Repeated cases are weighted repeatedly, and cells stay distinct.
    verify([0, 0, 0, 0], [2, 2, 2, 2], [0, 2, 0, 2],
           [0, 0, 3], ["a", "a", "b", "b"], 1, 1 / 6)


if __name__ == "__main__":
    fixtures()
