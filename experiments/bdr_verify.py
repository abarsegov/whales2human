"""Independent least-squares checks for binary cue regression."""

import numpy as np


def verify(err, cue, q, cap):
    err = np.asarray(err, dtype=float)
    cue = np.asarray(cue, dtype=float)
    q = np.asarray(q, dtype=float)
    if any(a.ndim != 1 for a in (err, cue, q)) or not (err.size == cue.size == q.size):
        raise ValueError("err, cue, and q must be equal-length 1D arrays")
    if not all(np.all(np.isfinite(a)) for a in (err, cue, q)):
        raise ValueError("inputs must be finite")
    if not np.all((cue == 0) | (cue == 1)) or not np.all((q >= 0) & (q <= 1)):
        raise ValueError("cue must be binary and q must be in [0, 1]")
    if not np.isscalar(cap) or not np.isfinite(cap) or cap < 0:
        raise ValueError("cap must be finite and nonnegative")

    x = cue - q
    coefficient = np.linalg.lstsq(x[:, None], err, rcond=None)[0][0]
    baseline = float(err @ err)
    residual = err - x * coefficient
    bounded_residual = err - x * np.clip(coefficient, -cap, cap)
    base_design = np.column_stack((np.ones(err.size), q))
    full_design = np.column_stack((base_design, cue))
    base_residual = err - base_design @ np.linalg.lstsq(base_design, err, rcond=None)[0]
    full_residual = err - full_design @ np.linalg.lstsq(full_design, err, rcond=None)[0]
    return (baseline - float(residual @ residual),
            baseline - float(bounded_residual @ bounded_residual),
            float(base_residual @ base_residual - full_residual @ full_residual))


if __name__ == "__main__":
    np.testing.assert_allclose(verify([1, -1], [1, 0], [.5, .5], 1), [2, 1.5, 2], atol=1e-12)
    np.testing.assert_allclose(verify([-1, 1], [1, 0], [.5, .5], 1), [2, 1.5, 2], atol=1e-12)
    np.testing.assert_allclose(verify([1, 2], [0, 0], [0, 0], 1), [0, 0, 0], atol=1e-12)
    np.testing.assert_allclose(verify([0, 0], [0, 1], [.5, .5], 0), [0, 0, 0], atol=1e-12)
    np.testing.assert_allclose(verify([1, 2, 3], [1, 1, 1], [.2, .5, .8], 2)[2], 0, atol=1e-12)
    print("bdr_verify: synthetic fixtures passed")
