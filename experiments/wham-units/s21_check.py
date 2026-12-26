from pathlib import Path
import csv
import math
import sys
import time
from statistics import median
import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
CASES = ('binary', 'phase', 'binary_B', 'phase_B', 'binary_early', 'phase_early')
TRACK_CASES = (0, 1, 5, 6, 7, 8)
TOL = 1e-8
EPS = 1e-12


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def close(a, b, message):
    check(math.isfinite(float(a)) and math.isfinite(float(b)) and
          math.isclose(float(a), float(b), rel_tol=TOL, abs_tol=TOL),
          f'{message}: {a} != {b}')


def cosine(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na <= EPS or nb <= EPS:
        return 0.0, True
    return float(np.sum(a * b) / (na * nb)), False


def cross(u, v, p, q):
    # Frobenius cosine of u v^T and p q^T, without forming either product.
    # ||U V^T||_F^2 = trace((U^T U)(V^T V)). Contract FEATURE axes.
    # Sum the same trace in blocks to avoid holding two large Gram matrices.
    nu2 = 0.
    for j in range(0, u.shape[1], 128):
        ug = u[:, j:j+128].T @ u
        vg = v[:, j:j+128].T @ v
        nu2 += float(np.sum(ug*vg))
    np2 = float(np.sum(p * p) * np.sum(q * q))
    # Roundoff can make a theoretically nonnegative Gram contraction tiny negative.
    nu = math.sqrt(max(0.0, nu2))
    np_ = math.sqrt(max(0.0, np2))
    if nu <= EPS or np_ <= EPS:
        return 0.0, True
    return float(np.sum((u.T @ p) * (v.T @ q)) / (nu * np_)), False


def read_csv(name, fields, expected):
    with (ROOT / name).open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        check(reader.fieldnames == fields, f'{name}: unexpected columns')
        rows = {}
        for row in reader:
            key = tuple(row[x] for x in expected)
            check(key not in rows, f'{name}: duplicate {key}')
            rows[key] = row
    return rows


def test_cross():
    # Orthogonal timing with one shared feature gives a nonzero cross product.
    p = np.array([[1.], [0.]])
    q = np.array([[0.], [1.]])
    check(cross(p,q,p,q) == (1.,False), 'one-feature norm')
    # Same timing with orthogonal feature directions gives zero.
    u = np.hstack((p,0*p))
    v = np.hstack((0*p,p))
    check(cross(u,v,p,p) == (0.,True), 'feature orthogonality')
    # Multiple blocks, different rows, nontrivial sign and normalization.
    rng = np.random.default_rng(0)
    a,b = rng.normal(size=(2,7,135))
    x,y = rng.normal(size=(2,7,1))
    close(cross(a,b,x,y)[0], cosine(a@b.T,x@y.T)[0], 'rectangular check')


def main():
    within = read_csv('s21-within.csv', ['archive', 'arm', 'view', 'draw', 'margin', 'share', 'binary', 'phase', 'degenerate'], ('archive', 'arm', 'view', 'draw'))
    across = read_csv('s21-across.csv', ['archive', 'arm', 'view', 'pair', 'forward', 'reverse', 'agreement', 'degenerate'], ('archive', 'arm', 'view', 'pair'))
    with np.load(ROOT / 's20-axes.npz', allow_pickle=False) as f:
        axes = {k:f[k] for k in f.files}
    with np.load(ROOT / 's20-tracks.npz', allow_pickle=False) as f:
        tracks = {k:f[k] for k in f.files}
    for arm, key, size in (('h', 'H', 1280), ('hr', 'HR', 1280), ('d', 'D', 32), ('dr', 'DR', 32)):
        check(axes[key].shape == (size,), f'axis {key} shape')
        check(tracks[key].shape == (24, 9, 40), f'tracks {key} shape')
    used_w, used_a = set(), set()
    for archive in ('s12', 's13', 's20'):
        arms = ['H', 'D', 'P'] + (['h', 'hr', 'd', 'dr'] if archive == 's20' else [])
        records = []
        for draw in range(24):
            record = {}
            for ci, case in enumerate(CASES):
                with np.load(ROOT / f'{archive}_cache' / f'{draw:02d}-{case}.npz', allow_pickle=False) as data:
                    values = {}
                    for arm, dim in (('H', 1280), ('D', 32), ('P', 1)):
                        x = np.asarray(data[arm], dtype=np.float64)
                        check(x.shape == (40, dim) and np.isfinite(x).all(), f'{archive} {draw} {case} {arm}')
                        values[arm] = x
                    if archive == 's20':
                        for arm, axis_key, source in (('h', 'H', 'H'), ('hr', 'HR', 'H'), ('d', 'D', 'D'), ('dr', 'DR', 'D')):
                            projected = values[source] @ axes[axis_key]
                            projected -= projected.mean()
                            check(np.allclose(projected, tracks[axis_key][draw, TRACK_CASES[ci]], rtol=TOL, atol=TOL), f'track replay {draw} {case} {arm}')
                            values[arm] = projected[:, None]
                    record[case] = {k: x - x.mean(axis=0, keepdims=True) for k, x in values.items()}
            records.append(record)
        for arm in arms:
            for view, names in (('B', ('binary_B', 'phase_B')), ('E', ('binary_early', 'phase_early'))):
                differences = []
                for draw, rec in enumerate(records):
                    a, c = rec['binary'][arm], rec['phase'][arm]
                    b, f = rec[names[0]][arm], rec[names[1]][arm]
                    u, v = a - c, b - f
                    differences.append((u, v, rec['binary']['P'] - rec['phase']['P'], rec[names[0]]['P'] - rec[names[1]]['P']))
                    margin, dm = cosine(u, v)
                    binary, db = cosine(a, b)
                    phase, dp = cosine(c, f)
                    s = float(np.sum(u*u) + np.sum(v*v))
                    n = float(np.sum((a-b)**2) + np.sum((c-f)**2))
                    ds = s + n <= EPS
                    share = 0.0 if ds else s / (s+n)
                    identity = 2 * (float(np.sum(u*v)) - float(np.sum((a-b)*(c-f))))
                    close(s-n, identity, f'S-N {archive} {arm} {view} {draw}')
                    exchanged = float(np.sum((a-f)**2) + np.sum((c-b)**2))
                    matched = n
                    close(exchanged - matched, 2 * float(np.sum(u*v)), f'assignment {archive} {arm} {view} {draw}')
                    key = (archive, arm, view, str(draw))
                    check(key in within, f'missing within {key}')
                    used_w.add(key)
                    row = within[key]
                    for col, value in (('margin', margin), ('share', share), ('binary', binary), ('phase', phase)):
                        close(float(row[col]), value, f'within {key} {col}')
                    check(row['degenerate'] == str(int(dm or ds or db or dp)), f'within degeneracy {key}')
                for pair in range(12):
                    ui, vi, pi, qi = differences[2*pair]
                    uj, vj, pj, qj = differences[2*pair+1]
                    forward, df = cross(ui, vj, pi, qj)
                    reverse, dr = cross(uj, vi, pj, qi)
                    key = (archive, arm, view, str(pair))
                    check(key in across, f'missing across {key}')
                    used_a.add(key)
                    row = across[key]
                    for col, value in (('forward', forward), ('reverse', reverse), ('agreement', (forward+reverse)/2)):
                        close(float(row[col]), value, f'across {key} {col}')
                    check(row['degenerate'] == str(int(df or dr)), f'across degeneracy {key}')
    check(used_w == set(within), 'unexpected within rows')
    check(used_a == set(across), 'unexpected across rows')
    with (ROOT / 's21-summary.csv').open() as fh:
        groups = list(csv.DictReader(fh))
    check(len(groups) == len({(g['archive'],g['arm']) for g in groups}) == 13, 'summary scope')
    for g in groups:
        base = g['archive'],g['arm']
        def column(rows,k,view):
            return [float(rows[base+(view,str(i))][k]) for i in range(24 if rows is within else 12)]
        margins, shares, agreements = [], [], []
        for view in ('B','E'):
            for k in ('binary','phase','margin','share','agreement'):
                data = column(across if k == 'agreement' else within,k,view)
                close(g[view+'_'+k],median(data),k)
            for dest,k,name in ((margins,'margin','positive'), (shares,'share','dominant'),
                                (agreements,'agreement','consistent')):
                values = column(across if k=='agreement' else within,k,view)
                flags = [val > EPS + (0.5 if k=='share' else 0.) for val in values]
                close(g[view+'_'+name],sum(flags),name)
                dest.append(flags)
        for k, lists in (('both_assignment',margins),('both_stronger',margins+shares),
                         ('both_pairs',agreements)):
            close(g[k],sum(all(bits) for bits in zip(*lists)),k)
    print(f'PASS: {len(used_w)} within, {len(used_a)} across, {len(groups)} summaries and projection replay')


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        start = time.process_time()
        test_cross()
        if sys.argv[1:] == ['--self-test']:
            print('PASS: three Gram identity fixtures')
        else:
            check(len(sys.argv)==1, 'arguments')
            main()
        elapsed = time.process_time()-start
        check(elapsed < 300, 'CPU budget')
        print('CPU seconds',round(elapsed,3))
