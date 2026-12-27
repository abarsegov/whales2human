"""Independent reference implementations for click tracks and waveform similarity."""

import numpy as np


def track(a, b):
    """Return the longest admissible diagonal run and its earliest start."""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    for values in (a, b):
        if values.ndim != 1 or not np.isfinite(values).all():
            raise ValueError("click times must be finite one-dimensional arrays")
        if np.any(np.diff(values) <= 0):
            raise ValueError("click times must be strictly increasing")

    best = (0, 0, 0)
    for i in range(len(a)):
        for j in range(len(b)):
            n = 0
            previous = None
            sign = None
            while i + n < len(a) and j + n < len(b):
                delay = float(b[j + n] - a[i + n])
                if not 0.03 <= abs(delay) <= 0.29:
                    break
                current_sign = 1 if delay > 0 else -1
                if sign is not None and (current_sign != sign or abs(delay - previous) > 0.004):
                    break
                sign, previous = current_sign, delay
                n += 1
            if n > best[0]:
                best = (n, i, j)
    return best


def similarity(x, y):
    """Maximum normalized absolute overlap dot product across allowed shifts."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    if x.shape != (1184,) or y.shape != (1184,) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("waveforms must be finite one-dimensional arrays of length 1184")
    nx, ny = np.linalg.norm(x), np.linalg.norm(y)
    if nx == 0 or ny == 0 or not np.isfinite(nx) or not np.isfinite(ny):
        raise ValueError("waveforms must have finite, nonzero norms")
    best = 0.0
    for shift in range(-158, 159):
        if shift < 0:
            dot = np.dot(x[-shift:], y[:shift])
        elif shift > 0:
            dot = np.dot(x[:-shift], y[shift:])
        else:
            dot = np.dot(x, y)
        best = max(best, abs(float(dot)))
    return best / nx / ny


def _self_test():
    assert track([], []) == (0, 0, 0)
    assert track([0, 1, 2], [0.1, 1.102, 2.101]) == (3, 0, 0)
    assert track([0, 1, 2], [-0.1, 0.901, 1.902]) == (3, 0, 0)
    assert track([0, 1, 2], [0.1, 1.11, 2.11]) == (2, 1, 1)
    assert track([0, 1], [0.1, 0.9]) == (1, 0, 0)
    assert track([0], [0.03]) == (1, 0, 0)
    assert track([0], [0.29]) == (1, 0, 0)
    assert track([0], [0.029]) == (0, 0, 0)
    x = np.zeros(1184)
    x[400], x[401] = 1, -1
    y = np.zeros(1184)
    y[558], y[559] = -1, 1
    assert np.isclose(similarity(x, y), 1.0)
    y[:] = 0
    y[559], y[560] = 1, -1
    assert np.isclose(similarity(x, y), 0.5)
    try:
        similarity(x, np.zeros(1184))
    except ValueError:
        pass
    else:
        raise AssertionError("silent waveform accepted")
    print("ra_verify: synthetic self-tests passed")


if __name__ == "__main__":
    _self_test()
