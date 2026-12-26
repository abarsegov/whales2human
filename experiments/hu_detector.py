"""Frozen, deterministic unsupervised timing detector. NumPy and stdlib only."""
import numpy as np

_LAGS = (4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256)


def _mean_filter(x, width):
    p = np.pad(x, (width // 2, width // 2), mode='edge')
    c = np.concatenate(([0.], np.cumsum(p)))
    return (c[width:] - c[:-width]) / width


def _recurrence(x, want_boundaries=False):
    n = len(x)
    best = np.ones(n, dtype=float) * 4.
    boundary = np.zeros(n, dtype=float)
    if n < 12:
        return 0., boundary
    # Compare overlapping candidate windows only when their source copies
    # are disjoint. Each comparison uses forward intervals, never labels.
    for lag in _LAGS:
        if lag >= n - 4:
            break
        d = (x[lag:] - x[:-lag]) ** 2
        c = np.concatenate(([0.], np.cumsum(d)))
        width = min(lag, 7)
        if len(d) < width:
            continue
        q = (c[width:] - c[:-width]) / width
        m = len(q)
        np.minimum(best[lag:lag+m], q, out=best[lag:lag+m])
        np.minimum(best[:m], q, out=best[:m])
        if want_boundaries:
            # Start of an aligned recurrent run: good forward match,
            # with a disagreement immediately before the alignment.
            prev = np.concatenate(([0.], d[:m-1]))
            strength = np.exp(-q / .3) * np.minimum(prev, 3.)
            np.maximum(boundary[lag:lag+m], strength, out=boundary[lag:lag+m])
            np.maximum(boundary[:m], strength, out=boundary[:m])
    return float(np.mean(np.exp(-best / .3))), boundary


def _stream(t):
    out = np.zeros(len(t), dtype=float)
    if len(t) < 14:
        return 0., 0., out
    g = np.diff(t)
    positive = g[g > 0]
    if len(positive) < 10:
        return 0., 0., out
    scale = np.median(positive)
    z = np.log(np.maximum(g, scale * .02) / scale)
    z = np.clip(z, -3., 3.)
    # Local tempo is a nuisance, not a proposed communication unit.
    x = z - _mean_filter(z, 17)
    variance = float(np.mean(x*x))
    if variance < 1e-10:
        return 0., 0., out
    x = x / np.sqrt(variance)
    observed, boundary = _recurrence(x, True)
    # A fixed, data-independent permutation destroys ordering while keeping
    # the marginal gap distribution. It is not an external fitted null.
    rng = np.random.default_rng(731 + len(x))
    scrambled = x[rng.permutation(len(x))]
    baseline, _ = _recurrence(scrambled)
    discrete = observed - baseline
    # Smoothness is assessed on log intervals, with long-pause leverage capped.
    v = z - np.mean(z)
    den = float(np.dot(v, v)) + 1e-12
    smooth = float(np.dot(v[:-1], v[1:]) / den)
    discrete -= .5 * max(0., smooth) ** 2
    # Repeated hard-edged patterns should not get smoothness credit solely
    # because they have autocorrelation.
    smooth -= max(0., discrete)
    out[:-1] = boundary
    return discrete, smooth, out


def _response(a, b):
    if len(a) < 12 or len(b) < 12:
        return 0.
    lo = min(a[0], b[0])
    hi = max(a[-1], b[-1])
    if hi <= lo:
        return 0.
    ga, gb = np.diff(a), np.diff(b)
    gaps = np.concatenate((ga[ga > 0], gb[gb > 0]))
    if not len(gaps):
        return 0.
    dt = max(.025, min(.2, float(np.median(gaps)) * .5), (hi-lo)/4095.)
    n = int(np.floor((hi-lo)/dt)) + 1
    if n < 8:
        return 0.
    ia = np.minimum(((a-lo)/dt).astype(np.int64), n-1)
    ib = np.minimum(((b-lo)/dt).astype(np.int64), n-1)
    xa = np.bincount(ia, minlength=n).astype(float)
    xb = np.bincount(ib, minlength=n).astype(float)
    # Remove slowly changing shared activity before testing lag direction.
    xa -= _mean_filter(xa, 31)
    xb -= _mean_filter(xb, 31)
    den = np.sqrt(np.dot(xa,xa)*np.dot(xb,xb)) + 1e-12
    pos, neg = [], []
    for lag in range(1, min(25, n//3)):
        pos.append(float(np.dot(xa[:-lag], xb[lag:]) / den))
        neg.append(float(np.dot(xb[:-lag], xa[lag:]) / den))
    if not pos:
        return 0.
    # Symmetric synchrony and periodic short-gap grouping are discounted by
    # the matched reverse-direction search over exactly the same lag budget.
    return (max(pos) - max(neg)) * np.sqrt(min(len(a), len(b), 400))


def detect(groups):
    """Return per-group (discrete, continuous, A->B) and event confidences.

    Boundaries follow groups -> recordings -> (A confidences, B confidences).
    No input modification, cross-call state, fitting, or external information.
    """
    scores = np.zeros((len(groups), 3), dtype=float)
    boundaries = []
    for gi, group in enumerate(groups):
        gbounds, rows, weights = [], [], []
        for a, b in group:
            da, sa, ba = _stream(a)
            db, sb, bb = _stream(b)
            na, nb = len(a), len(b)
            total = max(1, na+nb)
            rows.append(((da*na+db*nb)/total,
                         (sa*na+sb*nb)/total, _response(a,b)))
            weights.append(np.sqrt(min(na+nb, 400)))
            gbounds.append((ba,bb))
        if rows and sum(weights) > 0:
            scores[gi] = np.average(np.asarray(rows), axis=0, weights=weights)
        boundaries.append(tuple(gbounds))
    return np.nan_to_num(scores), tuple(boundaries)
