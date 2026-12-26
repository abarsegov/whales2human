"""RF-01/02 exact Measured eligibility, no water scores."""
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
import gzip
from hashlib import sha256
from math import cos, fsum, radians, sqrt
from pathlib import Path
import sys
from types import ModuleType
import numpy as np

if not __debug__:
    raise RuntimeError("Assertions required")
root = Path(sys.argv[1]).resolve()
pins = {
    'adeon/far.py': '478b2e46707efa34c1953058eb14f7eab44ec3decf0e23b28c29dc1aa6a719d0',
    'aeon/again.py': '9e0153ce2d48dfcca19f0159522343cf23bdce3f5e606cf59f0dfc7c1dbc14bb',
    'aeon/built-inside.csv.gz': 'c66fa11c7d4ac7e2700196600d70774521cbd547663d45dbb57dd91949c1e7e0',
    'gulf-water/ranges.csv': '2d6b4883bae102f3d38f75ea2b41beaa53274ca402ca7d848f926882a98966aa',
    'gulf-water/near_water.py': 'd9e64c670f40bee4656f9344f536396be4eb7c5939bca391c1d1c13621862133',
    'gulf-water/carry.py': 'd9d601c99d234fec2835252cfbb6638887168687fc2c4cf5735b8c8f5101b7e1',
}
for path, digest in pins.items():
    assert sha256((root / path).read_bytes()).hexdigest() == digest, path
# Never call raw hydrophone processing. Only run pinned table code.
sys.modules['lander'] = ModuleType('lander')
sys.path.insert(0, str(root / 'gulf-water'))
import near_water as nw
assert not nw.AS_SCORED
ref = nw.Measured()
decimal = {}
tracks = defaultdict(lambda: defaultdict(list))
with gzip.open(root / 'aeon/built-inside.csv.gz', 'rt') as f:
    for r in csv.DictReader(f):
        key = r['recording'], r['station_day']
        value = float(r['bearing'])
        assert decimal.setdefault(value, Fraction(r['bearing'])) == Fraction(r['bearing'])
        sec = float(r['second'])
        assert decimal.setdefault(sec, Fraction(r['second'])) == Fraction(r['second'])
        tracks[key][int(r['whale'])].append((float(r['second']), float(r['bearing'])))
dist = {}
with (root / 'gulf-water/ranges.csv').open() as f:
    for r in csv.DictReader(f):
        k = r['recording'], int(r['whale'])
        assert k not in dist and (k[0], r['station_day']) in tracks
        assert k[1] in tracks[k[0], r['station_day']]
        dist[k] = float(r['range_m'])


def station(key):
    name, d = key
    return (d[:-8], name.rsplit('/', 1)[-1].partition('.')[0])


def day(d):
    return date(int(d[-8:-4]), int(d[-4:-2]), int(d[-2:])).toordinal()


def stats(points):
    n = len(points)
    tm = fsum(t for t, _ in points) / n
    bm = fsum(b for _, b in points) / n
    xx = fsum(((t - tm)/60)**2 for t, _ in points)
    slope = fsum((t - tm) * (b - bm)/60 for t, b in points) / xx
    var = fsum((b - bm - slope*(t - tm)/60)**2 for t, b in points)/(n-2)
    return bm, slope, sqrt(2 * max(var, .05**2)/xx)


def turn(x):
    return (x + 180) % 360 - 180


def means(pts):
    angles = [t[1] for t in pts]
    return np.mean(angles), sum(decimal[x] for x in angles) / len(angles)


def exact_slope(points):
    t = [decimal[x] for x, _ in points]
    y = [decimal[b] for _, b in points]
    n = len(t)
    xy = n*sum(a*b for a,b in zip(t,y)) - sum(t)*sum(y)
    xx = n*sum(a*a for a in t) - sum(t)**2
    return abs(60*xy/xx)


def numpy_slope(points):
    t, y = np.array(points).T
    u = (t - t.mean()) / 60
    return (u @ y) / (u @ u)


meta, pool, angles, slopes, binary = [], [], [], [], []
for key, whales in tracks.items():
    for i in sorted(whales):
        w = whales[i]
        assert all(a[0] < b[0] for a, b in zip(w, w[1:]))
        if (key[0], i) in dist and len(w) >= 4:
            angles.append(means(w))
            slopes.append(exact_slope(w))
            binary.append(numpy_slope(w))
            meta.append(station(key))
            pool.append((day(key[1]), *stats(w), dist[key[0], i]))
binary = np.asarray(binary)
np.testing.assert_array_equal(binary, ref.pool[:, 2])
np.testing.assert_allclose(pool, ref.pool, atol=1e-8, rtol=1e-8)


def eligible(own, broad, bearing, exact=False):
    off = {i: abs(turn(angles[i][int(exact)] - bearing)) for i in own}
    close = [i for i in own if off[i] < 20]
    if len(close) >= 5:
        return 'within', close
    if len(own) >= 5:
        ordered = sorted(own, key=off.get)
        if len(own) > 5:
            assert off[ordered[5]] != off[ordered[4]], 'angular tie'
        return 'nearest', ordered[:5]
    return 'fallback', broad


def foreign(indices, st):
    return Fraction(sum(meta[i] != st for i in indices), len(indices))


def scan():
    out, ties = [], 0
    for key, whales in tracks.items():
        name, d = key
        st, stamp = station(key), day(d)
        away = [k for k, p in enumerate(pool) if abs(p[0] - stamp) >= 3]
        site = [k for k in away if meta[k][0][:5] == d[:5]]
        own = [k for k in away if meta[k] == st]
        broad = site if len(site) >= 5 else away
        ids = sorted(whales)
        for u, i in enumerate(ids):
            for j in ids[:u]:
                a, b = whales[i], whales[j]
                lo, hi = max(a[0][0], b[0][0]), min(a[-1][0], b[-1][0])
                if hi - lo < 120:
                    continue
                pts = [[p for p in v if lo <= p[0] <= hi] for v in (a, b)]
                if min(map(len, pts)) < 4:
                    continue
                pair = list(map(stats, pts))
                g1, g2 = map(means, pts)
                gap = turn(pair[0][0] - pair[1][0])
                assert (abs(gap) < 12) == (abs(turn(g1[1]-g2[1])) < 12)
                if abs(gap) < 12:
                    continue
                ix = len(out)
                rd, rc, rs = ref.rows[ix]
                assert rd == d and abs(rc - cos(radians(gap))) < 1e-10
                sides = []
                observed = cos(radians(gap))
                for k, (angle, drift, se), s in zip((i, j), pair, rs):
                    np.testing.assert_allclose(s[:3], (angle, drift, se), atol=1e-8, rtol=1e-8)
                    observed *= max(-3., min(3., drift / se))
                    assert dist.get((name, k)) == s[3]
                    raw, exact = g1 if k == i else g2
                    label, choices = eligible(own, broad, raw)
                    alt, rational = eligible(own, broad, exact, True)
                    diff = set(choices) ^ set(rational)
                    edges = [m for m in own if abs(turn(angles[m][1] - exact)) == 20]
                    tv = 1 - Fraction(len(set(choices) & set(rational)), max(len(choices), len(rational)))
                    assert not diff or edges, 'non-boundary difference'
                    assert sorted(choices) == sorted(map(int, s[4])), 'replacement membership'
                    if label == 'fallback':
                        assert eligible(own, broad, raw + 137) == (label, choices)
                    else:
                        assert not foreign(choices, st)
                    # The reference exports ranges, not donor keys, on this branch.
                    def delta(m):
                        return abs(abs(pool[m][2]) - abs(drift))
                    rank = sorted(broad, key=delta)
                    target = pts[0 if k == i else 1]
                    d0 = numpy_slope(target)
                    assert d0 == s[1]
                    take = np.argsort(abs(abs(binary[broad]) - abs(d0)))[:10]
                    nearest = [broad[ix] for ix in take]
                    assert sorted(pool[m][4] for m in nearest) == sorted(s[5]), 'range multiset'
                    missing = s[3] is None
                    movable = set(nearest) != set(rank[:10])
                    lower = upper = foreign(nearest, st)
                    tied = False
                    spread = 0
                    if len(rank) > 10 and delta(rank[10])-delta(rank[9]) < 1e-9:
                        threshold = exact_slope(target)
                        err = {m: abs(slopes[m] - threshold) for m in broad}
                        cut = sorted(err.values())[9]
                        certain = {m for m in broad if err[m] < cut}
                        at = {m for m in broad if err[m] == cut}
                        assert certain <= set(nearest) <= certain | at
                        tied = len(certain | at) > 10
                        ties += int(tied)
                        left = 10-len(certain)
                        base = sum(meta[m] != st for m in certain)
                        diffrec = sum(meta[m] != st for m in at)
                        lower = Fraction(base+max(0, left-(len(at)-diffrec)), 10)
                        upper = Fraction(base+min(left, diffrec), 10)
                        if tied:
                            spread = max(pool[m][4] for m in at)-min(pool[m][4] for m in at)
                    assert not movable or tied
                    sides.append(dict(rec=st, kind=label, n=len(choices), own=len(own),
                                      edges=len(edges), diff=len(diff), extra=len(set(choices)-set(rational)),
                                      tv=tv, tied=tied, alt=movable, lower=lower, upper=upper, spread=spread,
                                      site_n=len(site), serial=sum(meta[m][1] == st[1] for m in choices),
                                      outside=sum(meta[m][0][:5] != d[:5] for m in choices),
                                      imp_out=sum(meta[m][0][:5] != d[:5] for m in nearest),
                                      other=foreign(choices, st), widened=len(site) < 5,
                                      missing=missing, imp=foreign(nearest, st) if missing else Fraction(0)))
                assert abs(observed - ref.real[ix]) < 1e-7
                out.append((stamp, abs(observed), sides))
    assert len(out) == len(ref.rows)
    return out, ties


rows, ties = scan()
sides = [s for _, _, pair in rows for s in pair]
counts = Counter(s['kind'] for s in sides)
assert counts['fallback'] == ref.any
print('RF-01 tracks, ranges, eligible pool, pairs, sides', sum(map(len, tracks.values())),
      len(dist), len(pool), len(rows), len(sides))
print('within 20, nearest five, unrestricted', *(counts[x] for x in ['within','nearest','fallback']))
print('foreign angular pools, wider than site sides, exact range cut ties',
      sum(bool(s['other']) and s['kind'] != 'fallback' for s in sides),
      sum(s['widened'] for s in sides), ties)
print('replacement memberships and range multisets match, sparse rotation check passed')
print('exact 20 edges, changed sides, added and dropped memberships',
      sum(s['edges'] for s in sides), sum(bool(s['diff']) for s in sides),
      sum(s['extra'] for s in sides), sum(s['diff'] - s['extra'] for s in sides))
print('mean donor total variation vs decimal', f"{float(sum(s['tv'] for s in sides)/len(sides)):.10f}")
affected = [s for s in sides if s['missing'] and s['tied']]
print('missing with exact tied cut, changed under centered slope, largest tied gap (m)',
      len(affected), sum(s['alt'] for s in affected), max((s['spread'] for s in affected), default=0))
if sys.argv[2] == 'check':
    sys.exit()
assert sys.argv[2] == 'mass'

def describe(which, sample):
    sides = [s for _, _, pair in sample for s in pair]
    flagged = [w for _, w, pair in sample if any(s['kind'] == 'fallback' for s in pair)]
    print(which, 'pairs, touched, absolute weight', len(sample), len(flagged),
          f'{fsum(flagged)/fsum(w for _, w, _ in sample):.6%}')
    for field, key in [('other', 'replacement'), ('imp', 'range-only')]:
        chance = sum(s[field] for s in sides)/len(sides)
        print(' ', key, 'other recorder, expected count, share',
              f'{float(chance*len(sample)):.6f}', f'{float(chance):.6%}')
    print('  range-only other recorder envelope, all sides',
          *(f"{float(sum(s[f] for s in sides if s['missing'])/len(sides)):.6%}" for f in ['lower','upper']))
    missing = sum(s['missing'] for s in sides)
    print('  missing range sides, conditional other recorder', missing,
          f"{float(sum(s['imp'] for s in sides)/missing):.6%}" if missing else 'n/a')


print('RF-02 uniform pair and side')
for st in sorted({s['rec'] for s in sides if s['kind'] == 'fallback'}):
    group = [s for s in sides if s['rec'] == st and s['kind'] == 'fallback']
    print('fallback', *st, 'sides, own min-max, mean foreign', len(group),
          min(s['own'] for s in group), max(s['own'] for s in group),
          f"{float(sum(s['other'] for s in group)/len(group)):.6%}")
runs = {}
last, start = -1, None
for t in sorted(set(r[0] for r in rows)):
    if t > last+1:
        start = t
    runs[t], last = start, t
load = Counter()
for t, weight, _ in rows:
    load[runs[t]] += weight
heavy = max(load, key=load.get)
omit = [runs[t] == heavy for t, _, _ in rows]
assert np.array_equal(omit, ref.unit == np.bincount(ref.unit, abs(ref.real)).argmax())
print('outside-site replacement, range-only sides with possible outside use',
      sum(s['outside'] > 0 for s in sides), sum(s['missing'] and s['imp_out'] > 0 for s in sides))
for stamp, weight, pair in rows:
    if any(s['widened'] for s in pair):
        assert all(s['widened'] and s['kind'] == 'fallback' for s in pair)
        print('eligible local, same AMAR label, outside deployment candidates',
              pair[0]['site_n'], pair[0]['serial'], pair[0]['outside'])
        print('widened pair', *pair[0]['rec'], date.fromordinal(stamp),
              'sides missing, pool, weight', sum(s['missing'] for s in pair), pair[0]['n'],
              f'{weight/fsum(x[1] for x in rows):.6%}')
describe('all', rows)
describe('omit heaviest', [r for r, drop in zip(rows, omit) if not drop])
