"""Independent dynamic-programming checker for the FL37 turnover calculation.

Only the frozen arrays supplied by a caller are used; this module contains no
project data.  ``minimum`` returns the first number of recovered rows whose
minimum possible summed file-mean margin is non-positive.
"""

import itertools
import math

import numpy as np


def _endpoint_minima(h, p, t, mode):
    """Return the smallest endpoint margin for each missing row."""
    if mode not in ("all", "represented", "limited", "single"):
        raise ValueError("unknown mode")
    lo = np.zeros_like(h, dtype=float)
    hi = np.full_like(h, 1500.0, dtype=float)
    if mode == "limited":
        lo = np.maximum(lo, h - 178.0)
        hi = np.minimum(hi, h + 178.0)

    def q(x):
        return (1.0 - t) * (x - h) ** 2 - (x - p) ** 2

    return np.where(lo<=hi, np.minimum(q(lo), q(hi)), np.inf)


def minimum(h, p, y, file, t, mode):
    """Find the minimum recovered count crossing a non-positive margin.

    Parameters are one-dimensional arrays. ``y`` contains measured outcomes
    and NaN for missing outcomes; ``file`` contains arbitrary integer labels.
    ``mode`` is ``all``, ``represented``, ``limited`` (178 m around H, clipped
    to [0,1500]), or ``single`` (at most one new row per file).

    The return value is ``(count, margin_at_one_fewer, margin_at_crossing)``.
    An impossible crossing returns ``(None, None, None)``.  If the measured
    score already crosses, it returns ``(0, None, initial_margin)``.
    """
    if t not in (0, 0.05):
        raise ValueError("t must be 0 or 0.05")
    h = np.asarray(h, dtype=float).ravel()
    p = np.asarray(p, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()
    f = np.asarray(file).ravel()
    if not (len(h) == len(p) == len(y) == len(f)):
        raise ValueError("arrays must have equal length")
    if not (np.all(np.isfinite(h)) and np.all(np.isfinite(p))):
        raise ValueError("h and p must be finite")
    if not np.all(np.equal(f, f.astype(np.int64))):
        raise ValueError("file labels must be integers")
    if mode not in ("all", "represented", "limited", "single"):
        raise ValueError("unknown mode")

    labels = list(dict.fromkeys(f.tolist()))
    endpoint = _endpoint_minima(h, p, t, mode)
    states = []
    initial = 0.0
    for lab in labels:
        ix = f == lab
        known = ~np.isnan(y[ix])
        miss_ix = np.flatnonzero(ix & np.isnan(y))
        m = int(known.sum())
        if m:
            yy = y[ix][known]
            base = float(np.sum((1.0 - t) * (yy - h[ix][known]) ** 2 -
                               (yy - p[ix][known]) ** 2))
            initial += base / m
        else:
            base = 0.0
        vals = np.sort(endpoint[miss_ix])
        vals = vals[np.isfinite(vals)]
        if mode == "represented" and m == 0:
            vals = vals[:0]
        max_k = min(len(vals), 1) if mode == "single" else len(vals)
        opts = [0.0] * (max_k + 1)
        if m:
            opts[0] = base / m
            for k in range(1, max_k + 1):
                opts[k] = (base + float(np.sum(vals[:k]))) / (m + k)
        else:
            # An empty file contributes zero until its first supplied row;
            # thereafter its mean is the mean of the supplied rows.
            opts[0] = 0.0
            for k in range(1, max_k + 1):
                opts[k] = float(np.sum(vals[:k])) / k
        states.append(opts)

    if initial <= 0.0:
        return (0, None, initial)
    # dp[k] is the smallest summed file-mean margin using exactly k rows.
    dp = [0.0]
    for opts in states:
        nxt = [math.inf] * (len(dp) + len(opts) - 1)
        for a, va in enumerate(dp):
            for b, vb in enumerate(opts):
                if va + vb < nxt[a + b]:
                    nxt[a + b] = va + vb
        dp = nxt
    for k in range(1, len(dp)):
        if dp[k] <= 0.0:
            return (k, float(dp[k - 1]), float(dp[k]))
    return (None, None, None)


def synthetic():
    """Exhaustively audit the DP against all small subset choices."""
    h = np.array([100., 300., 200., 700.])
    p = np.array([1., 3., 2., 4.])
    y = np.array([np.nan, np.nan, 0., np.nan])
    f = np.array([10, 10, 20, 30])
    for t in (0, 0.05):
        for mode in ("all", "represented", "limited", "single"):
            got = minimum(h, p, y, f, t, mode)
            miss = np.flatnonzero(np.isnan(y))
            scores = {}
            for mask in range(1 << len(miss)):
                take = [q for q in range(len(miss)) if mask >> q & 1]
                labs = [f[miss[q]] for q in take]
                if mode == "represented" and any(lab in (10,30) for lab in labs):
                    continue
                if mode == "single" and len(labs) != len(set(labs)):
                    continue
                lo = np.maximum(0., h[miss[take]] - 178.) if mode == "limited" and take else np.array([])
                hi = np.minimum(1500., h[miss[take]] + 178.) if mode == "limited" and take else np.array([])
                endpoints = [(float(a), float(b)) for a, b in zip(lo, hi)] if mode == "limited" else [(0., 1500.)] * len(take)
                for bits in itertools.product(*endpoints):
                    z = y.copy()
                    for q, value in zip(take, bits): z[miss[q]] = value
                    s = 0.0
                    for lab in set(f):
                        ix = f == lab; known = ~np.isnan(z[ix])
                        if known.any():
                            zz = z[ix][known]
                            s += float(np.mean((1-t)*(zz-h[ix][known])**2 -
                                               (zz-p[ix][known])**2))
                    scores[len(take)] = min(scores.get(len(take), math.inf), s)
            expected = (0, None, scores[0]) if scores[0] <= 0 else next(
                ((k, scores[k-1], scores[k]) for k in range(1, len(miss)+1)
                 if scores.get(k, math.inf) <= 0), (None, None, None))
            assert got[0] == expected[0]
            if expected[0] is not None:
                assert np.allclose(got[1:], expected[1:])
    assert minimum([0.,2000.],[2.,10.],[1.,np.nan],[2,3],0.,'limited')==(0,None,0.)
    assert minimum([1.,2000.],[0.,10.],[0.,np.nan],[2,3],0.,'limited')==(None,None,None)
    return True


if __name__ == "__main__":
    synthetic()
    print("fl37-dp: synthetic audit passed")
