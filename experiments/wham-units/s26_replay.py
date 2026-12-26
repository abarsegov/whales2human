"""Independently certify S26 synthetic winning proposals; no truth or thresholds."""
import csv
import time
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
ARMS = ('H', 'HR', 'D', 'U', 'V', 'P')
CONDITIONS = {
    'Cal': ('query', 'null', 'blank'),
    'A': ('query', 'forward', 'third'),
    'B': ('query', 'forward_B', 'third_B'),
    'E': ('query', 'forward_early', 'third_early'),
    'Missing': ('query', 'forward', 'blank'),
    'Reverse': ('query', 'reverse', 'third'),
    'Orphan': ('orphan','forward','third'),
    'Null': ('query', 'null', 'blank'),
    'Noise': ('qnoise', 'tnoise', 'snoise'),
}
PANELS = ('Real','Binary')
FIELDS = ['panel','arm', 'condition', 'method', 'draw', 'n', 'q', 'j', 't', 'k', 's', 'qt', 'qs', 'ts', 'score']
START = time.process_time()


def budget():
    if time.process_time() - START > 1200:
        raise TimeoutError('1200 CPU seconds exceeded; certification incomplete')


def load_records(panel, axes, indices, case, arm):
    if case.endswith('noise'):
        panel = 'Real'
    result = []
    key = 'H' if arm in ('H', 'HR', 'U') else 'D' if arm in ('D', 'V') else 'P'
    dim = {'H': 1280, 'D': 32, 'P': 1}[key]
    for i in indices:
        with np.load(ROOT / 's26_cache' / f'{panel}-{i:02d}-{case}.npz', allow_pickle=False) as f:
            x = np.asarray(f[key], dtype=np.float64)
        assert x.shape == (40, dim) and np.isfinite(x).all(), (i, case, key)
        x = x - x.mean(axis=0)
        if arm in ('H', 'HR', 'D'):
            x = (x @ axes[arm])[:, None]
        result.append(x)
    return np.stack(result)


def rounded_edges(a, b, gram, n):
    """Raw diagonal traces and raw sliding sums, independently of prefix scoring."""
    m = 41 - n
    wa = np.lib.stride_tricks.sliding_window_view(a, n, axis=1)
    wb = np.lib.stride_tricks.sliding_window_view(b, n, axis=1)
    sa, sb = wa.sum(axis=-1), wb.sum(axis=-1)
    na2 = np.einsum('amdn,amdn->am', wa, wa) - np.einsum('amd,amd->am', sa, sa) / n
    nb2 = np.einsum('bmdn,bmdn->bm', wb, wb) - np.einsum('bmd,bmd->bm', sb, sb) / n
    na = np.sqrt(np.maximum(na2, 0))
    nb = np.sqrt(np.maximum(nb2, 0))
    dot = np.zeros((len(a), len(b), m, m), dtype=np.float64)
    for d in range(n):
        dot += gram[:, :, d:d+m, d:d+m]
    dot -= np.einsum('aid,bjd->abij', sa, sb, optimize=True) / n
    denom = na[:, None, :, None] * nb[None, :, None, :]
    valid = (na[:, None, :, None] > 1e-12) & (nb[None, :, None, :] > 1e-12)
    corr = np.divide(dot, denom, out=np.zeros_like(dot), where=valid)
    scores = np.rint(1e6 * np.sqrt(n-3) * np.arctanh(np.clip(corr, -.999999, .999999)))
    return scores.astype(np.int64).transpose(0, 2, 1, 3).reshape(len(a)*m, len(b)*m)


def verify(tasks):
    start = time.process_time()
    with threadpool_limits(limits=1):
        with np.load(ROOT / 's22-axes.npz', allow_pickle=False) as f:
            axes = {a: np.asarray(f[a], dtype=np.float64) for a in ('H', 'HR', 'D')}
        for a, size in (('H', 1280), ('HR', 1280), ('D', 32)):
            assert axes[a].shape == (size,) and np.isfinite(axes[a]).all()
        with (ROOT / 's26-picks.csv').open(newline='', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == FIELDS
            rows = list(reader)
        assert len(rows) == 5184
        picks = {}
        for r in rows:
            arm, cond, method = r['arm'], r['condition'], r['method']
            draw = int(r['draw'])
            assert arm in ARMS and cond in CONDITIONS and method in ('pair', 'triple')
            assert draw in (range(24) if cond == 'Cal' else range(24, 48))
            assert r['panel'] in PANELS
            key = (r['panel'], arm, cond, method, draw)
            assert key not in picks
            for f in ('n', 'q', 'j', 't', 'qt', 'score'):
                r[f] = int(r[f])
            if method == 'pair':
                assert all(r[f] == '' for f in ('k', 's', 'qs', 'ts'))
            else:
                for f in ('k', 's', 'qs', 'ts'):
                    r[f] = int(r[f])
            assert 12 <= r['n'] <= 28 and 0 <= r['q'] <= 40-r['n']
            assert 0 <= r['j'] < 24 and 0 <= r['t'] <= 40-r['n']
            if method == 'triple':
                assert 0 <= r['k'] < 24 and 0 <= r['s'] <= 40-r['n']
            picks[key] = r
        perm_t = np.random.default_rng(np.random.SeedSequence([26122726, 1000, 0])).permutation(24)
        perm_s = np.random.default_rng(np.random.SeedSequence([26122726, 1000, 1])).permutation(24)
        for panel in PANELS:
            for arm, cond in tasks:
                qc, tc, sc = CONDITIONS[cond]
                base = 0 if cond == 'Cal' else 24
                ids = np.arange(base, base+24)
                q = load_records(panel, axes, ids, qc, arm)
                t = load_records(panel, axes, ids[perm_t], tc, arm)
                s = load_records(panel, axes, ids[perm_s], sc, arm)
                # Gram products are computed once; span dots below use explicit traces.
                gqt = np.einsum('aid,bjd->abij', q, t, optimize=True)
                gqs = np.einsum('aid,bjd->abij', q, s, optimize=True)
                gts = np.einsum('aid,bjd->abij', t, s, optimize=True)
                for n in range(12, 29):
                    budget()
                    m = 41-n
                    qt = rounded_edges(q, t, gqt, n)
                    qs = rounded_edges(q, s, gqs, n)
                    ts = rounded_edges(t, s, gts, n)
                    for qi, draw in enumerate(ids):
                        pair = picks[panel, arm, cond, 'pair', int(draw)]
                        tri = picks[panel, arm, cond, 'triple', int(draw)]
                        for x in range(m):
                            rowqt, rowqs = qt[qi*m+x], qs[qi*m+x]
                            # First qualifying pair already wins ties in bank/start order.
                            eligible = np.flatnonzero(rowqt >= pair['score'])
                            if eligible.size:
                                best = rowqt[eligible].max()
                                pos = int(eligible[np.flatnonzero(rowqt[eligible] == best)[0]]); j, y = divmod(pos, m)
                                candidate = (int(rowqt[pos]), -n, -x, -j, -y)
                                reported = (pair['score'], -pair['n'], -pair['q'], -pair['j'], -pair['t'])
                                assert candidate <= reported, (arm, cond, draw, 'pair better', candidate, reported)
                            ai = np.flatnonzero(rowqt >= tri['score'])
                            bi = np.flatnonzero(rowqs >= tri['score'])
                            if ai.size and bi.size:
                                sub = ts[np.ix_(ai, bi)]
                                ii, jj = np.nonzero(sub >= tri['score'])
                                if ii.size:
                                    av, bv = rowqt[ai[ii]], rowqs[bi[jj]]
                                    cv = sub[ii, jj]
                                    mins = np.minimum(np.minimum(av, bv), cv)
                                    sums = av + bv + cv
                                    bestmin = mins.max()
                                    mask = mins == bestmin
                                    bestsum = sums[mask].max()
                                    loc = np.flatnonzero(mask & (sums == bestsum))[0]
                                    j, y = divmod(int(ai[ii[loc]]), m)
                                    k, z = divmod(int(bi[jj[loc]]), m)
                                    candidate = (int(bestmin), int(bestsum), -n, -x, -j, -y, -k, -z)
                                    reported = (tri['score'], tri['qt']+tri['qs']+tri['ts'], -tri['n'], -tri['q'], -tri['j'], -tri['t'], -tri['k'], -tri['s'])
                                    assert candidate <= reported, (arm, cond, draw, 'triple better', candidate, reported)
                        if n == pair['n']:
                            v = int(qt[qi*m+pair['q'], pair['j']*m+pair['t']])
                            assert v == pair['qt'] == pair['score'], (arm, cond, draw, 'pair edge')
                        if n == tri['n']:
                            a, b = tri['j']*m+tri['t'], tri['k']*m+tri['s']
                            actual = (int(qt[qi*m+tri['q'], a]), int(qs[qi*m+tri['q'], b]), int(ts[a, b]))
                            assert actual == (tri['qt'], tri['qs'], tri['ts']) and min(actual) == tri['score'], (arm, cond, draw, 'triple edges', actual)
                assert time.process_time()-start < 1200
        budget()
        return time.process_time()-start


def main():
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(a, c) for c in CONDITIONS for a in ARMS]
    with ProcessPoolExecutor(max_workers=3) as pool:
        elapsed = 0.
        for i, value in enumerate(pool.map(verify, [jobs[k::3] for k in range(3)])):
            elapsed += value
            print('certified', 1728*(i+1), 'proposals', flush=True)
    elapsed += time.process_time()-START
    assert elapsed < 1800
    print('PASS: 5184 independent global maxima and edges; CPU seconds', round(elapsed, 2))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()

