"""Rebuild S5 synthetic acoustic ridge maps without reading labels."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '2'
from pathlib import Path
import hashlib
import json
import sys
import threading
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits

EXPECTED = 'ec56f75c5603396a18dfdfd8eaf9239fc9fddbb3f31535a7e86129c8c2dac2c7'


def normalized_hash(path):
    text = path.read_bytes().decode('utf-8').replace('\r\n', '\n').replace('\r', '\n')
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    start = time.monotonic()
    maps_path, ledger_path = ROOT / 's13-maps.npz', ROOT / 's13-fit.json'
    require(not maps_path.exists() and not ledger_path.exists(), 'output already exists')
    require(normalized_hash(ROOT / 's5_probe.py') == EXPECTED, 'incorrect S5 implementation')
    # Hard wall-clock limit includes cache loading, fitting, validation and saving.
    watchdog = threading.Timer(600.0, lambda: os._exit(124))
    watchdog.daemon = True
    watchdog.start()
    import s5_probe
    data, inputs = s5_probe.arrays()
    maps, folds = {}, []
    for fold in range(4):
        indices = [i for i in range(16) if i % 4 != fold]
        keys = [(f, i, 'clean') for i in range(16) if i % 4 != fold for f in range(3)]
        targets = np.stack([data['spectral'][key] for key in keys])
        require(targets.shape == (36, 25, 40, 4) and np.isfinite(targets).all(), 'bad targets')
        hashes = [{'family': f, 'index': i, 'sha256': inputs[f, i, 'clean']}
                  for f in range(3) for i in sorted(indices)]
        result = {'fold': fold, 'train_indices': indices,
                  'hold_indices': [i for i in range(16) if i % 4 == fold],
                  'clean_archives': hashes, 'residuals': {}}
        for arm, dimension in (('H', 1280), ('D', 32)):
            source = np.concatenate([data[arm][key] for key in keys], dtype=np.float64)
            require(source.shape == (900, 40, dimension) and np.isfinite(source).all(), 'bad source')
            beta, xm, ym = s5_probe.decode_maps(source, targets)
            require(beta.shape == (dimension, 8) and xm.shape == (dimension,) and ym.shape == (4,), 'bad solution shape')
            require(all(np.isfinite(v).all() for v in (beta, xm, ym)), 'nonfinite solution')
            # Independently re-form the normal equations in blocks and check both controls.
            x = source.reshape(-1, dimension)
            y = targets.reshape(-1, 4)
            shifted = np.roll(targets, -12, axis=1).reshape(-1, 4)
            require(np.var(y, axis=0).min() > 0, 'zero target variance')
            gram = np.zeros((dimension, dimension), dtype=np.float64)
            rhs = np.zeros((dimension, 8), dtype=np.float64)
            for first in range(0, len(x), 1024):
                z = x[first:first + 1024] - xm
                t = np.column_stack((y[first:first + 1024] - ym,
                                     shifted[first:first + 1024] - ym))
                gram += z.T @ z
                rhs += z.T @ t
            gram /= len(x)
            rhs /= len(x)
            ridge = .1 * np.trace(gram) / dimension
            require(np.isfinite(ridge) and ridge > 0, 'invalid source variance')
            gram.flat[::dimension + 1] += ridge
            error = gram @ beta - rhs
            residuals = []
            for columns in (slice(0, 4), slice(4, 8)):
                denominator = np.linalg.norm(rhs[:, columns])
                require(np.isfinite(denominator) and denominator > 0, 'invalid normal equation')
                relative = np.linalg.norm(error[:, columns]) / denominator
                require(np.isfinite(relative) and relative <= 1e-8, 'normal equation residual')
                residuals.append(float(relative))
            result['residuals'][arm] = {'aligned': residuals[0], 'shift12': residuals[1]}
            maps.update({f'{arm}{fold}_b': beta, f'{arm}{fold}_x': xm, f'{arm}{fold}_y': ym})
        folds.append(result)
    require(time.monotonic() - start < 600, 'time budget exceeded')
    with maps_path.open('xb') as stream:
        np.savez(stream, **maps)
    digest = hashlib.sha256(maps_path.read_bytes()).hexdigest()
    ledger = {'maps_sha256': digest, 's5_probe_sha256_lf': EXPECTED,
              'script_sha256_lf': normalized_hash(Path(__file__)), 'folds': folds,
              'runtime_seconds': time.monotonic() - start}
    require(ledger['runtime_seconds'] < 600, 'time budget exceeded')
    with ledger_path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(ledger, stream, indent=2, allow_nan=False)
        stream.write('\n')
    watchdog.cancel()
    print('S13 maps rebuilt and normal equations verified')


if __name__ == '__main__':
    with threadpool_limits(limits=2), np.errstate(invalid='raise', divide='raise', over='raise'):
        main()
