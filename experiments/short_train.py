"""Regular order at short lengths. Supply three paths. See short-train.md."""
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from short_recount import check

# Original input checksums and reference raw acceleration counts from T-3643, e36968def.
DIGESTS = """17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  retagged.csv
266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2  clall.txt
1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48  S06/sw14_119aprh10.mat
782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e  S06/sw14_119bprh10.mat
d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c  S06/sw15_078aprh10.mat
d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef  S06/sw15_078bprh10.mat
88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704  S06/sw15_078cprh10.mat
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  S06/sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  S06/sw15_090bprh10.mat
f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e  S06/sw15_091aprh10.mat
b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853  S06/sw15_091bprh10.mat"""
PARENT = """119a 451 112 82 58 57
119b 320 79 52 37 42
078a 443 110 68 52 55
078b 169 42 29 18 18
078c 153 38 26 17 22
090a 351 87 56 42 46
090b 339 84 53 42 35
091a 319 79 50 35 32
091b 296 74 64 36 35"""
EXPECTED = {k: tuple(map(int, r)) for k, *r in map(str.split, PARENT.splitlines())}
WEAR = dict(zip(EXPECTED, [(697, 33363), (0, 31572), (0, 35538), (642, 18930),
                          (0, 16346), (0, 36851), (0, 32423), (0, 31504), (5373, 29500)]))
SHORT = np.arange(21, 26)
SPARSE = np.array([0, 12, 23, 35, 47])
SHIFTS = (0., -17., 17.)
EPS = 1e-9


def inputs(marks, calls, folder):
    paths = {}
    for line in DIGESTS.splitlines():
        expected, name = line.split()
        path = {'clall.txt': marks, 'retagged.csv': calls}.get(name, folder / Path(name).name)
        h = hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda: f.read(2**20), b''):
                h.update(chunk)
        if h.hexdigest() != expected:
            raise ValueError('hash mismatch ' + name)
        if name.startswith('S06/'):
            paths[path.name[5:9]] = path
    assert set(paths) == set(EXPECTED)
    ann = {k: [] for k in paths}
    with calls.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            k = row['Tag'][2:]
            if k in ann:
                start = float(row['TsTo'])
                gaps = [float(row[f'ICI{j}'] or 0) for j in range(1, min(int(row['nClicks']), 41))]
                ann[k].append(start)
                ann[k].extend(start + np.cumsum([x for x in gaps if x > 0]))
    names = {('"' + p.name[:9] + '"').encode(): k for k, p in paths.items()}
    times = {k: set() for k in paths}
    with marks.open('rb') as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for row in f:
            if b'"sw1' in row:
                _, s, who, _ = row.split()
                if who in names:
                    times[names[who]].add(float(s))
    return paths, ann, times


def blocks(k, ann, times):
    lo, hi = WEAR[k]
    cuts = np.sort(ann[k])
    series = np.array(sorted(times[k]))
    parts = [series]
    if k == '091a':
        parts = [series[series < 6432 - EPS], series[series > 6443.23 + EPS] - 11.23]
    kept = []
    for t in parts:
        d = np.diff(t)
        for run in np.split(t, np.where((d < .25 - EPS) | (d > 1.5 + EPS))[0] + 1):
            for i in range(0, len(run) - 47, 48):
                q = run[i:i+48]
                if q[0] < lo + 20 - EPS or q[-1] > hi - 20 + EPS:
                    continue
                if k == '091a' and q[-1] >= 6372 - EPS and q[0] <= 6492 + EPS:
                    continue
                j = np.searchsorted(cuts, q[0] - 60 - EPS)
                if j == len(cuts) or cuts[j] > q[-1] + 60 + EPS:
                    kept.append(q)
    held = np.arange(len(kept)) % 5 == 4
    return np.array(kept)[~held], np.array(kept)[held]


def sensor(path):
    z = loadmat(path, variable_names=['fs', 'A'])
    a = z['A'].astype(float)
    assert z['fs'].item() == 10 and a.shape[1:] == (3,)
    return a, a[:-2] - 2*a[1:-1] + a[2:]


def embedding(diff, t):
    at = t * 10
    ix = np.floor(at).astype(int)
    j = ix[..., None] + np.arange(-3, 2)
    assert j.min() >= 0 and j.max() + 1 < len(diff)
    f = (at - ix)[..., None, None]
    v = ((1-f) * diff[j] + f * diff[j+1]).reshape(*t.shape, 15)
    assert np.isfinite(v).all()
    norm = np.linalg.norm(v, axis=-1, keepdims=True)
    return (v / np.where(norm > 0, norm, 1)).mean(axis=-2)


def fit(diff, train):
    x, left, right = [embedding(diff, train + s) for s in SHIFTS]
    delta = x - (left + right) / 2
    cov = np.cov(delta, rowvar=False, bias=True)
    r = cov + np.eye(15) * np.trace(cov) / 150
    w = np.linalg.solve(r, delta.mean(0))
    return w / np.sqrt(w @ r @ w)


def flip(t):
    return t[..., :1] + t[..., -1:] - t[..., ::-1]


def score(diff, w, t):
    rev = flip(t)
    results = []
    for s in SHIFTS:
        value = (embedding(diff, t+s) - embedding(diff, rev+s)) @ w
        assert np.isfinite(value).all()
        results.append(.5 + .5 * np.sign(value) * (np.abs(value) > 1e-10))
    return np.stack(results, -1)


def reproduce(paths, ann, times):
    pool = {}
    for k in EXPECTED:
        train, test = blocks(k, ann, times)
        _, diff = sensor(paths[k])
        w = fit(diff, train)
        counts = (len(train), len(test), *score(diff, w, test).sum(0))
        if counts != EXPECTED[k]:
            raise ValueError((k, counts, EXPECTED[k]))
        print(k, 'train test original -17 +17', *map(int, counts))
        pool[k] = (train, test, w)
    print('Reference matched on all tags')
    return pool


def footprint(t, shifts, n):
    # Raw A indices read including the second neighbour when the interpolation weight is zero.
    ix = np.concatenate([np.floor(10 * (t+s)).astype(int) for s in shifts], axis=1)
    j = (ix[..., None] + np.arange(-3, 5)).reshape(len(t), -1)
    assert j.min() >= 0 and j.max() < n
    return j


def disjoint(train, test, n):
    # Intervals are deliberately more conservative than the individual sample sets.
    overlap = ((train[:, 0, None]-17.4 <= test[:, -1]+17.4) &
               (train[:, -1, None]+17.4 >= test[:, 0]-17.4))
    clean = train[~overlap.any(1)]
    touched = np.zeros(n, bool)
    touched[footprint(train, SHIFTS, n)] = True
    kept = np.zeros(n, bool)
    kept[footprint(clean, SHIFTS, n)] = True
    indices = np.c_[test, flip(test)]
    counts = []
    for shifts in [(0.,), SHIFTS]:
        ix = footprint(indices, shifts, n)
        assert not kept[ix].any()
        counts.extend([touched[ix].any(1).sum(), touched[np.unique(ix)].sum()])
    return clean, counts


def fmt(x):
    return ' '.join(f'{q:.6f}' for q in x)


def summarize(table):
    by_day = np.array([np.mean([v for k, v in table.items() if k.startswith(day)], 0)
                       for day in ['119', '078', '090', '091']])
    for label, scores in zip(['119', '078', '090', '091'], by_day):
        print(label, fmt(scores.ravel()), '48-central', f'{scores[0, 0]-scores[1, 0]:+.6f}')
    overall = by_day.mean(0)
    near = np.mean([by_day[0], by_day[1], by_day[2:].mean(0)], axis=0)
    repeat = (by_day[[0, 3]].mean(0) + by_day[[1, 2]].mean(0)) / 2
    for name, result in [('equal dates', overall), ('090+091', near), ('paired dates', repeat)]:
        print(name, fmt(result.ravel()))
    for j in [0, 1]:
        x = overall[j]
        drops = np.array([np.delete(by_day[:, j], i, axis=0).mean(0) for i in range(4)])
        passed = (x[0] >= .60 and x[0] - x[1:].max() >= .05 and by_day[:, j, 0].min() > .5
                  and (drops[:, 0] > .5).all() and (drops[:, 0] > drops[:, 1:].max(1)).all())
        print(['48', 'central'][j], 'pass', bool(passed), 'dropping 119 / 078 / 090 / 091',
              ' / '.join(fmt(row) for row in drops))


def test_lengths(paths, pool):
    fitted = {}
    print('tag train retained test / overlapping test blocks and distinct A rows for 48 at 0, then all shifts')
    for k, (train, test, w) in pool.items():
        a, diff = sensor(paths[k])
        kept, counts = disjoint(train, test, len(a))
        print(k, len(train), len(kept), len(test), *counts)
        if len(kept) < 20 or len(test) < 5:
            raise ValueError('not enough support for disjoint fit')
        fitted[k] = kept, fit(diff, kept)
    tables = [{}, {}]
    distances = [[], [], []]
    print('central votes at 0 -17 +17 by tag, original then separated')
    for k, (train, test, w) in pool.items():
        a, diff = sensor(paths[k])
        center, spread = test[:, SHORT], test[:, SPARSE]
        for d, t in zip(distances, (test, center, spread)):
            d.extend(np.abs((t - flip(t))[:, 1:-1]))
        windows = np.lib.stride_tricks.sliding_window_view(test, 5, axis=1)
        totals = []
        for table, (tr, weight) in zip(tables, [(train, w), fitted[k]]):
            core = score(diff, weight, center)
            np.testing.assert_array_equal(core, check(a, tr, test))
            totals.extend(core.sum(0))
            all5 = np.mean([score(diff, weight, piece) for piece in np.array_split(windows, 4, axis=1)],
                           axis=(0, 2))
            table[k] = np.array([score(diff, weight, test), core, score(diff, weight, spread), all5]).mean(1)
        print(k, *totals)
    print('All central votes matched separate interpolation and Cholesky fit.')
    print('geometry, block median of median |change| in ms, share of interior marks below 100 ms')
    for name, values in zip(['48', 'central', 'spread'], distances):
        print(name, fmt([np.median(np.median(values, axis=1))*1000, np.mean(np.array(values) < .1)]))
    for name, table in zip(['parent', 'separated'], tables):
        print(name, '48 / central / spread / all starts, each 0 -17 +17')
        summarize(table)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation enabled')
    data = inputs(*map(Path, sys.argv[1:]))
    test_lengths(data[0], reproduce(*data))
