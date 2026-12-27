"""Independently verify a portable S43 synthetic calibration archive."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import linalg
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
TOL = 1e-8


def digest(path, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
    return hashlib.sha256(data).hexdigest()


def main():
    stamp = json.loads((ROOT / 's43-calibration.json').read_text(encoding='utf-8'))
    for key, filename, normalized in (
        ('examples', 's43-calibration.npz', False),
        ('weights', 's43-acoustic.npz', False),
        ('fit', 's43_fit.py', True),
        ('acoustic', 's43_acoustic.py', True),
    ):
        assert digest(ROOT / filename, normalized) == stamp[key], key + ' digest'
    with np.load(ROOT / 's43-calibration.npz', allow_pickle=False) as data:
        h0, f0, x0 = (data[key].copy() for key in ('H', 'F', 'X'))
        if 'ticks' in data:
            ticks = data['ticks']
            assert ticks.shape == (2, 230) and np.issubdtype(ticks.dtype, np.integer)
            expected_ticks = []
            for origin in (16000, 9000):
                grid = origin * 88200 + (2 * np.arange(575, dtype=np.int64) + 1) * 768 * 16000
                expected_ticks.append(grid[(grid >= 96000 * 88200) & (grid < 160000 * 88200)])
            assert np.array_equal(ticks, np.stack(expected_ticks)), 'frame clock mismatch'
            clock = 'verified'
        else:
            clock = 'unavailable'
    with np.load(ROOT / 's43-acoustic.npz', allow_pickle=False) as data:
        r, s, a, u, ref, bias = (data[key].copy() for key in ('R', 'S', 'A', 'U', 'ref', 'bias'))
    assert h0.shape == f0.shape == (24, 230, 1280)
    assert h0.dtype == f0.dtype == np.float32
    assert x0.shape == (24, 230, 257) and x0.dtype == np.float64
    assert r.shape == s.shape == u.shape == (1280, 2) and a.shape == (257, 2)
    assert ref.shape == (4, 2) and bias.shape == (2,)
    assert all(np.isfinite(v).all() for v in (h0, f0, x0, r, s, a, u, ref, bias))
    h, f, x = h0.astype(np.float64), f0.astype(np.float64), x0
    hf, ff, xf = h.reshape(-1, 1280), f.reshape(-1, 1280), x.reshape(-1, 257)
    hc, xc = hf - hf.mean(axis=0), xf - xf.mean(axis=0)

    def basis(centered):
        _, singular, vt = np.linalg.svd(centered, full_matrices=False)
        assert singular[1] > 0
        vectors = vt[:2].T.copy()
        scales = (centered @ vectors).std(axis=0)
        assert np.all(scales > 0)
        vectors /= scales
        moment = np.mean((centered @ vectors[:, 0]) ** 3)
        assert moment != 0
        vectors[:, 0] *= np.sign(moment)
        return vectors

    aw, uw = basis(xc), basis(hc)
    total = xf.sum(axis=1)
    assert np.all(total > 0)
    anchor = -(xf @ np.arange(257)) / total
    cov = np.dot(xc @ aw[:, 1], anchor - anchor.mean())
    assert cov != 0
    aw[:, 1] *= np.sign(cov)
    cov = np.dot(hc @ uw[:, 1], xc @ aw[:, 1])
    assert cov != 0
    uw[:, 1] *= np.sign(cov)

    d = np.concatenate(((h - h.mean(axis=1, keepdims=True)).reshape(-1, 1280),
                        (f - f.mean(axis=1, keepdims=True)).reshape(-1, 1280)))
    w = uw[:, 0]
    t = d @ w
    assert t @ t > 0
    beta = d.T @ t / (t @ t)
    z = d - np.outer(t, beta)
    left, right = np.split(z, 2)
    gram = z.T @ z
    ridge = .1 * np.trace(gram) / 1280
    assert ridge > 0
    chol = linalg.cholesky(gram + ridge * np.eye(1280), lower=True)

    def second(b):
        cross = left.T @ b
        c = cross + cross.T
        # M = L^-1 C L^-T; v = L^-T q.
        tmp = linalg.solve_triangular(chol, c, lower=True)
        whitened = linalg.solve_triangular(chol, tmp.T, lower=True).T
        whitened = (whitened + whitened.T) * .5
        _, q = linalg.eigh(whitened, subset_by_index=[1279, 1279])
        v = linalg.solve_triangular(chol.T, q[:, 0], lower=False)
        v -= w * (beta @ v)
        scale = (hf @ v).std()
        assert scale > 0
        v /= scale
        score = hf @ v
        target = xf @ aw[:, 1]
        covariance = np.dot(score - score.mean(), target - target.mean())
        assert covariance != 0
        v *= np.sign(covariance)
        return v

    rw = np.column_stack((w, second(right)))
    rolled = np.roll(right.reshape(24, 230, 1280), 115, axis=1).reshape(-1, 1280)
    sw = np.column_stack((w, second(rolled)))
    expected = (rw, sw, aw, uw)
    actual = (r, s, a, u)
    inputs = (hf, hf, xf, hf)
    expected_ref = np.stack([(values @ weights).mean(axis=0)
                             for values, weights in zip(inputs, expected)])
    ref_error = float(np.max(np.abs(ref - expected_ref)))
    bias_error = float(np.max(np.abs(bias - np.array([1., 0.]))))
    coefficient_error = max(float(np.max(np.abs(got - want))) for got, want in zip(actual, expected))
    raw_error = centered_error = 0.0
    for i, (got, want) in enumerate(zip(actual, expected)):
        views = (xf,) if i == 2 else (hf, ff)
        for values in views:
            raw_got, raw_want = values @ got, values @ want
            raw_error = max(raw_error, float(np.max(np.abs(raw_got - raw_want))))
            centered_error = max(centered_error, float(np.max(np.abs(
                (raw_got - ref[i] + bias) - (raw_want - expected_ref[i] + [1., 0.])))))
    print('Max errors: coefficients=%.3g raw=%.3g centered=%.3g ref=%.3g bias=%.3g; clock=%s' %
          (coefficient_error, raw_error, centered_error, ref_error, bias_error, clock))
    assert max(coefficient_error, raw_error, centered_error, ref_error, bias_error) < TOL, 'mismatch'
    print('PASS independent whitening')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
