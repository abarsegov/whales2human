"""Reproduce ELV. See effort-levels.md for pinned inputs and invocation."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import scipy.io

HERE = Path(__file__).resolve().parent
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRED = "355e1b3e8c72a90bf75830ca101cd9f8045b7b9361578848940ef5cefdcb7f25"
PARENT = "5193e39ff0c06ef76f99d0668e79294c89c17e0ede62a0cc063aae6098aa693c"


def checked(path, sha):
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != sha:
            raise ValueError(f"Wrong version of {path.name}")
    return path


def read_module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    src = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(src)
    return src


def by_label(keys, x):
    keys = np.asarray(keys)
    return np.array([np.mean(x[keys == k], axis=0) for k in sorted(set(keys))])


def prepare(folder, table, dirs):
    check = read_module(checked(folder / 'paired_source.py', PAIRED))
    original = read_module(checked(folder / 'parent_source.py', PARENT))
    d = pd.read_csv(checked(table, S19A))
    d = d[d.Tag != 'sw133b'].sort_values("TsTo")
    ids = d[d.Focal == 1].groupby('Tag')
    assert (ids.IDN.nunique() == 1).all() and (ids.Name.nunique() == 1).all()
    wearers = ids.IDN.first().to_dict()
    assert len(set(zip(wearers.values(), ids.Name.first()))) == len(set(wearers.values()))
    pins = json.loads((HERE / 'effort-s06.json').read_text())
    paths = {}
    for name, sha in pins.items():
        path = next((root / name for root in dirs if (root / name).is_file()), None)
        if path is None:
            raise FileNotFoundError(name)
        paths['sw' + name[5:9]] = checked(path, sha)
    assert len(paths) == 22 and set(paths) == set(wearers) == set(d.Tag)
    # The original paired loader takes one directory with these eight files.
    root = next(root for root in dirs if all((root / n).is_file() for n in check.FILE.values()))
    duo = check.load(table, root)
    starts, _, exc = check.collect(duo)
    assert exc['cues'] == 483 and len(starts) == 2
    rows = []

    def add(which, day, tag, obj, a, e, r):
        q = obj.around(a)
        assert len(q) >= 15 and np.all(np.diff(q) > 0)
        rows.append(dict(kind=which, day=day, tag=tag, wearer=wearers[tag],
                         obj=obj, path=paths[tag], a=a, e=e, q=q, r=float(r)))

    for s in starts:
        l, c = s['listener'], s['companion']
        ends = [math.ceil(x['end']) for x in duo[c].calls
                if x['start'] == s['start'] and x['focal'] == '1']
        assert len(ends) == 1
        add('listener', s['date'], l, duo[l], s['aL'], s['eL'], s['rL'])
        add('caller', s['date'], c, duo[c], s['aC'], ends[0], s['rC'])
    assert sorted(len(x['q']) for x in rows[::2]) == [27, 103]
    assert all(x['r'] == .5 for x in rows[::2])
    for tag, g in d.groupby('Tag'):
        obj = original.Tag(paths[tag], g)
        for a, e in obj.starts(False):
            q = obj.around(a)
            r = original.rank(obj.change(a, e), obj.change(q, q))
            add('parent', tag[:-1], tag, obj, a, e, r)
    parent = rows[4:]
    rx = np.array([x['r'] for x in parent])
    date = by_label([x['day'] for x in parent], rx)
    assert len(parent) == 34 and len(date) == 10 and (date > 0).sum() == 4
    assert round(100 * rx.mean(), 1) == 6.3
    return rows


def replay(rows):
    for x in rows[:4]:
        print(x['day'], x['kind'], 'controls', len(x['q']), 'R', round(x['r'], 6))
    par = rows[4:]
    shared = sum(any(x['tag'] == y['tag'] and x['a'] == y['a'] and x['e'] == y['e']
                     for y in par) for x in rows[:4:2])
    print('parent starts, dates, focal labels, R, same tag + integer span as listeners',
          len(par), len(set(x['day'] for x in par)), len(set(x['wearer'] for x in par)),
          round(np.mean([x['r'] for x in par]), 6), shared)


def score(B, A, b, a):
    # Centered midranks, using cross-products to keep proportional ties.
    p = .5 * np.sign(A - a)
    low = .5 * np.sign(b - B)
    r = .5 * np.sign(A * b - a * B)
    post = .5 * (p + r - low)
    return np.column_stack((p, low, r, post, r - post))


def measures(row):
    a, e, q, obj = (row[k] for k in ('a', 'e', 'q', 'obj'))
    starts, ends = np.r_[a, q], np.r_[e, q]
    before = (obj.sum[starts - 1] - obj.sum[starts - 17]) / 16
    after = (obj.sum[ends + 33] - obj.sum[ends + 1]) / 32
    assert np.all(before > 0) and np.all(after > 0)
    B, A, b, c = before[0], after[0], before[1:], after[1:]
    x = score(B, A, b, c)
    assert abs(x[:, 2].mean() - row['r']) < 1e-12
    return before, after, x


def fmt(x):
    return ' '.join('%+.6f' % v for v in x)


def levels(rows):
    print('columns P L R post_credit low_credit | geometric factors post, low, total | raw A/B')
    summary = []
    for row in rows:
        b, a, x = measures(row)
        f = np.log(a[0]) - np.log(a[1:]).mean()
        g = np.log(b[1:]).mean() - np.log(b[0])
        s = np.r_[x.mean(0), f, g, f + g, np.log(a[0] / b[0])]
        if row['kind'] == 'parent':
            summary.append(s)
        else:
            print(row['day'], row['kind'], fmt(s[:5]), '|', fmt(np.exp(s[5:])),
                  'wins', *(x[:, :3] > 0).sum(0), 'ties', *(x[:, :3] == 0).sum(0))
    y = np.asarray(summary)
    print('start mean', fmt(y.mean(0)[:5]), '|', fmt(np.exp(y.mean(0)[5:])))
    for key in ('day', 'wearer'):
        z = by_label([r[key] for r in rows[4:]], y)
        omit = (z.sum(0) - z) / (len(z) - 1)
        print(key, len(z), 'mean', fmt(z.mean(0)[:5]), '|', fmt(np.exp(z.mean(0)[5:])))
        print(key, 'positive', *(z[:, :5] > 0).sum(0))
        print(key, 'omit-one min', fmt(omit.min(0)[:5]), 'max', fmt(omit.max(0)[:5]))


def bounds(q, x):
    """Maximum interval counts and exact extrema per column at that count."""
    n, k = x.shape
    assert n > 0 and np.all(q[1:] >= q[:-1])
    count = np.zeros(n + 1, int)
    lo = np.zeros((n + 1, k))
    hi = np.zeros_like(lo)
    for i, j in enumerate(np.searchsorted(q, q - 51, side='right'), 1):
        take, skip = count[j] + 1, count[i - 1]
        count[i] = max(take, skip)
        if take >= skip:
            lo[i], hi[i] = lo[j] + x[i - 1], hi[j] + x[i - 1]
        if skip > take:
            lo[i], hi[i] = lo[i - 1], hi[i - 1]
        elif skip == take:
            lo[i] = np.minimum(lo[i], lo[i - 1])
            hi[i] = np.maximum(hi[i], hi[i - 1])
    return count[n], lo[n] / count[n], hi[n] / count[n]


def stress(rows):
    print('columns P L R P-L | min and max separately')
    for match in (False, True):
        print('baseline matched', match)
        counts, ext, days = [], [], []
        for row in rows:
            b, _, x = measures(row)
            q = row['q']
            ok = (q + 33 < row['a'] - 17) | (q - 17 > row['e'] + 33)
            if match:
                ratio = b[1:] / b[0]
                ok &= (ratio >= .8) & (ratio <= 1.25)
            u = np.column_stack((x[:, :3], x[:, 0] - x[:, 1]))
            n = 0
            if ok.any():
                n, lo, hi = bounds(q[ok], u[ok])
            if row['kind'] != 'parent':
                print(row['day'], row['kind'], 'eligible', ok.sum(), 'capacity', n,
                      fmt(lo) + ' | ' + fmt(hi) if n else 'unavailable')
            else:
                counts.append(int(n))
                if n:
                    ext.append(np.r_[lo, hi])
                    days.append(row['day'])
        print('parent histogram by capacity starting at zero', np.bincount(counts).tolist())
        if days:
            z = by_label(days, np.array(ext))
            print('available starts, days', len(days), len(z),
                  'start bounds', fmt(np.mean(ext, axis=0)), 'date bounds', fmt(z.mean(0)))
            if len(z) > 1:
                omit = (z.sum(0) - z) / (len(z) - 1)
                print('min date-deleted lower P', round(omit[:, 0].min(), 6))


def validate(rows):
    verifier = read_module(HERE / "effort_checks.py")
    print(verifier.verify(score, bounds))
    n, worst = 0, 0.
    for path in sorted(set(r['path'] for r in rows)):
        mat = scipy.io.loadmat(path, variable_names=['Aw', 'fs'])
        hz = float(mat['fs'].item())
        aw = mat['Aw'].astype(np.float64)

        def level(start, seconds):
            # Build each slice from the original acceleration samples, no
            # one-second bin array, cumulative total, or log differences.
            ticks = np.arange(5 * start, 5 * (start + seconds) + 1)
            indices = np.rint(ticks * hz / 5).astype(int)
            delta = aw[indices[1:]] - aw[indices[:-1]]
            return np.sqrt(np.einsum('ij,ij->i', delta, delta)).mean()

        for r in (row for row in rows if row['path'] == path):
            b, a, x = measures(r)
            q = r['q']
            br = np.array([level(t - 17, 16) for t in np.r_[r['a'], q]])
            ar = np.array([level(t + 1, 32) for t in np.r_[r['e'], q]])
            for left, right in ((b, br), (a, ar)):
                err = np.max(abs(left - right) / right)
                assert err < 1e-6, err
                worst = max(worst, err)
                n += len(left)
            relative = ar / br
            alt = np.column_stack([.5 * np.sign(v[0] - v[1:]) for v in (ar, -br, relative)])
            np.testing.assert_array_equal(x[:, :3], alt)
            mask = lambda v: (v[1:] / v[0] >= .8) & (v[1:] / v[0] <= 1.25)
            np.testing.assert_array_equal(mask(br), mask(b))
    print('slices', n, 'max relative difference %.3g' % worst, 'all wins and bands agree')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Assertions required')
    stage, folder, table, *dirs = sys.argv[1:]
    rows = prepare(Path(folder), Path(table), list(map(Path, dirs)))
    globals()[{'1': 'replay', '2': 'levels', '3': 'stress', '4': 'validate'}[stage]](rows)
