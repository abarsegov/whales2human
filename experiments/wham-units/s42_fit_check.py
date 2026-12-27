"""Independently check the sealed S42 synthetic calibration without evaluating test data."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
TOL = 1e-8


def digest(path, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
    return hashlib.sha256(data).hexdigest()


def arrays(path, names):
    with np.load(path, allow_pickle=False) as data:
        return tuple(data[name].copy() for name in names)


def check_raw(power, features):
    import s28_source as source

    records = json.loads((ROOT / 's28-train.json').read_text(encoding='utf-8'))['training']
    assert len(records) == 24 and source.RATE == 16000
    rate, den = source.RATE, 88200
    raw = rate * den + (2 * np.arange(575, dtype=np.int64) + 1) * 768 * rate
    ticks = raw[(raw >= 6 * rate * den) & (raw < 10 * rate * den)]
    assert ticks.shape == (230,)
    centers = np.rint(ticks / den).astype(np.int64)
    offsets = np.arange(-256, 256, dtype=np.int64)
    max_error = 0.0
    for i, record in enumerate(records):
        assert (record['draw'], record['case'], record['view'], record['file']) == (
            i, 'Train', 'A', f'{i:02d}-Train-A.npz')
        cache = ROOT / 's28_cache' / record['file']
        assert digest(cache) == record['sha']
        saved_h, saved_ticks = arrays(cache, ('H', 'ticks'))
        assert np.array_equal(saved_ticks, ticks) and np.array_equal(features[i], saved_h)
        pressure = source.render(i)[0]['Train'][0]
        assert hashlib.sha256(pressure[rate:11 * rate].copy().tobytes()).hexdigest() == record['input']
        rebuilt = np.abs(np.fft.fft(pressure[centers[:, None] + offsets], axis=1)[:, :257]) ** 2
        error = float(np.max(np.abs(power[i] - rebuilt)))
        assert error < 1e-10, 'raw power mismatch'
        max_error = max(max_error, error)
    return max_error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--portable', action='store_true', help='skip unavailable S28 inputs')
    args = parser.parse_args()
    stamp = json.loads((ROOT / 's42-calibration.json').read_text(encoding='utf-8'))
    for key, filename, normalized in (
        ('fit', 's42_fit.py', True), ('acoustic', 's42_acoustic.py', True),
        ('examples', 's42-calibration.npz', False), ('weights', 's42-acoustic.npz', False),
    ):
        assert digest(ROOT / filename, normalized) == stamp[key], key + ' digest'
    training = ROOT / 's28-train.json'
    if training.exists():
        assert digest(training) == stamp['training'], 'training digest'
    else:
        assert args.portable, 'training manifest missing'
        print('Training manifest unavailable; its digest was not verified.')
    power, features = arrays(ROOT / 's42-calibration.npz', ('X', 'H'))
    wham_w, ridge_w, acoustic_w, ref, bias = arrays(
        ROOT / 's42-acoustic.npz', ('H', 'X', 'A', 'ref', 'bias'))
    assert power.shape == (24, 230, 257) and power.dtype == np.float64
    assert features.shape == (24, 230, 1280) and features.dtype == np.float32
    assert wham_w.shape == ridge_w.shape == (1280, 2) and acoustic_w.shape == (257, 2)
    assert ref.shape == (3, 2) and bias.shape == (2,)
    assert all(np.isfinite(a).all() for a in (power, features, wham_w, ridge_w, acoustic_w, ref, bias))
    raw_error = 0.0 if args.portable else check_raw(power, features)
    h = features.reshape(-1, 1280).astype(np.float64)
    a = power.reshape(-1, 257)
    hc = h - h.mean(axis=0)
    ac = a - a.mean(axis=0)
    hu, hs, hvt = np.linalg.svd(hc, full_matrices=False)
    _, ass, avt = np.linalg.svd(ac, full_matrices=False)
    assert hs[1] > 0 and ass[1] > 0

    def basis(centered, vt):
        vectors = vt[:2].T.copy()
        scores = centered @ vectors
        scale = scores.std(axis=0)
        assert np.all(scale > 0)
        vectors /= scale
        scores = centered @ vectors
        moment = np.mean(scores[:, 0] ** 3)
        assert moment != 0
        if moment < 0:
            vectors[:, 0] *= -1
        return vectors

    aw = basis(ac, avt)
    hw = basis(hc, hvt)
    total = a.sum(axis=1)
    assert np.all(total > 0)
    negative_centroid = -(a @ np.arange(257)) / total
    cov_a = np.dot(ac @ aw[:, 1], negative_centroid - negative_centroid.mean())
    assert cov_a != 0
    if cov_a < 0:
        aw[:, 1] *= -1
    cov_h = np.dot(hc @ hw[:, 1], ac @ aw[:, 1])
    assert cov_h != 0
    if cov_h < 0:
        hw[:, 1] *= -1
    ridge = .1 * np.sum(hc * hc) / 1280
    assert ridge > 0
    rw = (hvt.T * (hs / (hs * hs + ridge))) @ (hu.T @ (ac @ aw))
    expected = (hw, rw, aw)
    actual = (wham_w, ridge_w, acoustic_w)
    inputs = (h, h, a)
    expected_ref = np.stack([(x @ w).mean(axis=0) for x, w in zip(inputs, expected)])
    assert np.max(np.abs(bias - np.array([1., 0.]))) < TOL
    assert np.max(np.abs(ref - expected_ref)) < TOL
    coefficient_error = max(float(np.max(np.abs(got - want))) for got, want in zip(actual, expected))
    uncentered_error = 0.0
    centered_error = 0.0
    for i, (x, got, want) in enumerate(zip(inputs, actual, expected)):
        actual_scores, expected_scores = x @ got, x @ want
        uncentered_error = max(uncentered_error, float(np.max(np.abs(actual_scores - expected_scores))))
        centered_error = max(centered_error, float(np.max(np.abs(
            (actual_scores - ref[i] + bias) - (expected_scores - expected_ref[i] + np.array([1., 0.]))))))
    assert coefficient_error < TOL, 'coefficient mismatch'
    assert uncentered_error < TOL, 'uncentered score mismatch'
    assert centered_error < TOL, 'centered score mismatch'
    print('Max errors: raw=%.3g coefficients=%.3g uncentered=%.3g centered=%.3g ref=%.3g bias=%.3g' % (
        raw_error, coefficient_error, uncentered_error, centered_error,
        np.max(np.abs(ref - expected_ref)), np.max(np.abs(bias - [1., 0.]))))
    print('PASS independent SVD' + (' (portable)' if args.portable else '; S28 inputs verified'))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
