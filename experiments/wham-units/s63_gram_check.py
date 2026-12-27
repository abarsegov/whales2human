"""Small, dependency-light Gram/projection check for the S63 protocol.

The public entry point deliberately accepts ordinary array-like values so this
module can be used without any study data or model code.
"""

from __future__ import annotations

import argparse
import numpy as np


N = 30
_EPS = 1e-10


def _as_vector(x: object, name: str) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.shape != (N,):
        raise ValueError(f"{name} must have shape ({N},), got {a.shape}")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} contains non-finite values")
    return a


def _as_gram(g: object) -> np.ndarray:
    a = np.asarray(g, dtype=float)
    if a.shape != (N, N):
        raise ValueError(f"g must have shape ({N}, {N}), got {a.shape}")
    if not np.all(np.isfinite(a)):
        raise ValueError("g contains non-finite values")
    scale = max(1.0, float(np.max(np.abs(a))))
    if not np.allclose(a, a.T, rtol=2e-12, atol=2e-12 * scale):
        raise ValueError("g must be symmetric")
    return (a + a.T) * 0.5


def _projection(signs: np.ndarray) -> np.ndarray:
    """Explicit within-sign group demeaning projection."""
    m = np.eye(N, dtype=float)
    for s in (-1.0, 1.0):
        idx = np.flatnonzero(signs == s)
        if idx.size == 0:
            raise ValueError("both sign groups must be non-empty")
        # I - 1 1' / n on this group's coordinates.
        m[np.ix_(idx, idx)] -= 1.0 / float(idx.size)
    return m


def _norm_f(a: np.ndarray) -> float:
    # Sum of squares is mathematically nonnegative; max avoids a sqrt of a
    # negative value if a future low-level backend supplies a tiny artefact.
    return float(np.sqrt(max(0.0, float(np.sum(a * a)))))


def _normalize(x: np.ndarray, name: str) -> np.ndarray:
    n2 = float(np.dot(x, x))
    if not np.isfinite(n2) or n2 <= _EPS * _EPS:
        raise ValueError(f"{name} is zero after within-sign demeaning")
    return x / float(np.sqrt(max(0.0, n2)))


def _quad_psd(c: np.ndarray, x: np.ndarray, name: str) -> float:
    """Quadratic form through spectral/factor coordinates, with PSD check."""
    vals, vecs = np.linalg.eigh((c + c.T) * 0.5)
    scale = max(1.0, _norm_f(c))
    tol = 2e-10 * scale
    if float(vals[0]) < -tol:
        raise ValueError(f"{name} is not PSD (minimum eigenvalue {vals[0]:.3g})")
    # Clip only numerical residuals, never a materially negative eigenvalue.
    vals = np.maximum(vals, 0.0)
    coords = vecs.T @ x
    return float(np.dot(vals, coords * coords))


def components(g, axis, u, v) -> tuple[float, float, float]:
    """Return (full, first, residual) signed quadratic contrasts.

    ``u`` and ``v`` must be length-30, finite, nonzero trajectories with the
    same nonzero sign partition. ``axis`` is the leading (globally centered)
    principal-coordinate vector supplied by the caller. Scores are normalized
    by the Frobenius norm of the projected Gram matrix ``A``.
    """
    gram = _as_gram(g)
    ax = _as_vector(axis, "axis")
    true = _as_vector(u, "u")
    alt = _as_vector(v, "v")
    if np.any(true == 0.0) or np.any(alt == 0.0):
        raise ValueError("u and v must have no zero entries")
    st, sv = np.sign(true), np.sign(alt)
    if not np.array_equal(st, sv):
        raise ValueError("u and v must have the same sign partition")

    M = _projection(st)
    A = M @ gram @ M
    P = M @ np.outer(ax, ax) @ M
    R = A - P
    denom = _norm_f(A)
    if denom <= _EPS:
        return (0.0, 0.0, 0.0)

    q = _normalize(M @ true, "Mu")
    w = _normalize(M @ alt, "Mv")
    full = (_quad_psd(A, q, "A") - _quad_psd(A, w, "A")) / denom
    first = (_quad_psd(P, q, "P") - _quad_psd(P, w, "P")) / denom
    # A genuine leading principal component leaves a PSD residual.
    # Compare the smallest eigenvalue to the original numerical scale.
    if np.linalg.eigvalsh((R + R.T) / 2)[0] < -2e-10 * max(1., _norm_f(gram)):
        raise ValueError("principal residual has a negative eigenvalue")
    residual = (float(q @ R @ q) - float(w @ R @ w)) / denom
    if not np.isclose(full, first + residual, rtol=2e-9, atol=2e-11):
        raise ArithmeticError("A = P + R additive score identity failed")
    return (float(full), float(first), float(residual))


def _fixtures() -> None:
    rng = np.random.default_rng(6301)
    signs = np.r_[np.ones(15), -np.ones(15)]
    u = signs * (1.0 + rng.random(N))
    v = signs * (1.0 + rng.random(N))
    # A rank-one Gram gives a nonzero full response; a group-constant axis is
    # annihilated by M, so the response is residual-only (first == 0).
    z = rng.normal(size=N)
    g = np.outer(z, z)
    got = components(g, np.ones(N), u, v)
    assert abs(got[1]) < 1e-12, got
    assert abs(got[0]) > 1e-8, got
    assert np.isclose(got[0], got[2], rtol=2e-9, atol=2e-11), got
    assert components(np.zeros((N, N)), np.ones(N), u, v) == (0.0, 0.0, 0.0)
    print("fixtures: residual-only and degenerate cases passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    _fixtures()
