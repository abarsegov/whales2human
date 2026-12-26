"""TE-01–04. Expected clipped drift agreements for several yaw processes."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.special import ndtr


def fit(t, bearing):
    rate = t @ bearing / (t @ t)
    residual = bearing - bearing.mean() - rate * t
    error = np.sqrt(2 * max(.05**2, residual @ residual / (len(t)-2)) / (t @ t))
    return rate, error


def catalogue(root):
    with (root / 'days.csv').open() as handle:
        drop = {(r['recorder'], r['day']) for r in csv.DictReader(handle) if r['kind'] == 'other'}
    pairs = []
    unit = -1
    for station in ['2022', '2023', '2024']:
        tracks = defaultdict(lambda: defaultdict(dict))
        with gzip.open(root / 'minutes' / (station + '.csv.gz'), 'rt') as handle:
            for r in csv.DictReader(handle):
                rec = r['recording']
                if (station, rec[:8]) in drop:
                    continue
                item = tracks[rec][r['whale']]
                minute = int(r['minute'])
                assert minute not in item
                item[minute] = float(r['bearing'])
        last = None
        for rec, grouped in sorted(tracks.items()):
            now = datetime.strptime(rec, '%Y%m%dT%H%M%SZ')
            unit += last is None or (now-last).total_seconds() > 86400
            last = now
            for a, b in combinations(grouped.values(), 2):
                minutes = sorted(a.keys() & b.keys())
                if len(minutes) < 4:
                    continue
                x, y = [np.unwrap([z[m] for m in minutes], period=360) for z in (a, b)]
                sep = abs((x.mean() - y.mean() + 180) % 360 - 180)
                if 12 <= sep < 90:
                    t = np.array(minutes) - np.mean(minutes)
                    pairs.append(((station, rec), unit, sep, t, *fit(t, x), *fit(t, y)))
    return pairs


def clipped(x):
    return np.clip(x, -3., 3.)


def integral(a, e, b, f, sd):
    """E[clip((a+sd Z)/e) clip((b+sd Z)/f)] by piecewise Gaussian moments."""
    sd = np.broadcast_to(sd, a.shape)
    if not np.all(sd > 0):
        fixed = clipped(a/e) * clipped(b/f)
        k = sd > 0
        if np.any(k):
            fixed[k] = integral(a[k], e[k], b[k], f[k], sd[k])
        return fixed
    cuts = np.sort(np.column_stack(((-3*e-a)/sd, (3*e-a)/sd,
                                    (-3*f-b)/sd, (3*f-b)/sd)), axis=1)
    cdf = ndtr(cuts)
    pdf = np.exp(-cuts**2/2) / np.sqrt(2*np.pi)
    j0 = np.diff(cdf, axis=1)
    j1 = -np.diff(pdf, axis=1)
    j2 = j0 - np.diff(cuts*pdf, axis=1)
    mid = (cuts[:, 1:] + cuts[:, :-1]) / 2

    def line(rate, err):
        val = (rate[:, None] + sd[:, None] * mid) / err[:, None]
        free = abs(val) < 3
        return np.where(free, (rate/err)[:, None], clipped(val)), free * (sd/err)[:, None]

    i, u = line(a, e)
    j, v = line(b, f)
    outside = 9 * (cdf[:, 0] + ndtr(-cuts[:, -1]))
    return outside + (i*j*j0 + (i*v+j*u)*j1 + u*v*j2).sum(axis=1)


class Sample:
    def __init__(self, pairs, width):
        rows = [r for r in pairs if r[2] < width]
        counts = Counter(r[0] for r in rows)
        self.n = np.array([counts[r[0]] for r in rows])
        self.w = self.n**-.5
        self.w /= self.w.sum()
        self.times = [r[3] for r in rows]
        a, self.e, b, self.f = np.array([r[4:] for r in rows]).T
        self.observed = self.w @ (clipped(a/self.e) * clipped(b/self.f))
        self.a, self.b = abs(a), abs(b)
        summary = (len(rows), len(counts), len({r[0][1][:8] for r in rows}), len({r[1] for r in rows}))
        print('cut', width, 'pairs/recordings/days/encounters', *summary, 'observed', round(self.observed, 6))
        assert summary == {90:(354,271,128,50), 45:(267,215,114,46), 30:(180,148,85,34)}[width]
        assert round(self.observed, 2) == {90:.33, 45:.37, 30:.60}[width]
        self.limit = {90:.91, 45:1.13, 30:1.47}[width]

    def expectations(self, sd):
        # Independent signs are half same, half opposing by symmetry.
        same = integral(self.a, self.e, self.b, self.f, sd)
        opposite = integral(self.a, self.e, -self.b, self.f, sd)
        return (same + opposite) / 2, opposite

    def mean(self, sd):
        return self.w @ self.expectations(sd)[0]

    def baseline(self, width):
        means = [self.mean(v) for v in (.10, .20, .40, .60)]
        known = {90:[.32,.99,2.38,3.47], 45:[.34,1.02,2.45,3.59], 30:[.31,1.,2.43,3.59]}
        print('Gaussian .10 .20 .40 .60', *(f'{x:.5f}' for x in means))
        assert np.max(abs(np.subtract(known[width], means))) < .06
        grid = np.linspace(-9, 9, 36001)
        mass = np.exp(-grid**2/2) / np.sqrt(2*np.pi) * (grid[1]-grid[0])
        errors = []
        for v in (.1, .6):
            expected, opposed = self.expectations(v)
            for i in np.linspace(0, len(self.w)-1, 12).astype(int):
                t = v * grid
                x = clipped((self.a[i]+t)/self.e[i])
                pos = mass @ (x*clipped((self.b[i]+t)/self.f[i]))
                neg = mass @ (x*clipped((-self.b[i]+t)/self.f[i]))
                errors.extend([abs(.5*(pos+neg)-expected[i]), abs(neg-opposed[i])])
        print('quadrature max absolute discrepancy', f'{max(errors):.2g}')
        assert max(errors) < .00002
        lo, hi = 0., 1.
        for _ in range(32):
            mid = (lo + hi)/2
            if self.mean(mid) <= self.limit:
                lo = mid
            else:
                hi = mid
        print('widened agreement, inverted rate', self.limit, round(lo, 5))

    def intermittent(self):
        for duty in (1., .25, .1, .05):
            speed = .4 / np.sqrt(duty)
            def sign_average(a, e):
                return (clipped((a + speed)/e) + clipped((-a + speed)/e)) / 2
            score = duty * (self.w @ (sign_average(self.a, self.e) * sign_average(self.b, self.f)))
            assert 0 <= score <= 9*duty + 1e-12
            print('duty speed rms mean inside', duty, round(speed, 5), .4, round(score, 6), score <= self.limit)

    def reversal(self):
        for p in (2, 4, 8, 16, 32):
            w = 2 * np.pi / p
            factor = np.array([abs(t @ np.exp(1j*w*t)) / (w*(t @ t)) for t in self.times])
            assert max(factor) <= 1+1e-10
            factor[factor < 1e-12] = 0.
            kept = self.w @ (factor**2)
            score = self.mean(.6 * factor)
            print('period fitted-rms variance-share mean inside', p, round(.6*np.sqrt(kept), 5),
                  round(kept, 6), round(score, 6), score <= self.limit)

    def opposed(self):
        print('single-pair recordings and weight', (self.n == 1).sum(), round(self.w[self.n == 1].sum(), 5))
        for v in (.20, .30):
            independent, opposed = self.expectations(v)
            for prob in (0., .25, .50, 1.):
                score = self.w @ (independent + prob*(self.n == 1)*(opposed-independent))
                print('rms fraction mean inside', v, prob, round(score, 6), score <= self.limit)


if __name__ == '__main__':
    all_pairs = catalogue(Path(sys.argv[1]))
    for width in (90, 45, 30):
        sample = Sample(all_pairs, width)
        if sys.argv[2] == 'baseline':
            sample.baseline(width)
        else:
            {'duty':sample.intermittent, 'period':sample.reversal, 'between':sample.opposed}[sys.argv[2]]()
