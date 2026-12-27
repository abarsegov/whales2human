"""Independently verify the S41 acoustic calibration; never evaluate test data."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_arrays(path, keys):
    with np.load(path, allow_pickle=False) as archive:
        return tuple(archive[key].copy() for key in keys)


def check_raw(X, y):
    import s28_source as source

    inventory = json.loads((ROOT / 's28-train.json').read_text(encoding='utf-8'))
    records = inventory['training']
    require(len(records) == 24, 'training inventory length')
    rate, den = source.RATE, 88200
    require(rate == 16000, 'native sample rate')
    raw = rate * den + (2 * np.arange(575, dtype=np.int64) + 1) * 768 * rate
    ticks = raw[(raw >= 6 * rate * den) & (raw < 10 * rate * den)]
    require(ticks.shape == (230,), 'frame clock')
    centers = np.rint(ticks / den).astype(np.int64)
    offsets = np.arange(-256, 256, dtype=np.int64)
    rebuilt = np.empty_like(X)
    for i, record in enumerate(records):
        require((record['draw'], record['case'], record['view'], record['file']) ==
                (i, 'Train', 'A', f'{i:02d}-Train-A.npz'), 'inventory identity')
        cache = ROOT / 's28_cache' / record['file']
        require(sha(cache.read_bytes()) == record['sha'], 'cache digest')
        waves, _, _ = source.render(i)
        pressure = waves['Train'][0]
        require(sha(pressure[rate:11 * rate].copy().tobytes()) == record['input'],
                'input digest')
        labels, saved_ticks = load_arrays(cache, ('P', 'ticks'))
        require(np.array_equal(saved_ticks, ticks), 'saved clock')
        require(np.array_equal(y[i], labels), 'saved labels')
        segments = pressure[centers[:, None] + offsets]
        spectrum = np.abs(np.fft.fft(segments, axis=1)) ** 2
        rebuilt[i] = spectrum[:, :257]
        require(np.max(np.abs(X[i]-rebuilt[i])) < 1e-10, 'raw power spectrum')
    return rebuilt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--portable', action='store_true',
                        help='verify saved calibration and fit without S28 materials')
    args = parser.parse_args()
    X, y = load_arrays(ROOT / 's41-calibration.npz', ('X', 'y'))
    W, bias, ref, reg = load_arrays(ROOT / 's41-acoustic.npz',
                                    ('W', 'bias', 'ref', 'reg'))
    require(X.shape == (24, 230, 257) and X.dtype == np.float64, 'X shape or dtype')
    require(y.shape == (24, 230, 2), 'y shape')
    require(W.shape == (257, 2) and bias.shape == (2,) and ref.shape == (2,)
            and reg.shape == (), 'fit shapes')
    require(all(np.isfinite(a).all() for a in (X, y, W, bias, ref, reg)), 'nonfinite')
    independent_X = X if args.portable else check_raw(X, y)
    centered = (independent_X - independent_X.mean(axis=1, keepdims=True)).reshape(-1, 257)
    target = y.reshape(-1, 2)
    expected_bias = target.mean(axis=0)
    ridge = 0.1 * np.sum(centered * centered) / 257
    require(ridge > 0 and np.isclose(reg, ridge, rtol=1e-10, atol=0), 'ridge')
    u, singular, vt = np.linalg.svd(centered, full_matrices=False)
    independent = (vt.T * (singular / (singular * singular + ridge))) @ (
        u.T @ (target - expected_bias))
    expected_ref = (independent_X.reshape(-1, 257) @ independent).mean(axis=0)
    require(np.max(np.abs(expected_ref - ref)) < 1e-8, 'raw projected mean')
    difference = (X.reshape(-1,257) @ W - ref + bias) - (
        independent_X.reshape(-1,257) @ independent - expected_ref + expected_bias)
    raw_delta = np.max(np.abs(X-independent_X))
    print('Max errors, spectrum and fitted score',raw_delta,np.max(np.abs(difference)))
    require(np.max(np.abs(difference)) < 1e-8, 'fit scores including bias')
    require(np.max(np.abs(bias - expected_bias)) < 1e-8, 'bias')
    print('PASS: saved calibration and independent SVD ridge' +
          (' (portable)' if args.portable else '; raw training inputs verified'))


if __name__ == '__main__':
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1):
        main()
