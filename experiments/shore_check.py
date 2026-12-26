"""Independent #3007 primary replay and stress tests on the #2986 minute tables."""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from encounter_check import draws, interval, widen

# Compass values transcribed from the specification in #3007 at 1ae8e09d60c.
NORTH = dict(zip(
    "HAT2017-509 HAT2018-381 HAT2018-501 HAT2019-378 VAC2018-510 VAC2019-510 JAX2017-504 JAX2018-494 JAX2018-511 JAX2020-495 WIL2017-511 WIL2018-504 WIL2019-532".split(),
    [-177.8, 6.4, -128.8, -176.7, -148.8, 138., 134.2, -148.6, -56.1,
     25., -105.4, 26.3, 62.3], strict=True))


def tracks(root):
    manifest = hashlib.sha256()

    def rows(key):
        path = root / key
        manifest.update(hashlib.sha256(path.read_bytes()).digest())
        with (gzip.open if key.endswith('.gz') else open)(path, 'rt') as stream:
            yield from csv.DictReader(stream)

    days = {(x['recorder'], x['day']): x['kind'] for x in rows('days.csv')}
    data, status = [], Counter()
    for dep, angle in NORTH.items():
        fit = {r['recording']: r['fit'] for r in rows(f'recordings/{dep}.csv.gz')}
        observations = defaultdict(dict)
        for r in rows(f'minutes/{dep}.csv.gz'):
            key = (r['recording'], r['whale'])
            p = observations[key]
            if r['bearing']:
                minute = int(r['minute'])
                assert minute not in p
                p[minute] = float(r['bearing'])
        for (rec, whale), p in observations.items():
            kind, quality = days.get((dep, rec[:8])), fit.get(rec)
            if kind == 'other':
                status['other'] += 1
            elif quality and float(quality) < 70:
                status['low fit'] += 1
            elif len(p) < 4:
                status['short'] += 1
            else:
                status['kept'] += 1
                status['missing fit kept'] += int(not quality)
                status['missing kind kept'] += int(not kind)
                t = np.array(sorted(p))
                y = np.unwrap([p[q] for q in t], period=360.)
                slope = np.linalg.lstsq(np.column_stack((t-t.mean(), np.ones(len(t)))),
                                        y-y.mean(), rcond=None)[0][0]
                start = datetime.strptime(rec[:15], '%Y%m%dT%H%M%S')
                sec = int((start-datetime(2018, 1, 1)).total_seconds())
                data.append((dep[:3], sec, dep, rec, np.median(y)-angle, slope, p))
    print('Input fingerprint:', manifest.hexdigest())
    print('Track filters:', dict(status))
    return sorted(data, key=lambda x: x[:2])


class Pairs:
    def __init__(self, records):
        site, seconds, deployment, name, bearing, drift, self.minutes = zip(*records)
        self.dep = np.array(deployment)
        site, seconds = np.array(site), np.array(seconds)
        ids = list(zip(site, name))
        counts = Counter(ids)
        strength = np.array(drift)/np.sqrt([counts[r] for r in ids])
        start = np.r_[True, (site[1:] != site[:-1]) | (np.diff(seconds//86400) > 2)]
        self.unit = np.cumsum(start)-1
        self.n = int(start.sum())
        print('Tracks by site:', dict(Counter(site.tolist())), 'recordings', len(counts),
              'site-days', len(set(zip(site, seconds//86400))), 'encounters', self.n)
        left, right = np.triu_indices(len(records), 1)
        ok = site[left] == site[right]
        i, j = left[ok], right[ok]
        self.i, self.j = i, j
        # Work with unordered pairs and restore both endpoints only for the bootstrap.
        b = np.deg2rad(bearing)
        self.prod = strength[i]*strength[j]*np.cos(b[i]-b[j])
        self.hat = site[i] == 'HAT'
        label = np.array([d if d == 'HAT2018-381' else d[:7] for d in deployment])
        h = seconds/3600
        gap = h[j]-h[i]
        self.other = (label[i] != label[j]) & (gap > 720)
        self.hour = np.abs((12-gap) % 24-12) <= 1
        self.near = (self.unit[i] == self.unit[j]) & (gap > .05) & (gap <= 1.6)
        self.together = np.array(name)[i] == np.array(name)[j]
        delta = seconds[j]-seconds[i]
        self.literal = (self.dep[i] != self.dep[j]) & (delta >= 30*86400)
        self.clock = np.minimum(delta % 86400, (-delta) % 86400) <= 3600
        print('Other deployment vs code label, >30 days:',
              np.count_nonzero((self.dep[i] != self.dep[j]) & (gap > 720) & ~self.other),
              'exact 30 days across deployments:',
              np.count_nonzero((self.dep[i] != self.dep[j]) & (delta == 30*86400)))

    def blocks(self, mask):
        i, j = self.unit[self.i[mask]], self.unit[self.j[mask]]
        pos = i*self.n+j
        x = self.prod[mask]
        out = []
        for weight in (x, abs(x)):
            a = np.bincount(pos, weights=weight, minlength=self.n**2).reshape(self.n, self.n)
            out.append(a+a.T)
        return tuple(out)

    def simultaneous(self):
        valid = np.zeros(len(self.i), bool)
        for q in np.flatnonzero(self.together):
            a, b = self.minutes[self.i[q]], self.minutes[self.j[q]]
            valid[q] = any(abs((a[t]-b[t]+180) % 360-180) >= 12 for t in a.keys() & b.keys())
        return valid


class Estimate:
    def __init__(self, blocks):
        self.num, self.den = blocks
        mass = self.den.sum(axis=1)
        self.active = mass > 0
        self.eff = mass.sum()**2/(mass @ mass)
        self.point = self.num.sum()/mass.sum()
        self.factor = widen(mass[self.active])

    def sample(self, k):
        def total(x):
            if np.count_nonzero(x) == np.count_nonzero(x.diagonal()):
                return k @ np.diag(x)
            return ((k @ x)*k).sum(axis=1)
        d = total(self.den)
        if np.any(d == 0):
            print('Draws without support:', np.count_nonzero(d == 0))
        return np.divide(total(self.num), d, out=np.full(len(k), np.nan), where=d > 0)


def fmt(values):
    return ' '.join(f'{x:+.6f}' for x in values)


def compare(p, stress):
    simultaneous = p.simultaneous() if stress else None
    for name, region, time in [('A', np.ones_like(p.hat), p.hour), ('B', p.hat, True)]:
        chosen = p.other & region & time
        cross = Estimate(p.blocks(chosen))
        z = cross.sample(draws(cross.active))
        val, lo, hi = interval(cross.point, z, cross.factor)
        control = p.near & region
        ctrl = p.prod[control].sum()/abs(p.prod[control]).sum()
        print(name, 'pairs', chosen.sum(), 'encounters', cross.active.sum(),
              f'effective {cross.eff:.2f} widening {cross.factor:.5f}', fmt((val, lo, hi)),
              'near pairs', control.sum(), f'near {ctrl:.6f}')
        if not stress:
            literal = region & p.literal & (p.clock if name == 'A' else True)
            print('Literal mask: -', (chosen & ~literal).sum(), '+', (literal & ~chosen).sum(),
                  'score', fmt([p.prod[literal].sum()/abs(p.prod[literal]).sum()]))
            if np.any(literal != chosen):
                alt = Estimate(p.blocks(literal))
                print('Literal widened', fmt(interval(alt.point, alt.sample(draws(alt.active)), alt.factor)))
            print('Verdict:', 'usual' if lo > 0 else 'not main' if hi < min(.125, ctrl/2) else 'undecided')
            continue
        print('Strict threshold and minimum benchmark', fmt((hi, 2*hi)),
              'half control', fmt([ctrl/2]), '97.5%', fmt(interval(val, z, cross.factor, .0125)))
        for tag, mask in [('near', control), ('overlap', simultaneous & region)]:
            ref = Estimate(p.blocks(mask))
            k = draws(cross.active | ref.active)
            r, t = ref.sample(k), cross.sample(k)
            supported = np.isfinite(r+t)
            print(tag, 'pairs', mask.sum(), 'encounters', ref.active.sum(), f'effective {ref.eff:.2f}',
                  'joint valid', supported.sum(), 'reference', fmt(interval(ref.point, r[supported], ref.factor)),
                  'half minus cross', fmt(interval(ref.point/2-val, (r/2-t)[supported], max(ref.factor, cross.factor))))
        if name == 'B':
            for d in sorted(set(p.dep[p.i[chosen]]).union(p.dep[p.j[chosen]])):
                keep = chosen & (p.dep[p.i] != d) & (p.dep[p.j] != d)
                sub = Estimate(p.blocks(keep))
                print('Omit', d, keep.sum(), sub.active.sum(),
                      fmt(interval(sub.point, sub.sample(draws(sub.active)), sub.factor)))


if __name__ == '__main__':
    assert sys.argv[2] in ('replay', 'stress')
    compare(Pairs(tracks(Path(sys.argv[1]))), sys.argv[2] == 'stress')
