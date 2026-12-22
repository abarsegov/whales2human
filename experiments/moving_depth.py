"""MD-01. S160W (Wensveen et al., 3S-2019-OPS), T-629 and T-1636 geometry."""
from collections import Counter, namedtuple
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
import rdata

PIN = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]
METRICS = ('closing', 'B', 'A', 'B_first', 'B_last', 'old', 'improvement', 'lo', 'hi')
Track = namedtuple('Track', 't ids z marks')
Case = namedtuple('Case', 'pair b a i j mark outcome key')


def read(path):
    assert sha256(path.read_bytes()).hexdigest() == PIN
    data = rdata.read_rda(path)
    m = data['mtab'].copy()
    m['base'] = np.asarray(data['fitBool_baseline'], dtype=bool)
    assert m.index.is_unique
    tracks = {}
    for names in PAIRS:
        for tag in names:
            v = m[m.ind == 'sw19_' + tag].sort_values('datetime')
            t, z, x = v[['datetime','depth_first','BUZZ_pres']].to_numpy(
                float, na_value=np.nan).T
            ok = v.base.to_numpy(dtype=bool)
            t10 = np.rint(t * 10).astype(np.int64)
            assert np.all(np.diff(t10) == 600) and np.max(abs(10*t - t10)) < 1e-4
            tracks[tag] = Track(t10, v.index.to_numpy(int), np.where(ok, z, np.nan),
                                np.where(ok & np.isfinite(x), x > 0, np.nan))
    return tracks


def collect(tracks, spaced=False):
    counts = Counter()
    rows = []
    for names in PAIRS:
        for listener, source in permutations(names):
            b, a = tracks[listener], tracks[source]
            prior = -np.inf
            for i, t in enumerate(b.t):
                counts['total'] += 1
                j = np.searchsorted(a.t, t - 600, side='right') - 1
                if min(i, j) < 3 or not 600 <= t - a.t[j] < 1200:
                    counts['edge'] += 1
                    continue
                history = np.r_[b.z[i-3:i+1], a.z[j-3:j+1],
                                b.marks[i-3:i], a.marks[j-3:j]]
                if not np.isfinite(history).all():
                    counts['history'] += 1
                    continue
                cue, start = a.z[j], b.z[i]
                sign = np.sign(cue - start)
                if min(cue, start) < 30 or not 10 <= abs(cue - start) <= 150:
                    counts['geometry'] += 1
                    continue
                if sign * (start - b.z[i-1]) < 10:
                    counts['approach'] += 1
                    continue
                if spaced and t - prior < 1200:
                    counts['overlap'] += 1
                    continue
                prior = t
                mark = int(a.marks[j-1])
                if i+2 >= len(b.t) or not np.isfinite(b.z[i+1:i+3]).all():
                    counts['lost' + str(mark)] += 1
                    continue
                signed = sign * (b.z[i+2] - cue)
                y = 0 if signed < -10 else 1 if signed < 10 else 2
                key = int(b.ids[i]), int(a.ids[j-1])
                rows.append(Case(names[0][:3], listener, source, i, j, mark, y, key))
    assert counts['total'] == sum(counts.values()) - counts['total'] + len(rows)
    assert len(set(r.key for r in rows)) == len(rows)
    census = [[sum(r.mark == x and r.outcome == y for r in rows) for y in range(3)]
              for x in [0, 1]]
    print('spaced', spaced, dict(counts), 'original endpoints 0/1', census)
    if not spaced:
        assert [counts[k] for k in ['total','edge','history','geometry','approach',
                                    'lost0','lost1']] == [8774,3442,1370,3333,385,2,1]
        assert census == [[38,6,87],[64,7,39]]
    return rows


def aligned(a, tick):
    right = np.searchsorted(a.t, tick)
    if right == len(a.t) or tick < a.t[0]:
        return None
    left = right if tick == a.t[right] else right - 1
    x, y = a.z[[left, right]]
    if not np.isfinite([x, y]).all():
        return None
    return x + (y - x) * ((tick - a.t[left]) / 600), x, y


def decompose(cur, end, prev, old, p, q):
    def f(a):
        return abs(cur-a) - abs(end-a)

    def g(b):
        return abs(b-p[0]) - abs(b-q[0])

    first, last = f(p[0]), f(q[0])
    cb, ca = (first + last)/2, (g(cur) + g(end))/2
    closing = abs(cur - p[0]) - abs(end - q[0])
    assert abs(cb + ca - closing) < 1e-9
    assert abs(first + g(end) - closing) < 1e-9 and abs(last + g(cur) - closing) < 1e-9
    advantage = abs(cur + 2*(cur-prev) - q[0]) - abs(end-q[0])
    bounds = [sorted(map(f, a[1:])) for a in (p, q)]
    lo, hi = np.mean(bounds, axis=0)
    assert lo - 1e-8 <= cb <= hi + 1e-8
    return np.array([closing, cb, ca, first, last, f(old), advantage, lo, hi])


def outcomes(tracks, rows, offset):
    # Positive offset adds seconds to A's clock. Keep forecast eligibility fixed.
    measured = []
    for r in rows:
        a, b, i = tracks[r.a], tracks[r.b], r.i
        p, q = (aligned(a, b.t[i+k] - 10*offset) for k in [0, 2])
        if p is None or q is None:
            continue
        values = decompose(b.z[i], b.z[i+2], b.z[i-1], a.z[r.j], p, q)
        measured.append((r, values))
    return measured


def fmt(arr):
    return ' '.join(f'{x:+.4f}' for x in arr)


def contrast(label, data, verbose=True):
    split = [[v for r, v in data if r.mark == flag] for flag in [0, 1]]
    sizes = list(map(len, split))
    if not min(sizes):
        if verbose:
            print(label, sizes, 'no contrast')
        return None, False
    u, m = [np.mean(g, axis=0) for g in split]
    v = m - u
    v[-2:] = m[-2:] - u[[-1,-2]]
    assert v[-2] - 1e-8 <= v[1] <= v[-1] + 1e-8
    if verbose:
        print(label, sizes, fmt(v))
    if label == 'pool':
        print('means 0', fmt(u))
        print('means 1', fmt(m))
    return v, min(sizes) >= 5


def report(tracks, rows, offset=0, full=False):
    scored = outcomes(tracks, rows, offset)
    print('A offset', offset, 'complete', len(scored), '/', len(rows))
    coverage = []
    for flag in [0, 1]:
        total = sum(r.mark == flag for r in rows)
        kept = sum(r.mark == flag for r, _ in scored)
        coverage.append(kept/total)
    contrasts = []
    supported = 0
    if full:
        contrast('pool', scored)
    for names in PAIRS:
        name = names[0][:3]
        part = [(r,v) for r,v in scored if r.pair == name]
        origin = [sum(r.pair == name and r.mark == x for r in rows) for x in [0,1]]
        if full:
            print('before', name, origin)
        d, ok = contrast(name, part, full)
        if d is not None:
            contrasts.append(d)
            supported += int(ok)
        if full:
            for who in names:
                contrast(who, [(r,v) for r,v in part if r.b == who])
    if not contrasts:
        print('no pair has both marks')
        return scored
    ds = np.array(contrasts)
    avg = ds.mean(axis=0)
    print('equal pair', len(ds), fmt(avg))
    print('coverage 0/1', fmt(coverage), 'pairs >=5 per flag', supported)
    if full:
        assert len(ds) >= 2
        loo = (ds[:,1].sum() - ds[:,1])/(len(ds)-1)
        print('drop pair B', fmt(loo))
        positive = (avg[1] > 0 and sum(ds[:,1] > 0) >= 3 and min(loo) > 0
                    and min(avg[[3,4,6]]) > 0)
        adequate = min(coverage) >= .90 and supported >= 3
        print('adequate', bool(adequate), 'all sign checks', bool(positive),
              'zero inside outer bounds', bool(avg[-2] <= 0 <= avg[-1]))
        r,v = min(((r,v) for r,v in scored if r.mark), key=lambda z:z[1][1])
        print('smallest marked B', r.b, r.a, 'B,A rows', r.key, fmt(v))
    return scored


def main(path):
    if not __debug__:
        raise ValueError('assertions required')
    tracks = read(path)
    rows = collect(tracks)
    print('counts [unmarked, marked], marked minus unmarked, metres', *METRICS)
    primary = report(tracks, rows, full=True)
    for dt in [-20,20]:
        report(tracks, rows, offset=dt)
    report(tracks, collect(tracks, spaced=True))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from check_moving import rebuild
    other = rebuild(path)
    assert {r.key for r,_ in primary} == set(other)
    err = max(np.max(np.abs(other[r.key] - v[[1,2,6]])) for r,v in primary)
    assert err < 1e-7
    print('second construction matched', len(other), 'keys and all three components within 1e-7 m')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
