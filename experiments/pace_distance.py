"""R49 table reconstruction. Only CSV inputs and NumPy, no original analysis imports."""
import csv
import gzip
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations_with_replacement, product
from math import factorial, prod
from pathlib import Path

import numpy as np

PINS = {
    'deep-gulf/development-trains.csv.gz': '6d14ae7c0cca9fe2b5c9255fb3de4e67e6c99098e30d010a896172157bc3b9b6',
    'deep-gulf/trains.csv.gz': 'e07eb0620f5c504093c70dda39ebdbf066cedd7f76078bb0c5c232b2c4f11e5b',
    'gulf-pace/pairs-canyon2018.csv': '872bb6c94001e8f65a32d64d81aa6a4b859f9a1f6183baf1c64452bea1cd0921',
    'gulf-pace/pairs-rest2018.csv': '96dfd36c9b7c7f498880566ca9758f01f8e9f44b3aa8f0c62b545aeafcb565cc',
    'gulf-pace/whales-canyon2018.csv': '3c46e4af07df3cdbeff994027fdf05492800de7cb5288c2a983812d0393d3638',
    'gulf-pace/whales-rest2018.csv': 'ddad1daa2a46f96fa89ec82e7446cb4a472c53411f21ab72451ad1a12891658d',
    'ten-km/couples.csv': '14b974683623a1051c5f3b380091452921622b4e51867423a2224cec270ec828'
}
SITES = ('canyon2018', 'rest2018')


def rows(name):
    p = Path(sys.argv[1])/name
    assert hashlib.sha256(p.read_bytes()).hexdigest() == PINS[name]
    with (gzip.open if name.endswith('.gz') else open)(p, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def load():
    best = {}
    for part in ('trains', 'development-trains'):
        for r in rows('deep-gulf/'+part+'.csv.gz'):
            if r['recorder'] != 'dep01_s6':
                continue
            f, n, pace = r['file'], int(r['clicks']), float(r['pace'])
            if n < 25 or not .35 < pace < 1.4 or float(r['jitter']) > .045:
                continue
            if f in best and best[f][3] >= n:
                continue
            start = datetime.strptime(f[:15], '%Y%m%d_%H%M%S').replace(tzinfo=timezone.utc)
            best[f] = start.timestamp()+float(r['start']), np.log(pace), f, n
    ts, x, files, _ = zip(*sorted(best.values()))
    data = []
    for site in SITES:
        for r in rows('gulf-pace/whales-'+site+'.csv'):
            gap = float(r['interval'])
            if .35 < gap < 1.4:
                data.append((float(r['first']), float(r['last']), np.log(gap), (site, int(r['whale']))))
    start, end, y, names = zip(*sorted(data))
    assert len(names) == len(set(names))
    by_name = dict(zip(names, range(len(names))))
    together = []
    for site in SITES:
        for r in rows('gulf-pace/pairs-'+site+'.csv'):
            a, b = [(site, int(r[k])) for k in ('whale', 'other')]
            if a in by_name and b in by_name:
                together.append((by_name[a], by_name[b]))
    excluded = {(r['file'], (r['table'], int(r['whale']))) for r in rows('ten-km/couples.csv')
                if r['one'] == '1'}
    x, y = np.asarray(x), np.asarray(y)
    return ts, start, end, x-x.mean(), y-y.mean(), files, names, together, excluded


def between(ts, start, end, files, names, excluded, seconds):
    edges = []
    for j, (left, right) in enumerate(zip(start, end)):
        for i in range(bisect_right(ts, left-seconds), bisect_left(ts, right+seconds)):
            if (files[i], names[j]) not in excluded:
                edges.append((i, j))
    return sorted(edges)


def local(start, end, seconds):
    order = sorted(range(len(start)), key=start.__getitem__)
    times = [start[i] for i in order]
    for k, i in enumerate(order):
        for j in order[k+1:bisect_left(times, end[i]+seconds)]:
            assert end[j] > start[i]-seconds
            yield min(i, j), max(i, j)


class Table:
    def __init__(self, edges, x, y, left, right):
        self.i, self.j = np.asarray(edges, dtype=int).T
        self.days = np.array(left, dtype=int)[self.i]//86400
        self.enddays = np.array(right, dtype=int)[self.j]//86400
        self.x, self.y = x[self.i], y[self.j]

    def terms(self, use, sym=False):
        i, j = self.i[use], self.j[use]
        u, v = self.x[use], self.y[use]
        # Contributions to product, two energies and weight.
        if sym:
            degree = np.bincount(np.r_[i, j])
            w = (degree[i]*degree[j]).astype(float)**(-.5)
            a = b = (u*u+v*v)/2
        else:
            w = (np.bincount(i)[i]*np.bincount(j)[j]).astype(float)**(-.5)
            a, b = u*u, v*v
        return np.stack((w*u*v, w*a, w*b, w), axis=1)

    def totals(self, runs, sym=False, common=None):
        active = np.ones(len(self.i), bool) if common is None else (
            (self.days == self.enddays) & np.isin(self.days, sorted(common)))
        terms = self.terms(active, sym)
        bucket = np.array([runs.get(d, -1) for d in self.days[active]])
        return np.stack([terms[bucket == k].sum(axis=0) for k in range(max(runs.values())+1)])

    def normcheck(self, days):
        terms = self.terms(np.ones(len(self.i), bool))
        w = np.sqrt(terms[:, 3]*np.isin(self.days, list(days)))
        u, v = w*self.x, w*self.y
        return 1-.5*np.linalg.norm(u/np.linalg.norm(u)-v/np.linalg.norm(v))**2


def group(dates):
    key = {}
    prev, k = -99999, -1
    for d in sorted(set(dates)):
        k += int(d-prev > 2)
        key[d] = k
        prev = d
    return key


def score(stats, draws):
    # stats[run, comparison, contribution] and draws[replicate, run]
    values = np.tensordot(draws, stats, axes=1)
    a, b, c = [values[..., i] for i in range(3)]
    with np.errstate(invalid='ignore', divide='ignore'):
        s = a/np.sqrt(b*c)
    return np.c_[s, s[:, 0]-s[:, 1:].mean(axis=1)]


def boot(n):
    counts = [np.bincount(v, minlength=n) for v in combinations_with_replacement(range(n), n)]
    mass = [factorial(n)//prod(factorial(x) for x in c) for c in counts]
    assert sum(mass) == n**n
    if n < 6:
        exact = Counter(tuple(np.bincount(v, minlength=n)) for v in product(range(n), repeat=n))
        assert exact == dict(zip(map(tuple, counts), mass))
    return np.stack(counts), np.array(mass)


def line(v):
    return ' '.join(f'{value:+.6f}' for value in v)

def assess(tables, hour):
    runs = group(tables[0].days)
    n = max(runs.values())+1
    stats = np.stack([t.totals(runs) for t in tables], axis=1)
    single = np.ones((1, n))
    drop = 1-np.eye(n)
    observed = score(stats, single)[0]
    ref = [t.normcheck(runs) for t in tables]
    np.testing.assert_allclose(ref, observed[:-1], atol=1e-12, rtol=0)
    counts = (len(tables[0].i), len(set(tables[0].i)), len(set(tables[0].j)), len(runs), n)
    print('PD-01 pairs S6 array days runs', *counts)
    if hour:
        assert counts == (2678, 331, 1183, 47, 9)
        assert abs(observed[0]-.164) < .0005
    else:
        assert (counts[0], counts[3], counts[4]) == (413, 34, 7)
    print('PD-02 observed', line(observed))
    weights = stats[:, 0, 3]/stats[:, 0, 3].sum()
    print('weight share per run', line(weights))
    print('effective runs %.5f, max run %d' % (1/(weights @ weights), 1+weights.argmax()))
    deleted = score(stats, drop)[:, -1]
    print('drop one', line(deleted))
    rng = np.random.default_rng(1)
    sim = rng.integers(n, size=(2000, n))
    approx = score(stats, np.array([np.bincount(d, minlength=n) for d in sim]))
    print('seed1 undefined', int((~np.isfinite(approx[:, -1])).sum()))
    ci = np.nanpercentile(approx, [2.5, 97.5], axis=0)
    print('seed1 lower', line(ci[0]), 'upper', line(ci[1]))
    target = ([.16, .48, .51, -.33, -.38, -.29, -.52, -.23] if hour
              else [.20, .54, -.34, -.47, -.20, -.53, -.15])
    checks = [*observed, min(deleted), max(deleted), *ci[:, -1]]
    print('rounded targets match', bool(np.all(np.abs(np.array(checks)-target) <= .005)))
    draws, mass = boot(n)
    val = score(stats, draws)[:, -1]
    good = np.isfinite(val)
    order = np.flatnonzero(good)[np.argsort(val[good])]
    cum = np.cumsum(mass[order])
    quant = val[order[np.searchsorted(cum, cum[-1]*np.array([.025, .975]))]]
    print('all multiplicities', len(draws), 'ordered', mass.sum(), 'undefined', mass[~good].sum(),
          'finite central 95%', line(quant), 'nonnegative mass %.8f' % (mass[good & (val >= 0)].sum()/cum[-1]))
    if hour:
        print('PD-03 symmetric local, original day and cross', line(score(np.stack(
            [t.totals(runs, j > 0) for j, t in enumerate(tables)], axis=1), single)[0]))
        common = set.intersection(*[set(t.days[t.days == t.enddays]) for t in tables])
        matched = np.stack([t.totals(runs, j > 0, common) for j, t in enumerate(tables)], axis=1)
        by_run = score(matched, np.eye(n))
        ok = np.isfinite(by_run[:, -1])
        print('common days', len(common), 'finite runs', ok.sum(), 'run numbers',
              ','.join(map(str, 1+np.flatnonzero(ok))))
        print('contrasts by run', line(by_run[:, -1]))
        if ok.sum() >= 5:
            effect = by_run[ok, -1]
            print('equal run', line(by_run[ok].mean(axis=0)))
            print('equal run after deleting each', line((effect.sum()-effect)/(len(effect)-1)))
        else:
            print('common day support stop')


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be active')
    ts, start, end, x, y, files, names, together, excluded = load()
    for s in (3600, 30):
        cross = between(ts, start, end, files, names, excluded, s)
        tables = [Table(cross, x, y, ts, start)]
        if s == 3600:
            tables += [Table(list(local(ts, ts, 3660)), x, x, ts, ts),
                       Table(list(local(start, end, 3600)), y, y, start, start)]
        else:
            tables.append(Table(together, y, y, start, start))
        print('window seconds', s)
        assess(tables, s == 3600)
    for k in range(1, 6):
        boot(k)
    print('PD-04 normalized distances match, ordered toy draws n=1..5 match, total masses checked')


if __name__ == '__main__':
    main()
