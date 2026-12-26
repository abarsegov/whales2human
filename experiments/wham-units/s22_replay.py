"""Independent S22 axis and exhaustive span replay of sealed synthetic artifacts."""
import csv
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import linalg
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
ARMS = ('H', 'D', 'HR', 'DR', 'U', 'V', 'P')
TRAIN_CASES = ('binary', 'phase', 'binary_B', 'phase_B')
TEST_CASES = ('query', 'null', 'forward', 'reverse', 'forward_B', 'reverse_B',
              'forward_early', 'reverse_early', 'qnoise', 'tnoise')


def check_axes(axes):
    data = {}
    for study in ('s12', 's13', 's20'):
        for i in range(24):
            for case in TRAIN_CASES:
                with np.load(ROOT / (study + '_cache') / f'{i:02d}-{case}.npz', allow_pickle=False) as f:
                    for key, dim in (('H', 1280), ('D', 32)):
                        x = np.asarray(f[key], dtype=np.float64)
                        assert x.shape == (40, dim) and np.isfinite(x).all()
                        data[study, i, case, key] = x - x.mean(axis=0)
    for key, dim in (('H', 1280), ('D', 32)):
        u = np.concatenate([data[s, i, 'binary', key] - data[s, i, 'phase', key]
                            for s in ('s12', 's13', 's20') for i in range(24)])
        for perm, name in ((False, key), (True, key + 'R')):
            v = np.concatenate([data[s, (i + int(perm)) % 24, 'binary_B', key] -
                                data[s, (i + int(perm)) % 24, 'phase_B', key]
                                for s in ('s12', 's13', 's20') for i in range(24)])
            n = len(u)
            r = (u.T @ u + v.T @ v) / (2*n)
            ell = (u.T @ v + v.T @ u) / (2*n)
            ridge = 0.1 * np.trace(r) / dim
            assert np.isfinite(ridge) and ridge > 0
            reg = r + ridge*np.eye(dim)
            chol = linalg.cholesky(reg, lower=True)
            left = linalg.solve_triangular(chol, ell, lower=True)
            white = linalg.solve_triangular(chol, left.T, lower=True).T
            white = (white + white.T)/2
            vals, vecs = linalg.eigh(white, subset_by_index=[dim-2, dim-1])
            assert vals[1] - vals[0] > 1e-10
            expected = linalg.solve_triangular(chol.T, vecs[:, -1], lower=False)
            expected /= np.linalg.norm(expected)
            if expected[np.argmax(np.abs(expected))] < 0:
                expected = -expected
            axis = np.asarray(axes[name], dtype=np.float64)
            assert axis.shape == (dim,) and np.isfinite(axis).all()
            assert abs(np.linalg.norm(axis)-1) <= 1e-8 and axis[np.argmax(np.abs(axis))] > 0
            assert np.linalg.norm(axis-expected) <= 1e-6, (name, 'axis mismatch')
            lv, rv = ell @ axis, reg @ axis
            lam = float(axis @ lv / (axis @ rv))
            assert abs(lam-vals[-1]) <= 1e-8
            assert np.linalg.norm(lv-lam*rv)/(np.linalg.norm(lv)+np.linalg.norm(lam*rv)) <= 1e-8


def records(axes):
    result = {}
    for i in range(48):
        for case in (TEST_CASES[:2] if i < 24 else TEST_CASES):
            with np.load(ROOT/'s22_cache'/f'{i:02d}-{case}.npz', allow_pickle=False) as f:
                raw = {}
                for key, dim in (('H', 1280), ('D', 32), ('P', 1)):
                    x = np.asarray(f[key], dtype=np.float64)
                    assert x.shape == (40, dim) and np.isfinite(x).all(), (i, case, key)
                    raw[key] = x - x.mean(axis=0)
            result[i, case] = {a: (raw[a[0]] @ axes[a])[:, None] for a in ('H', 'D', 'HR', 'DR')}
            result[i, case].update(U=raw['H'], V=raw['D'], P=raw['P'])
    return result


def prep(x):
    # Per-length sums and norms of individually centered spans, from raw windows.
    out = {}
    for n in range(12, 29):
        windows = np.lib.stride_tricks.sliding_window_view(x, n, axis=0)
        sums = windows.sum(axis=-1)
        squared = np.einsum('ijk,ijk->i', windows, windows)
        variance = np.maximum(squared - np.einsum('ij,ij->i', sums, sums)/n, 0)
        out[n] = (sums, np.sqrt(variance))
    return out


def best_pair(x, y, px, py):
    gram = x @ y.T
    best = -np.inf
    winner = None
    for n in range(12, 29):
        # Explicit diagonal traces of all n x n submatrices, no flattened feature spans.
        blocks = np.lib.stride_tricks.sliding_window_view(gram, (n, n))
        dot = np.diagonal(blocks, axis1=2, axis2=3).sum(axis=-1)
        sx, nx = px[n]
        sy, ny = py[n]
        centered = dot - sx @ sy.T / n
        denom = nx[:, None] * ny[None, :]
        valid = (nx[:, None] > 1e-12) & (ny[None, :] > 1e-12)
        corr = np.divide(centered, denom, out=np.zeros_like(centered), where=valid)
        score = np.sqrt(n-3)*np.arctanh(np.clip(corr, -.999999, .999999))
        flat = int(np.argmax(score))
        q, t = np.unravel_index(flat, score.shape)
        if score[q, t] > best:
            best = float(score[q, t])
            winner = (int(q), int(t), n, float(corr[q, t]), best)
    return winner


def toy():
    rng = np.random.default_rng(20261226)
    x = rng.normal(size=(40, 3)); y = rng.normal(size=(40, 3))
    y[13:29] = x[4:20]
    result = best_pair(x, y, prep(x), prep(y))
    assert result[:3] == (4, 13, 16) and abs(result[3]-1) < 1e-12, result
    z = np.zeros((40, 2))
    assert best_pair(z, z, prep(z), prep(z)) == (0, 0, 12, 0.0, 0.0)


def main():
    start = time.process_time()
    with threadpool_limits(limits=1):
        toy()
        with np.load(ROOT/'s22-axes.npz', allow_pickle=False) as f:
            axes = {a: np.asarray(f[a], dtype=np.float64) for a in ('H', 'D', 'HR', 'DR')}
        check_axes(axes)
        data = records(axes)
        @lru_cache(maxsize=52)
        def prepared(i, case, arm):
            return prep(data[i, case][arm])
        with (ROOT/'s22-picks.csv').open(newline='', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == ['arm', 'draw', 'case', 'target', 'q', 't', 'length', 'r', 'score']
            rows = list(reader)
        assert len(rows) == 20832
        seen = set()
        for row in sorted(rows, key=lambda r: (r['arm'],r['case'],int(r['draw']))):
            arm, case = row['arm'], row['case']
            draw, target = int(row['draw']), int(row['target'])
            assert arm in ARMS and 0 <= draw < 48 and 0 <= target < 48
            assert case in TEST_CASES and case not in ('query', 'qnoise')
            query_case = 'qnoise' if case == 'tnoise' else 'query'
            key = (arm, draw, case, target)
            assert key not in seen, key
            seen.add(key)
            x, y = data[draw, query_case][arm], data[target, case][arm]
            actual = best_pair(x, y, prepared(draw, query_case, arm), prepared(target, case, arm))
            expected = (int(row['q']), int(row['t']), int(row['length']))
            assert actual[:3] == expected, (key, 'winner', actual[:3], expected)
            assert abs(actual[3]-float(row['r'])) <= 1e-7, (key, 'r', actual[3], row['r'])
            assert abs(actual[4]-float(row['score'])) <= 1e-7, (key, 'score', actual[4], row['score'])
            assert time.process_time()-start < 600, 'CPU budget exceeded'
        print('PASS: independent whitening, toy search, and', len(rows),
              'exhaustive pair maxima; CPU seconds', round(time.process_time()-start, 2))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
