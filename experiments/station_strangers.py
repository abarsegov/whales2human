"""Exact instrument audit for test 2 of #3410. No water draws.
Track reader, slopes and overlap construction adapted from our jordan_current.py at 7bf2f8b16c2.
"""
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
import gzip
import hashlib
from math import fsum
from pathlib import Path
import sys
from types import ModuleType

import numpy as np

TRACKS = {
    "inner": "43da6c1774b821b1cb6fa86f69531dfb85f053c60ff5d7c90a94ec5156e5d221",
    "course": "d68fa9327ff58471a70b4d43bb29fe94779dd5e9728674c5c5dc05199041cb7a",
    "again": "3e1404676c9a92e0b842f346b5a0be5c0c317e63e65caceb3f26dc8c67cfa065",
    "third": "23c94a1c56c89dac2f16a80880d654e05a21346332d7f1a9d69092135db6e289",
}


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input changed: {path}")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def line(points, first, last):
    t, y = np.array([(t, y) for t, y in points if first <= t <= last]).T
    if len(t) < 4:
        return None
    x = (t - t.mean()) / 60
    ss = np.sum(x**2)
    slope = np.sum(x * (y - y.mean())) / ss
    s2 = np.sum((y - y.mean() - slope*x)**2) / (len(t)-2)
    return y.mean(), slope, np.sqrt(2 * max(s2, .0025) / ss)


def tracks(root):
    records = {}
    for source, digest in TRACKS.items():
        tracks = defaultdict(lambda: defaultdict(list))
        for r in checked(root / "aeon" / (source + "-tracks.csv.gz"), digest):
            name, d = r["recording"], r["station_day"]
            if int(r["tilt"]) == 0 and d[:5] in ("aeon2", "aeon3", "aeon4", "aeon5"):
                tracks[name, d][int(r["whale"])].append((float(r["second"]), float(r["bearing"])))
        records.update(tracks)
    return records


def sensor(key):
    name, d = key
    return d[:-8] + '/' + name.split('.')[0]


def day(d):
    return date(int(d[-8:-4]), int(d[-4:-2]), int(d[-2:])).toordinal()


def raw(records):
    pool = []
    lookup = defaultdict(list)
    for key, whales in records.items():
        d = key[1]
        for w in whales.values():
            if len(w) >= 4:
                g = fsum(t[1] for t in w)/len(w)
                lookup[d[:-8]].append((len(pool), day(d), g))
                pool.append((sensor(key), g))
    rows = []
    for key, tracks in records.items():
        d = key[1]
        time = day(d)
        for i, (u, a) in enumerate(tracks.items()):
            assert all(x[0] < y[0] for x, y in zip(a, a[1:]))
            for v, b in list(tracks.items())[:i]:
                first, last = max(a[0][0], b[0][0]), min(a[-1][0], b[-1][0])
                if last - first < 120:
                    continue
                p, q = line(a, first, last), line(b, first, last)
                if p and q:
                    gap = (p[0] - q[0] + 180) % 360 - 180
                    if abs(gap) >= 12:
                        near = [[i for i, stamp, g in lookup[d[:-8]]
                                 if abs(stamp-time) >= 3 and abs((g-h+180)%360-180) < 20]
                                for h in (p[0], q[0])]
                        rows.append((key, p, q, near))
    return pool, rows


def reconcile(root, pool, rows):
    sys.modules['lander'] = ModuleType('lander')  # no audio decoding
    sys.path.insert(0, str(root/'gulf-water'))
    import carry
    source = carry.Pairs(carry.INSIDE)
    assert len(source.rows) == len(rows) == 472
    np.testing.assert_allclose([r[-1] for r in pool], source.pool[:, 0], atol=1e-9, rtol=0)
    for (key, p, q, near), (ref, _, a, b, groups) in zip(rows, source.rows):
        assert key == ref and near == [list(g) for g in groups]
        np.testing.assert_allclose([p, q], [a, b], atol=1e-9, rtol=0)
    print('verified pool, pair rows, side lists, donor edges', len(pool), len(rows), 2*len(rows),
          sum(len(g) for *_, sides in rows for g in sides))
    print('prefix/instrument  pool_tracks  target_pairs')
    for token, n in sorted(Counter(x[0] for x in pool).items()):
        print(token, n, sum(sensor(key)==token for key, *_ in rows))
    return source


def census(pool, rows, source):
    by_target = defaultdict(Counter)
    routes = Counter()
    all_terms, available, restricted = [], [], []
    for key, p, q, sides in rows:
        token = sensor(key)
        s = by_target[token]
        s['pairs'] += 1
        term = np.cos(np.radians(p[0]-q[0])) * np.clip(p[1]/p[2], -3, 3) * np.clip(q[1]/q[2], -3, 3)
        all_terms.append(term)
        active = [g for g in sides if g]
        s['used_sides'] += len(active)
        if not active:
            continue
        available.append(term)
        s['used'] += 1
        x = Fraction()
        for g in active:
            n = Counter(pool[i][0] for i in g)
            s['clean_sides'] += int(n[token] > 0)
            s['mixed_sides'] += int(n[token] < len(g))
            for other, size in n.items():
                if other != token:
                    w = Fraction(size, len(active)*len(g))
                    x += w
                    routes[token, other] += w
                    s['edges'] += size
        s['exposed'] += int(x > 0)
        s['mass'] += x
        if x < 1:
            s['retained'] += 1
            restricted.append(term)
            # Every surviving (side,index) atom can only gain probability.
            # Thus total variation equals the removed mass on a surviving pair.
            s['tv'] += x
    total = sum(by_target.values(), Counter())
    print('target, pairs, usable, exposed, retained, original sides, sides with cross donor, strict sides, cross edges, expected cross draws, rate')
    for token, s in sorted(by_target.items())+[('total', total)]:
        print(token, *(s[k] for k in 'pairs used exposed retained used_sides mixed_sides clean_sides edges'.split()),
              '%.10f' % float(s['mass']), '%.10f' % (s['mass']/s['used']) if s['used'] else '-')
    print('target <- donor, expected count')
    for (token, donor), prob in sorted(routes.items()):
        print(token, '<-', donor, '%.10f' % float(prob))
    print('missing sides before and after', *(2*len(rows)-total[k] for k in ('used_sides','clean_sides')))
    print('missing pairs before and after', len(rows)-len(available), len(rows)-len(restricted))
    print('mean TV on surviving pairs %.10f' % (total['tv']/len(restricted)))
    print('exceeds 1 percent', total['mass']/len(available) > Fraction(1,100))
    assert sum(routes.values()) == total['mass']
    def likeness(v):
        return fsum(v)/fsum(map(abs,v))
    assert abs(likeness(all_terms)-source.likeness) < 1e-10
    print('observed reference all, usable, restricted', *('%.10f' % likeness(v)
          for v in (all_terms, available, restricted)))


def main():
    root = Path(sys.argv[1]).resolve()
    pool, rows = raw(tracks(root))
    source = reconcile(root, pool, rows)
    if sys.argv[2] == 'mass':
        census(pool, rows, source)
    else:
        assert sys.argv[2] == 'pool'


if __name__ == '__main__':
    main()
