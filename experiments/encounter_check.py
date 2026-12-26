"""Reimplement the #3007 encounter bootstrap and #2716/#2969 widening for replay."""
import numpy as np


def draws(active):
    pool = np.flatnonzero(active)
    ids = np.random.default_rng(20261226).integers(pool.size, size=(4000, pool.size))
    offsets = len(active) * np.arange(4000)[:, None]
    return np.bincount((offsets + pool[ids]).ravel(),
                       minlength=len(active)*4000).reshape(4000, -1).astype(float)


def interval(point, replicates, factor, tail=.025):
    limits = np.quantile(replicates, [tail, 1-tail])
    return (point, *(point + factor*(limits-point)))


def widen(w):
    """Worst 95th percentile correction in six noise models. Preserve RNG order."""
    n = len(w)
    rng = np.random.default_rng(5)
    freq = np.random.default_rng(6).multinomial(n, np.ones(n)/n, 1000)
    weights = freq*w
    weights /= weights.sum(axis=1)[:, None]
    scale = np.clip(w.mean()/w, 0, 100)
    scale /= scale.mean()
    factors = [1.]
    for product in (False, True):
        for share in (0, .5, 1):
            z = rng.standard_normal((2000, n))
            if product:
                partner = .4*z + np.sqrt(.84)*rng.standard_normal(z.shape)
                z = (z*partner-.4)/np.sqrt(1.16)
            z *= np.sqrt(1-share+share*scale)
            center = np.average(z, axis=1, weights=w)
            low, high = np.quantile(weights @ z.T, [.025, .975], axis=0)
            distance = np.where(center > 0, center-low, high-center)
            factors.append(np.quantile(abs(center)/np.maximum(distance, 1e-12), .95))
    return max(factors)
