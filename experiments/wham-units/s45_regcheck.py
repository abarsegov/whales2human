"""Independent S45 regression replay with augmented least squares."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

MODELS = ('L3', 'L12', 'Q3')

def zscore(x):
    x = np.asarray(x, dtype=np.float64)
    sd = x.std(axis=-1, keepdims=True)
    if not np.isfinite(x).all() or np.any(sd <= 0):
        raise ValueError('Nonfinite or constant record')
    return (x - x.mean(axis=-1, keepdims=True)) / sd

def design(x, name):
    radius = 12 if name == 'L12' else 3
    centers = np.arange(12, x.shape[-1] - 12)
    linear = np.stack([x[..., centers + lag] for lag in range(-radius, radius + 1)], axis=-1)
    if name == 'Q3':
        squares = np.stack([linear[..., i] * linear[..., j]
                            for i in range(7) for j in range(i, 7)], axis=-1)
        return np.concatenate((linear, squares), axis=-1)
    return linear

def fit(a, c):
    a, c = zscore(a), zscore(c)
    y = c[..., 12:-12].reshape(-1)
    result = {}
    for name in MODELS:
        x = design(a, name)
        x = x.reshape(-1, x.shape[-1])
        mean, sd = x.mean(axis=0), x.std(axis=0)
        if np.any(sd <= 0):
            raise ValueError('Constant design column')
        z = (x - mean) / sd
        n, p = z.shape
        # Divide the data residual by sqrt(n); penalize only slopes.
        augmented = np.zeros((n + p, p + 1), dtype=np.float64)
        augmented[:n, 0] = 1 / np.sqrt(n)
        augmented[:n, 1:] = z / np.sqrt(n)
        augmented[n:, 1:] = np.eye(p) * np.sqrt(.01)
        target = np.concatenate((y / np.sqrt(n), np.zeros(p)))
        coef = np.linalg.lstsq(augmented, target, rcond=None)[0]
        result[name] = dict(mean=mean, sd=sd, beta=coef[1:], intercept=float(coef[0]))
    return result

def close(actual, expected, label):
    actual, expected = np.asarray(actual), np.asarray(expected)
    if actual.shape != expected.shape or not np.isfinite(actual).all() or not np.isfinite(expected).all():
        raise AssertionError(label + ': shape or finiteness mismatch')
    delta = float(np.max(np.abs(actual - expected)))
    if delta > 1e-9:
        raise AssertionError(f'{label}: max absolute difference {delta:.12g}')
    return delta

def pearson(a, b):
    a, b = a - a.mean(), b - b.mean()
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom <= 0:
        raise ValueError('Constant correlation input')
    return float(a @ b / denom)

def replay(tracks, models):
    out = {}
    for d in range(tracks.shape[0]):
        for j in range(8):
            x = zscore(tracks[d, j, 0, 5])
            matched = zscore(tracks[d, j, 1, 0])[12:-12]
            replaced = zscore(tracks[d, j ^ 7, 1, 0])[12:-12]
            for name in MODELS:
                m = models[name]
                prediction = ((design(x, name) - m['mean']) / m['sd']) @ m['beta'] + m['intercept']
                out[d, name, j] = (pearson(prediction, matched), pearson(prediction, replaced))
    return out

def toy():
    rng = np.random.default_rng(4527)
    a = rng.normal(size=(24, 230))
    c = .8 * a + .2 * a ** 2 + rng.normal(size=a.shape) * .1
    models = fit(a, c)
    for name in MODELS:
        x = design(zscore(a), name).reshape(4944, -1)
        m = models[name]
        x = (x - m['mean']) / m['sd']
        y = zscore(c)[:, 12:-12].reshape(-1)
        alternative = np.linalg.solve(x.T @ x / len(x) + .01 * np.eye(x.shape[1]), x.T @ (y - y.mean()) / len(x))
        close(m['beta'], alternative, name + ' toy independent normal equations')
        close(m['intercept'], y.mean(), name + ' toy intercept')
    tracks = rng.normal(size=(2, 9, 2, 6, 459))
    tracks[:, :, 1, 0] = tracks[:, :, 0, 5]
    values = replay(tracks, models)
    assert len(values) == 48
    assert all(np.isfinite(v).all() for v in values.values())
    assert min(v[0] for v in values.values()) > .9
    assert max(abs(v[1]) for v in values.values()) < .2
    sample = np.arange(30, dtype=float)
    close(design(sample, 'L3')[0], np.arange(9, 16), 'lag order')
    q = design(sample, 'Q3')[0]
    close(q[7:], [i*j for i in range(9, 16) for j in range(i, 16)], 'quadratic order')
    print('PASS manufactured solver, feature order, and replay checks')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--fit-only', action='store_true')
    parser.add_argument('--directory', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    root = args.directory
    with np.load(root / 's45-training.npz', allow_pickle=False) as data:
        a, c = data['a'], data['c']
        assert a.shape == c.shape == (24, 230)
        assert a.dtype == c.dtype == np.float64
        models = fit(a, c)
    supplied = json.loads((root / 's45-model.json').read_text(encoding='utf-8-sig'))
    maximum = 0.
    for name in MODELS:
        for field in ('mean', 'sd', 'beta', 'intercept'):
            maximum = max(maximum, close(models[name][field], supplied[name][field], name + ':' + field))
    print(f'PASS independent augmented solver; max difference {maximum:.12g}')
    if args.fit_only:
        return
    with np.load(root / 's45-tracks.npz', allow_pickle=False) as data:
        tracks = data['tracks']
        assert tracks.shape == (24, 9, 2, 6, 459) and tracks.dtype == np.float64
        assert np.isfinite(tracks).all()
        expected = replay(tracks, models)
    seen = set()
    maximum = 0.
    with (root / 's45-regression.csv').open(encoding='utf-8-sig', newline='') as handle:
        for row in csv.DictReader(handle):
            key = (int(row['draw']), row['model'], int(row['j']))
            assert key not in seen and key in expected, 'Unexpected or duplicate regression row'
            seen.add(key)
            maximum = max(maximum, close([float(row['matched']), float(row['replaced'])], expected[key], str(key)))
    assert seen == set(expected) and len(seen) == 576, 'Incomplete regression table'
    print(f'PASS 576 matched/replaced regression rows; max difference {maximum:.12g}')

if __name__ == '__main__':
    main()
