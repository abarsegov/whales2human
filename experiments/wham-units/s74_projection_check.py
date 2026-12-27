"""Independent numerical reference for clock nuisance projection."""

import math

import numpy as np

PERIOD = 24576000


def reference(times, mode):
    times = np.asarray(times)
    if times.ndim != 1 or len(times) < 10 or times.dtype != np.int64:
        raise ValueError("times must be a one-dimensional int64 array of length >= 10")
    if any(int(times[i]) >= int(times[i + 1]) for i in range(len(times) - 1)):
        raise ValueError("times must be strictly ascending")
    if mode not in ("raw", "clock", "sham"):
        raise ValueError("unknown mode")
    n = len(times)
    if mode == "raw":
        q = np.ones((n, 1), dtype=np.float64) / math.sqrt(n)
    else:
        rows = []
        for tick in times:
            angle = 2.0 * math.pi * (int(tick) % PERIOD) / PERIOD
            rows.append([math.cos(angle), math.sin(angle),
                         math.cos(2 * angle), math.sin(2 * angle)])
        harmonics = np.array(rows, dtype=np.float64)
        if mode == "sham":
            harmonics = np.roll(harmonics, 7, axis=0)
        centered = harmonics - harmonics.mean(axis=0)
        if np.linalg.svd(centered, compute_uv=False)[-1] <= 1e-8:
            return None
        design = np.column_stack((np.ones(n), centered))
        q, _ = np.linalg.qr(design, mode="reduced")
    return np.eye(n) - q @ q.T


def _self_test():
    t = np.array([0, 1309, 78533, 321099, 1324711, 3124807, 5000123,
                  7999973, 10000211, 13999993, 18000451, 22999801], dtype=np.int64)
    p = reference(t, "clock")
    assert p is not None
    assert np.allclose(p, reference(t + 103123, "clock"), atol=1e-12)
    assert np.allclose(p, reference(t + PERIOD, "clock"), atol=1e-12)
    wrong = t + np.arange(len(t), dtype=np.int64) * (PERIOD + 1)
    assert not np.allclose(p, reference(wrong, "clock"), atol=1e-12, rtol=0)
    assert np.allclose(p @ p, p, atol=1e-12)
    assert np.allclose(p, p.T, atol=1e-12)
    assert np.allclose(p @ np.ones(len(t)), 0, atol=1e-12)
    angles = np.array([2 * math.pi * (int(x) % PERIOD) / PERIOD for x in t])
    h = np.column_stack([np.cos(angles), np.sin(angles),
                         np.cos(2 * angles), np.sin(2 * angles)])
    assert np.allclose(p @ h, 0, atol=1e-12)
    sham = reference(t, "sham")
    assert np.allclose(sham @ np.roll(h, 7, axis=0), 0, atol=1e-12)
    assert not np.allclose(sham @ np.roll(h, -7, axis=0), 0, atol=1e-8)
    raw = reference(t, "raw")
    assert np.allclose(raw @ np.ones(len(t)), 0, atol=1e-12)
    assert np.allclose(raw @ raw, raw, atol=1e-12)
    assert reference(np.arange(10, dtype=np.int64) * PERIOD, "clock") is None
    assert reference(np.arange(10, dtype=np.int64) * PERIOD, "sham") is None
    print("All synthetic checks passed.")


if __name__ == "__main__":
    _self_test()
