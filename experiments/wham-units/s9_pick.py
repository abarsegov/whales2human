"""Deterministic local-window embeddings and annotation-free cosine retrieval.

All arithmetic uses float64. Retrieval processes one temporal offset at a
time, so its temporary similarity storage is O(number_queries * library_size).
The returned weights necessarily occupy O(33 * queries * library_size).
"""

import numpy as np


_EPS = 1e-12


def _array(value, name, ndim):
    value = np.asarray(value)
    if value.ndim != ndim or value.dtype.kind != "f":
        raise ValueError(f"{name} must be a {ndim}-dimensional real floating array")
    value = np.asarray(value, dtype=np.float64)
    if not np.isfinite(value).all():
        raise ValueError(f"{name} must contain only finite values")
    return value


def _unit(value):
    """Normalize last axes without overflowing squared norms."""
    scale = np.max(np.abs(value), axis=-1, keepdims=True)
    scaled = np.divide(value, scale, out=np.zeros_like(value), where=scale > 0)
    length = np.sqrt(np.sum(scaled * scaled, axis=-1, keepdims=True))
    threshold = np.divide(_EPS, length, out=np.full_like(length, np.inf),
                          where=length > 0)
    return np.divide(scaled, length, out=np.zeros_like(value),
                     where=(length > 0) & (scale > threshold))


def embed(x):
    """Return centered shape and mean-level unit vectors at all 33 offsets."""
    x = _array(x, "x", 3)
    if x.shape[1] != 40 or x.shape[2] == 0:
        raise ValueError("x must have shape (n, 40, d), with d > 0")
    # sliding_window_view appends time last; transpose restores time-major order.
    windows = np.lib.stride_tricks.sliding_window_view(x, 8, axis=1)
    windows = windows.transpose(0, 1, 3, 2)
    # Scaling before summation prevents overflow of otherwise finite means.
    mean = np.sum(windows / 8.0, axis=2)
    with np.errstate(over="ignore", invalid="ignore"):
        centered = windows - mean[:, :, None, :]
    if not np.isfinite(centered).all() or not np.isfinite(mean).all():
        raise ValueError("window centering exceeds float64 dynamic range")
    shape = centered.reshape(x.shape[0], 33, 8 * x.shape[2])
    return {"shape": _unit(shape), "level": _unit(mean)}


def pick(q, lib):
    """Split unit weight equally over exact cosine maxima at matching offsets.

    Zero vectors have cosine zero by convention. Inputs are normalized again
    to implement cosine even if callers supply nonunit finite vectors.
    """
    q = _array(q, "q", 3)
    lib = _array(lib, "lib", 3)
    if q.shape[1] != 33 or lib.shape[1] != 33:
        raise ValueError("q and lib must have 33 temporal offsets")
    if q.shape[2] == 0 or q.shape[2] != lib.shape[2] or lib.shape[0] == 0:
        raise ValueError("feature dimensions must agree and library must be nonempty")
    q, lib = _unit(q), _unit(lib)
    weights = np.empty((q.shape[0], 33, lib.shape[0]), dtype=np.float64)
    for offset in range(33):
        similarity = q[:, offset] @ lib[:, offset].T
        maxima = similarity == np.max(similarity, axis=1, keepdims=True)
        weights[:, offset] = maxima / np.sum(maxima, axis=1, keepdims=True)
    return weights


def _test():
    """Engineering checks only; these arrays contain no observational data."""
    import math

    x = (np.arange(3 * 40 * 2, dtype=np.float64).reshape(3, 40, 2) % 17) - 8
    actual = embed(x)
    expected_shape = np.zeros((3, 33, 16))
    expected_level = np.zeros((3, 33, 2))
    for row in range(3):
        for offset in range(33):
            means = [math.fsum(float(x[row, offset + t, d]) for t in range(8)) / 8
                     for d in range(2)]
            flat = [float(x[row, offset + t, d]) - means[d]
                    for t in range(8) for d in range(2)]
            for values, target in ((flat, expected_shape), (means, expected_level)):
                norm = math.sqrt(math.fsum(v * v for v in values))
                target[row, offset] = [v / norm if norm > _EPS else 0 for v in values]
    np.testing.assert_allclose(actual["shape"], expected_shape, atol=1e-15)
    np.testing.assert_allclose(actual["level"], expected_level, atol=1e-15)
    q = actual["shape"][:2]
    lib = actual["shape"]
    result = pick(q, lib)
    reference = np.zeros_like(result)
    for i in range(2):
        for offset in range(33):
            scores = []
            for j in range(3):
                u, v = q[i, offset], lib[j, offset]
                dot = math.fsum(float(a) * float(b) for a, b in zip(u, v))
                norm = math.sqrt(math.fsum(float(a) ** 2 for a in u))
                norm *= math.sqrt(math.fsum(float(b) ** 2 for b in v))
                scores.append(dot / norm if norm else 0)
            winners = [j for j, score in enumerate(scores) if score == max(scores)]
            reference[i, offset, winners] = 1 / len(winners)
    np.testing.assert_array_equal(result, reference)
    zeros = np.zeros((2, 33, 3))
    np.testing.assert_array_equal(pick(zeros, zeros), np.full((2, 33, 2), .5))
    ones = np.ones((2, 33, 3))
    np.testing.assert_array_equal(pick(ones[:1], ones), np.full((1, 33, 2), .5))
    np.testing.assert_array_equal(embed(np.ones((1, 40, 2)))["shape"], 0)
    np.testing.assert_array_equal(_unit(np.array([[1e-12], [0.0]])), 0)
    assert embed(np.zeros((0, 40, 2)))["shape"].shape == (0, 33, 16)
    assert pick(zeros[:0], zeros).shape == (0, 33, 2)
    invalid = [lambda: embed(np.zeros((1, 39, 2))),
               lambda: embed(np.zeros((1, 40, 0))),
               lambda: embed(np.ones((1, 40, 2), dtype=int)),
               lambda: embed(np.full((1, 40, 2), np.nan)),
               lambda: embed(np.ones((1, 40, 2), dtype=complex)),
               lambda: pick(zeros, zeros[:0]),
               lambda: pick(zeros, np.zeros((1, 33, 4))),
               lambda: pick(zeros[:, :32], zeros),
               lambda: pick(zeros, np.full((1, 33, 3), np.inf))]
    for call in invalid:
        try:
            call()
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("PASS: scalar embeddings/cosine, temporal flattening, zeros, ties, validation")


if __name__ == "__main__":
    _test()
