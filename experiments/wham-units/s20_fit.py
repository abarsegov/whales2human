"""S20 temporal persistence. Train on H and D only, without target labels."""
import sys
import json
import time
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s12_score import CASES, VIEWS, COLLECTOR, require

AXES = ROOT / 's20-axes.npz'
FIT = ROOT / 's20-fit.json'
CACHE = ROOT / 's20_cache'
SCORE = 'a4b5d3cd8e19577223e21e76d1ed8525e64d7ef1d9e1172c73ce77f2aeda4d7f'
TRAIN = {'s12': '9f329ca92ff506c8b09ae609f42126f52c837159e454dd5f770d672d9bab946a',
         's13': '859265c7d3e8acc525a968fd5c52404b4778c06e1b8f2e15e3bdfc7a88573bb7'}


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def source(p):
    return sha256(p.read_text(encoding='utf8').encode('utf8')).hexdigest()


def inputs():
    require(source(ROOT / 's12_score.py') == SCORE, 'S12 score functions')
    paths, sets = [], []
    for name, digest in TRAIN.items():
        cache = ROOT / (name + '_cache')
        data = cache / 'complete.json'
        require(sha(data) == digest, 'training manifest')
        entries = json.loads(data.read_text())
        index = {(r['draw'], r['case']): r for r in entries}
        require(len(index) == len(entries) == 216, 'training rows')
        for i in range(24):
            for c in CASES[:5]:
                entry = index[i, c]
                p = cache / f'{i:02d}-{c}.npz'
                require(entry['code'] == COLLECTOR and sha(p) == entry['sha'], 'training features')
                paths.append(p)
        sets.extend(entries)
    require(len(paths) == 240 and len({x['input'] for x in sets}) == 432, 'coverage')
    return paths


def solve(z):
    x, y = (np.ascontiguousarray(a).reshape(-1, z.shape[-1])
            for a in (z[:, :-1], z[:, 1:]))
    n, d = x.shape
    require(n == 9360 and np.isfinite(z).all(), 'lagged shape')
    c = (x.T @ x + y.T @ y) / (2*n)
    cross = x.T @ y
    lag = (cross + cross.T) / (2*n)
    ridge = .1 * np.trace(c) / d
    r = c + ridge * np.eye(d)
    vals, axes = eigh(lag, r, subset_by_index=(d-2, d-1))
    v = axes[:, -1].copy()
    v /= np.linalg.norm(v)
    if v[np.argmax(abs(v))] < 0:
        v *= -1
    a, b = lag @ v, vals[-1] * (r @ v)
    norm = np.linalg.norm
    residual = norm(a-b) / (norm(a) + norm(b))
    require(np.isfinite(v).all() and ridge > 0 and vals[1]-vals[0] > 1e-10 and
            residual <= 1e-8, 'invalid eigenproblem')
    return v, dict(top=vals[-1], second=vals[0], ridge=ridge, residual=residual)


def main():
    start = time.monotonic()
    require(not any(p.exists() for p in (AXES, FIT, CACHE)), 'existing fit or test')
    paths = inputs()
    order = np.stack([np.random.Generator(np.random.PCG64(
        np.random.SeedSequence([26122720, 1000, i]))).permutation(40) for i in range(len(paths))])
    require(np.all(np.sort(order) == np.arange(40)), 'shuffle')
    axes, info = {}, {}
    for k, d in (('H', 1280), ('D', 32)):
        z = np.empty((240, 40, d), np.float64)
        for i, path in enumerate(paths):
            with np.load(path, allow_pickle=False) as f:
                require(f[k].shape == (40, d), 'dimensions')
                z[i] = f[k]
        z -= z.mean(axis=1, keepdims=True)
        axes[k], info[k] = solve(z)
        axes[k+'R'], info[k+'R'] = solve(z[np.arange(len(paths))[:, None], order])
    with AXES.open('xb') as f:
        np.savez(f, **axes)
    stamp = dict(code=source(Path(__file__)), train=TRAIN, axes=sha(AXES), stats=info,
                 seconds=time.monotonic()-start)
    require(stamp['seconds'] < 900, 'fit budget')
    with FIT.open('x', encoding='utf8') as f:
        json.dump(stamp, f, indent=2, allow_nan=False)
    print('Froze four axes', stamp['axes'], 'after', round(stamp['seconds'], 2), 's')


if __name__ == '__main__':
    with threadpool_limits(limits=2), np.errstate(over='raise', invalid='raise', divide='raise'):
        main()
