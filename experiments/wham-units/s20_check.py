"""Independent S20 numerical and decision audit; reads sealed synthetic artifacts."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy import linalg
from threadpoolctl import threadpool_limits
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import s20_source

ROOT = Path(__file__).resolve().parent
CASES = ('binary', 'phase', 'saturated', 'shuffle', 'noise', 'binary_B', 'phase_B', 'binary_early', 'phase_early')
BASE = CASES[:5]
ARMS = ('H', 'HR', 'D', 'DR', 'P')
VIEWS = ('binary', 'binary_B', 'binary_early')
PHASE = ('phase', 'phase_B', 'phase_early')


def check_axes(axes):
    # Independent Cholesky whitening of the regularized generalized problem.
    windows = {k: [] for k in ('H', 'D')}
    for study in ('s12', 's13'):
        for d in range(24):
            for case in BASE:
                with np.load(ROOT / (study + '_cache') / f'{d:02d}-{case}.npz', allow_pickle=False) as f:
                    for k in windows:
                        x = np.asarray(f[k], dtype=np.float64)
                        assert x.ndim == 2 and x.shape[0] == 40 and np.isfinite(x).all()
                        windows[k].append(x - x.mean(axis=0))
    for k in ('H', 'D'):
        for permuted in (False, True):
            seq = []
            for n, x in enumerate(windows[k]):
                if permuted:
                    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122720, 1000, n])))
                    x = x[rng.permutation(40)]
                seq.append(x)
            a = np.concatenate([x[:-1] for x in seq])
            b = np.concatenate([x[1:] for x in seq])
            n = len(a)
            c = (a.T @ a + b.T @ b) / (2*n)
            lag = (a.T @ b + b.T @ a) / (2*n)
            reg = c + np.eye(c.shape[0]) * (0.1*np.trace(c)/c.shape[0])
            chol = linalg.cholesky(reg, lower=True)
            left = linalg.solve_triangular(chol, lag, lower=True)
            white = linalg.solve_triangular(chol, left.T, lower=True).T
            white = (white + white.T)/2
            vals, vec = linalg.eigh(white, subset_by_index=[len(c)-2, len(c)-1])
            v = linalg.solve_triangular(chol.T, vec[:, -1], lower=False)
            v /= np.linalg.norm(v)
            if v[np.argmax(np.abs(v))] < 0:
                v = -v
            key = k + ('R' if permuted else '')
            saved = np.asarray(axes[key], dtype=float)
            assert saved.shape == v.shape and np.isfinite(saved).all()
            assert abs(np.linalg.norm(saved)-1) < 1e-8
            assert vals[-1] - vals[-2] > 1e-10
            assert np.max(np.abs(saved-v)) < 1e-6, (key, 'direction')
            lv, rv = lag @ saved, reg @ saved
            ev = float(saved @ lv / (saved @ rv))
            assert abs(ev-vals[-1]) < 1e-8, (key, 'eigenvalue')
            assert np.linalg.norm(lv-ev*rv)/(np.linalg.norm(lv)+np.linalg.norm(ev*rv)) <= 1e-8


def f1(bits, truth):
    a = np.flatnonzero(bits[1:] != bits[:-1]) + 1
    b = np.flatnonzero(truth[1:] != truth[:-1]) + 1
    dp = np.zeros((len(a)+1, len(b)+1), dtype=int)
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            dp[i, j] = max(dp[i-1, j], dp[i, j-1], dp[i-1, j-1]+int(abs(x-y) <= 1))
    return 2*dp[-1, -1]/(len(a)+len(b)) if len(a)+len(b) else 1.0


def number(row, key, val):
    assert row[key] != '' and abs(float(row[key])-float(val)) <= 1e-8, (key, row[key], val)


def main():
    with threadpool_limits(limits=2):
        with np.load(ROOT / 's20-axes.npz', allow_pickle=False) as f:
            axes = {k: f[k].copy() for k in ('H', 'HR', 'D', 'DR')}
        check_axes(axes)
        with np.load(ROOT / 's20-tracks.npz', allow_pickle=False) as f:
            tracks = {k: np.asarray(f[k], dtype=float) for k in ARMS}
        assert all(x.shape == (24, 9, 40) and np.isfinite(x).all() for x in tracks.values())
        with (ROOT / 's20-table.csv').open(newline='', encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        table = {(int(r['draw']), r['case'], r['arm']): r for r in rows}
        assert len(rows) == len(table) == 24*9*5
        assert set(table) == {(d, c, a) for d in range(24) for c in CASES for a in ARMS}
        with (ROOT / 's20-ledger.json').open(encoding='utf-8') as f:
            summary = json.load(f)['summary']
        computed = {}
        for d in range(24):
            truth = np.asarray(s20_source.latent(d)['binary']) > 0
            assert truth.shape == (40,)
            for j, c in enumerate(CASES):
                with np.load(ROOT / 's20_cache' / f'{d:02d}-{c}.npz', allow_pickle=False) as f:
                    for arm in ARMS:
                        raw = np.asarray(f['P' if arm == 'P' else arm[0]], dtype=float)
                        assert raw.shape[0] == 40 and np.isfinite(raw).all()
                        centered = raw - raw.mean(axis=0)
                        projection = centered.reshape(40, -1)[:, 0] if arm == 'P' else centered @ axes[arm]
                        assert np.allclose(projection, tracks[arm][d, j], rtol=1e-7, atol=1e-8), (d, c, arm, 'projection')
                p = tracks['P'][d, j]
                for arm in ARMS:
                    x = tracks[arm][d, j]
                    ss = float(x @ x)
                    good = ss > 1e-12
                    bits = x >= 0 if good else np.ones(40, dtype=bool)
                    cuts = np.count_nonzero(bits[1:] != bits[:-1])
                    m2 = np.mean(x*x)
                    kurt = np.mean(x**4)/(m2*m2) if good else 0
                    call = bool(good and kurt <= 1.5 and 3 <= cuts <= 12)
                    corr = float(np.dot(x, p)/np.sqrt(ss * np.dot(p, p))) if good and np.dot(p, p) > 1e-12 else 0.0
                    r = table[d, c, arm]
                    assert r['bits'] == ''.join('1' if b else '0' for b in bits), (d, c, arm, 'bits')
                    number(r, 'called', int(call)); number(r, 'r', corr)
                    entry = {'call': call, 'r': corr}
                    if c in VIEWS:
                        matches = int(np.count_nonzero(bits == truth))
                        orient = 1 if matches >= 20 else -1
                        acc = max(matches, 40-matches)/40
                        score = f1(bits, truth)
                        recover = bool(call and acc >= .90 and score >= .80)
                        for key, val in (('accuracy', acc), ('f1', score), ('oriented', orient), ('recovery', int(recover))):
                            number(r, key, val)
                        entry.update(orient=orient, recovery=recover)
                    else:
                        assert all(r[k] == '' for k in ('accuracy', 'f1', 'oriented', 'recovery', 'transfer'))
                    computed[d, c, arm] = entry
        for arm in ARMS:
            calls = {c: sum(computed[d, c, arm]['call'] for d in range(24)) for c in CASES}
            views = {}
            for c, phase in zip(VIEWS, PHASE):
                recovery = sum(computed[d, c, arm]['recovery'] for d in range(24))
                joint = sum(computed[d, c, arm]['recovery'] and not computed[d, phase, arm]['call'] for d in range(24))
                transfer = 0
                for d in range(0, 24, 2):
                    a, b = computed[d, c, arm], computed[d+1, c, arm]
                    ok = bool(a['recovery'] and b['recovery'] and a['orient'] == b['orient'])
                    transfer += ok
                    for draw in (d, d+1): number(table[draw, c, arm], 'transfer', int(ok))
                views[c] = dict(recovery=recovery, transfer=transfer, joint=joint)
            regimes = all(views[c]['recovery'] >= 20 and views[c]['transfer'] >= 10 and views[c]['joint'] >= 20 for c in VIEWS) and all(calls[c] <= 3 for c in (*PHASE, 'shuffle', 'noise'))
            exact = bool(regimes and calls['saturated'] <= 3)
            signs = {}
            tracking = None
            if arm in ('H', 'D'):
                for label, sign in (('plus', 1), ('minus', -1)):
                    signs[label] = {c: sum(sign*computed[d, c, arm]['r'] >= .5 and sign*computed[d, c, arm]['r'] - abs(computed[d, c, arm+'R']['r']) >= .2 for d in range(24)) for c in CASES}
                tracking = any(all(signs[s][c] >= 20 for c in CASES if c != 'noise') for s in signs)
            saved = summary[arm]
            assert saved['calls'] == calls, (arm, 'calls')
            assert saved['regimes'] == regimes and saved['exact'] == exact and saved['tracking'] == tracking, (arm, 'gates')
            assert saved['signs'] == signs, (arm, 'signs')
            for c in VIEWS:
                for key, value in views[c].items(): assert saved['views'][c][key] == value, (arm, c, key)
    print('PASS: axes, projections, all 1080 rows, and summary gates')


if __name__ == '__main__':
    main()
