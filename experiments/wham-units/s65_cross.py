"""Independent numerical checks for a centered, multi-view Gram construction.

This module deliberately has no project imports or data dependencies.  The two
public entry points are ``reference`` and ``verify_axis``.
"""

from __future__ import annotations

import sys
import numpy as np


_EPS = 1.0e-10


def _as_square_real(g):
    """Return a finite square float array, or None."""
    try:
        x = np.asarray(g, dtype=float)
    except (TypeError, ValueError):
        return None
    if x.ndim != 2 or x.shape[0] != x.shape[1] or not np.all(np.isfinite(x)):
        return None
    return (x + x.T) * 0.5


def _center(g):
    n = g.shape[0]
    if n == 0:
        return g.copy()
    m = np.eye(n) - np.ones((n, n), dtype=float) / n
    return m @ g @ m


def _unit_centered(g):
    c = _center(g)
    norm = float(np.linalg.norm(c, ord="fro"))
    if not np.isfinite(norm) or norm <= _EPS:
        return None
    return c / norm


def reference(grams):
    """Return the unit-Frobenius combined centered Gram, or None if invalid.

    One view is normalized directly.  Two views are independently centered and
    normalized, averaged, then the average is normalized once more.
    """
    if not isinstance(grams, (list, tuple)) or len(grams) not in (1, 2):
        return None
    views = [_as_square_real(g) for g in grams]
    if any(v is None for v in views) or views[0].shape[0] == 0:
        return None
    if any(v.shape != views[0].shape for v in views):
        return None
    unit = [_unit_centered(v) for v in views]
    if any(v is None for v in unit):
        return None
    out = unit[0] if len(unit) == 1 else (unit[0] + unit[1]) * 0.5
    norm = float(np.linalg.norm(out, ord="fro"))
    if not np.isfinite(norm) or norm <= _EPS:
        return None
    return (out / norm + (out / norm).T) * 0.5


def _covariance_factors(k):
    """Independently factor a centered PSD Gram, tolerating tiny PSD residue."""
    s = (k + k.T) * 0.5
    vals, vecs = np.linalg.eigh(s)
    scale = max(1.0, float(np.linalg.norm(s, ord=2)),
                float(np.max(np.abs(vals), initial=0.0)))
    tol = 2.0e-10 * scale * max(1, s.shape[0])
    if np.min(vals, initial=0.0) < -tol:
        raise ValueError("combined Gram is not positive semidefinite")
    vals = np.maximum(vals, 0.0)
    return vecs * np.sqrt(vals)[None, :]


def combined_factors(grams):
    factors=[]
    for g in grams:
        f=_covariance_factors(_unit_centered(g))
        factors.append(f)
    y=np.concatenate(factors,axis=1)
    result=y@y.T
    return result/np.linalg.norm(result)


def principal_axis(grams):
    n=len(grams[0]) if grams else 0
    k=reference(grams)
    if k is None or n<10:
        return np.zeros(n)
    vals,vecs=np.linalg.eigh(k)
    return vecs[:,-1]*np.sqrt(vals[-1])


def verify_axis(grams,a):
    """Verify the scale and leading-space condition, allowing ties and sign."""
    n=len(grams[0])
    x=np.asarray(a,dtype=float)
    if x.shape!=(n,) or not np.isfinite(x).all():
        raise ValueError("invalid coordinate")
    k=reference(grams)
    if n<10 or k is None:
        if np.any(x):
            raise ValueError("abstention must carry zero coordinates")
        return True
    q=combined_factors(grams)
    if np.linalg.norm(k-q)>2e-8:
        raise ValueError("independent feature concatenation mismatch")
    top=float(np.linalg.eigvalsh(q)[-1])
    if abs(float(x@x)-top)>1e-8 or abs(float(x.mean()))>1e-8 or np.linalg.norm(q@x-top*x)>1e-8:
        raise ValueError("invalid principal scale or eigenspace")
    return True


def _assert_close(a, b, msg):
    if not np.allclose(a, b, rtol=2e-9, atol=2e-10):
        raise AssertionError(msg)


def _fixtures():
    rng = np.random.default_rng(6501)
    n = 12
    z = rng.normal(size=(n, 4))
    g = z @ z.T
    h = (z[:, :2] * np.array([2.0, -0.7])) @ (z[:, :2] * np.array([2.0, -0.7])).T
    # Nuisance cancellation: a global sign reversal has the same Gram.
    _assert_close(reference([g]), reference([(-z) @ (-z).T]), "sign reversal changed Gram")
    # Scale and translation invariance is checked in the latent rows.
    _assert_close(reference([g]), reference([((z * 7.0) @ (z * 7.0).T)]),
                  "scale changed normalized Gram")
    shifted = z + np.array([4.0, -3.0, 2.0, 1.0])
    _assert_close(reference([g]), reference([shifted @ shifted.T]),
                  "translation changed centered Gram")
    k = reference([g, h])
    # Explicit projection and covariance reconstruction agree with K.
    factors = _covariance_factors(k)
    _assert_close(factors @ factors.T, k, "factor reconstruction mismatch")
    a = principal_axis([g, h])
    if not verify_axis([g, h], a):
        raise AssertionError("valid axis did not verify")
    bad = a.copy()
    bad[0] += 0.5
    try:
        verify_axis([g, h], bad)
    except ValueError:
        pass
    else:
        raise AssertionError("tampered axis was accepted")
    if reference([np.ones((n, n))]) is not None:
        raise AssertionError("constant Gram was accepted")
    if principal_axis([np.eye(9)]) .any():
        raise AssertionError("small input did not produce zero axis")
    if principal_axis([]).size != 0:
        raise AssertionError("n=0 did not produce empty axis")
    if reference([np.eye(n), np.eye(n + 1)]) is not None:
        raise AssertionError("mismatched dimensions were accepted")
    print("S65 synthetic audit: PASS")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("engineering fixtures only; no data arguments accepted")
    _fixtures()
