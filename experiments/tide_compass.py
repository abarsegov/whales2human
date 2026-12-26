"""Independent R21 reconstruction from pinned data tables, without parent analysis code."""
from collections import defaultdict
import csv
from datetime import datetime
import gzip
from io import StringIO
from itertools import product
import json
from pathlib import Path
import runpy
import subprocess
import sys

import numpy as np

WATER = '1a11b37679f413b91cfc9364fc41414092f8b02f'
SHIPS = 'b940f6bb5db18d2ce91c4483d81e6c1ca37160df'
PERIOD = np.array([12.4206012, 12.65834751, 12., 23.93447213, 25.81933871])
# label, site, place, number of retained tracks, mean- and top-level coefficients
UNITS = [('504', 'aeon4', 'jordan', 699, .118, .093),
         ('696', 'aeon5-wib', 'wilkinson', 324, -.238, -.148),
         ('929', 'aeon4-job', 'jordan', 530, .190, .157),
         ('507', 'aeon2-ecs', 'second', 573, .034, .027)]
GROUPS = {'Jordan': [0, 2], 'joint': [0, 1, 2, 3]}
EPOCH = datetime(2020, 1, 1)
RAD = np.pi / 180


def blob(repo, rev, name):
    v = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob', rev + ':experiments/' + name])
    return (gzip.decompress(v) if name.endswith('.gz') else v).decode('utf-8-sig')


def rows(repo, rev, name):
    return csv.DictReader(StringIO(blob(repo, rev, name)))


def harmonics(h):
    phase = 2 * np.pi * np.asarray(h)[:, None] / PERIOD
    return np.c_[np.cos(phase), np.sin(phase)]


def tides(table, place, kind):
    data = [r for r in table if r['place'] == place]
    h = [(np.datetime64(r['time']) - np.datetime64('2020-01-01')) / np.timedelta64(1, 'h') for r in data]
    x = np.c_[np.ones(len(h)), harmonics(h)]
    curves = []
    for side in ('east', 'north'):
        y = np.array([float(r[kind + '_' + side]) for r in data])
        ok = np.isfinite(y)
        q, r = np.linalg.qr(x[ok], mode='reduced')
        curves.append(np.linalg.solve(r, q.T @ y[ok])[1:])
    return np.array(curves).T


def trajectory(name, series):
    t, b = np.array(series).T
    start = datetime.strptime(name.split('.')[1][:15], '%Y%m%dT%H%M%S')
    h = ((start - EPOCH).total_seconds() + t.mean()) / 3600
    # Explicit slope/intercept fit. Retain the table's continuous angle convention.
    a = (t - t.mean()) / 60
    design = np.c_[np.ones(len(a)), a]
    theta = np.linalg.lstsq(design, b, rcond=None)[0]
    error = b - design @ theta
    se = np.sqrt(2 * max(np.dot(error, error)/(len(t)-2), .05**2) / (a @ a))
    return h, b.mean(), theta[1], se


def wrap(x):
    return (x + 180) % 360 - 180


def compass(frame, swap, north, b):
    # Split the stored ray into x along first arm and y toward the second.
    # The hydrophone arms need not be exactly perpendicular in the estimated frame.
    def vector(deg):
        return np.stack([np.cos(deg * RAD), np.sin(deg * RAD)], axis=-1)
    x, v = [vector(frame[k]) for k in (('four', 'two') if swap else ('two', 'four'))]
    y = v - np.dot(v, x) * x
    y /= np.linalg.norm(y)
    handedness = np.sign(x[0]*y[1] - y[0]*x[1])
    rays = vector(np.asarray(b))
    return wrap(np.arctan2(rays @ y, rays @ x) / RAD - north), handedness


class Sample:
    def __init__(self, tracks, frame, ship, coeff, flip=False, turn=0.):
        self.h, raw_angle, raw_drift, errors = tracks
        swap = (ship['swapped'] == 'yes') ^ flip
        north = float(ship['north']) + turn
        self.b, self.sign = compass(frame, swap, north, raw_angle)
        arms = [frame[n] for n in (('four', 'two') if swap else ('two', 'four'))]
        rays = np.array([*arms, 0., 90., 180., 270.])
        v, _ = compass(frame, swap, north, rays)
        assert abs(wrap(v[0]+north)) < 1e-8 and abs(wrap(v[1]-v[0])-90) < 1
        np.testing.assert_allclose(wrap(np.diff(v[2:])), 90*self.sign, atol=1e-10)
        self.origin = v[2]
        self.coeff = coeff
        self.flow = harmonics(self.h) @ coeff
        self.right = np.c_[np.cos(self.b * RAD), -np.sin(self.b * RAD)]
        x = (self.right * self.flow).sum(axis=1) * 60 / (1000*RAD)
        drift = raw_drift * self.sign
        mad = 1.4826*np.median(np.abs(drift - np.median(drift)))
        self.w = 1/(errors**2 + mad**2)
        self.y = np.clip(drift, -4*mad, 4*mad)
        z = harmonics(self.h)
        nuisance = np.c_[np.ones(len(x)), self.right, z[:, [0, 5]]]
        sw = np.sqrt(self.w)
        q = np.linalg.qr(nuisance * sw[:, None], mode='reduced')[0]
        residual = x*sw - q @ (q.T @ (x*sw))
        self.influence = sw*residual / (residual @ residual)
        self.beta = self.influence @ self.y
        self.design = np.column_stack((nuisance, x))
        np.testing.assert_allclose(self.influence @ self.design, [0,0,0,0,0,1], atol=1e-10, rtol=0)


def load(repo, verbose):
    frames = json.loads(blob(repo, WATER, 'gulf-water/frames.json'))
    ships = {r['amar']: r for r in rows(repo, SHIPS, 'whale-minutes/gulf/recorders.csv')}
    water = list(rows(repo, WATER, 'gulf-water/currents.csv.gz'))
    raw = defaultdict(lambda: defaultdict(list))
    for r in rows(repo, WATER, 'aeon/built-inside.csv.gz'):
        name = r['recording']
        station = r['station_day'][:-8] + '/' + name.split('.')[0]
        raw[station][(name, r['station_day'], r['whale'])].append((float(r['second']), float(r['bearing'])))
    panels = {'mean': [], 'top': []}
    source = []
    for number, site, place, n, want, want_top in UNITS:
        key = site + '/AMAR' + number
        tracks = np.array([trajectory(k[0], pts) for k, pts in raw[key].items() if len(pts) >= 4]).T
        assert tracks.shape == (4, n), (key, tracks.shape)
        ship, frame = ships['AMAR' + number], frames[key]
        assert int(ship['corner']) == 3
        for kind, target in [('mean', want), ('top', want_top)]:
            args = tracks, frame, ship, tides(water, place, kind)
            if kind == 'mean':
                source.append(args)
            panel = Sample(*args)
            panels[kind].append(panel)
            assert abs(panel.beta - target) < .00051, (number, kind, panel.beta, target)
        if verbose:
            print(number, 'N sign zero mean top', n, int(panel.sign), f'{panel.origin:+.3f}',
                  *(f'{p[-1].beta:+.7f}' for p in panels.values()))
    if verbose:
        for j in GROUPS['Jordan']:
            a = source[j]
            print(UNITS[j][0], 'wrong arm order at fixed north', f'{Sample(*a, flip=True).beta:+.7f}')
        for offsets in product((-1, 1), repeat=2):
            shifted = [Sample(*source[j], turn=u*float(source[j][2]['north_error'])).beta
                       for j, u in zip(GROUPS['Jordan'], offsets)]
            print('north signs', *offsets, '504 929', *(f'{v:+.7f}' for v in shifted))
    return panels


def labels(p, days, origin=0):
    day = np.floor(p.h/24).astype(int)
    if days == 'runs':
        v, ix = np.unique(day, return_inverse=True)
        return np.cumsum(np.r_[0, np.diff(v) > 1])[ix]
    return (day-origin)//days


def statistics(p, index, clusters):
    # Per-block sufficient statistics with original spreads, weights and clipping.
    w = p.design * p.w[:, None]
    moments = w[:, :, None] * np.c_[p.design, p.y][:, None, :]
    sums = np.zeros((len(clusters), 6, 7))
    np.add.at(sums, np.searchsorted(clusters, index), moments)
    return sums.reshape(len(clusters), -1)


def draws(rng, n, reps):
    pick = rng.integers(n, size=(reps, n))
    counts = np.zeros((reps, n))
    np.add.at(counts, (np.arange(reps)[:, None], pick), 1.)
    return counts


def estimate(sums, counts):
    tabs = (counts @ sums).reshape(-1, 6, 7)
    a, b = tabs[:, :, :6], tabs[:, :, 6:]
    ok = np.linalg.matrix_rank(a) == 6
    ans = np.full(len(ok), np.nan)
    ans[ok] = np.linalg.solve(a[ok], b[ok])[:, -1, 0]
    return ans


def combine(parts, days=7, reps=2000, seed=0, origin=0, joint=False):
    rng = np.random.default_rng(seed)
    keys = [labels(p, days, origin) for p in parts]
    if joint:
        clusters = np.unique(np.concatenate(keys))
        counts = draws(rng, len(clusters), reps)
    realized, totals = [], []
    for p, k in zip(parts, keys):
        if not joint:
            clusters = np.unique(k)
            counts = draws(rng, len(clusters), reps)
        sufficient = statistics(p, k, clusters)
        np.testing.assert_allclose(estimate(sufficient, np.ones((1, len(clusters)))), [p.beta], atol=1e-9, rtol=0)
        realized.append(estimate(sufficient, counts))
        totals.append(len(clusters))
    x = np.column_stack(realized)
    ok = np.isfinite(x).all(axis=1)
    x = x[ok]
    weight = x.std(axis=0) ** -2
    return x, weight / weight.sum(), int((~ok).sum()), totals


def result(parts, x, weight):
    return np.r_[np.dot(weight, [p.beta for p in parts]), np.percentile(x @ weight, [2.5, 97.5])]


def fmt(arr):
    return ' '.join(f'{v:+.6f}' for v in arr)


TARGETS = {('mean', 'Jordan'): (.144, .010, .256), ('mean', 'joint'): (.064, -.016, .127),
           ('top', 'Jordan'): (.117, .007, .213), ('top', 'joint'): (.051, -.011, .107)}


def uncertainty(panels):
    fixed = {}
    for (kind, name), target in TARGETS.items():
        parts = [panels[kind][j] for j in GROUPS[name]]
        x, w, missing, sizes = combine(parts)
        v = result(parts, x, w)
        print('replay', name, kind, fmt(v), 'weights', fmt(w), 'weeks', *sizes, 'skipped', missing)
        assert not missing and max(abs(v - target)) < .00051, (kind, name, v)
        if kind == 'mean':
            fixed[name] = w
    for name, group in GROUPS.items():
        parts = [panels['mean'][j] for j in group]
        original = fixed[name]
        for days in (1, 'runs', 7, 14, 28, 'common-week'):
            same = days == 'common-week'
            x, new, missing, sizes = combine(parts, 7 if same else days, 10000, 3410, joint=same)
            print(name, days, 'units', *sizes, 'skipped', missing,
                  'fixed', fmt(result(parts, x, original)), 'new', fmt(result(parts, x, new)))
        for shift in range(1, 7):
            x, new, missing, _ = combine(parts, 7, 4000, 3410, origin=shift)
            print(name, 'week origin', shift, 'skipped', missing, 'fixed', fmt(result(parts, x, original)),
                  'new', fmt(result(parts, x, new)))
        deleted = []
        for j, p in enumerate(parts):
            k = labels(p, 28)
            v = np.unique(k)
            others = 1 - np.eye(len(v))
            beta = estimate(statistics(p, k, v), others)
            assert np.isfinite(beta).all()
            vec = original @ np.array([s.beta for s in parts]) + original[j] * (beta - p.beta)
            deleted.extend(vec)
        print(name, 'drop one recorder-month block, n min max', len(deleted), fmt([min(deleted), max(deleted)]))


def horizontal(b, altitude, lean):
    # Independent inverse tilt in the vertical plane defined by the tilt direction.
    mag = np.linalg.norm(lean, axis=1)
    unit = lean / np.where(mag[:, None] > 0, mag[:, None], 1.)
    ray = np.column_stack((np.sin(b*RAD), np.cos(b*RAD))) * np.cos(altitude*RAD)
    change = (ray * unit).sum(axis=1)*(np.cos(mag*RAD)-1) - np.sin(altitude*RAD)*np.sin(mag*RAD)
    moved = ray + change[:, None]*unit
    return wrap(np.arctan2(moved[:, 0], moved[:, 1])/RAD - b)


def lean(samples):
    module = runpy.run_path(str(Path(__file__).with_name('tc_tilt.py')))
    module['selftest']()
    apparent = module['apparent']
    parts = [samples[i] for i in GROUPS['Jordan']]
    _, weight, _, _ = combine(parts)
    b = np.concatenate([p.b for p in parts])
    proj = np.concatenate([p.influence*w for p, w in zip(parts, weight)])
    right = np.column_stack((np.cos(b*RAD), -np.sin(b*RAD)))

    def tilt(lag, minute):
        return np.vstack([harmonics(p.h - lag + minute/60) @ p.coeff for p in parts])*10

    now = tilt(0, 0)
    print('midpoint lean degrees median max', fmt(np.percentile(np.linalg.norm(now, axis=1), [50, 100])))
    for alt in [0, 5, 10, 20]:
        np.testing.assert_allclose(apparent(b, alt, now), horizontal(b, alt, now), atol=1e-10, rtol=0)
        def linear(z):
            return -np.tan(alt*RAD) * np.sum(z * right, axis=1)
        np.testing.assert_allclose(apparent(b, alt, now*1e-5), linear(now*1e-5), atol=1e-10, rtol=0)
        simple = []
        envelope, worst = [], []
        for lag in np.arange(25)*.5:
            minus, plus = tilt(lag, -1), tilt(lag, 1)
            delta = (plus - minus)/2
            along = proj @ linear(delta)
            cross = proj @ linear(np.c_[-delta[:, 1], delta[:, 0]])
            # First order is a cosine and sine of rotation angle.
            envelope.append(np.hypot(along, cross))
            for angle in range(0, 360, 15):
                c, s = np.cos(angle*RAD), np.sin(angle*RAD)
                rotate = np.array([[c, s], [-s, c]])
                z = apparent(b, alt, plus @ rotate) - apparent(b, alt, minus @ rotate)
                value = proj @ (wrap(z)/2)
                if lag == 0 and angle in (0, 90):
                    simple.append(value)
                worst.append(abs(value))
        equivalent = .144/max(envelope) if max(envelope) > 0 else float('inf')
        print('height', alt, 'down cross exact-max linear-max', fmt([*simple, max(worst), max(envelope)]),
              'linear degrees per 0.1 m/s for .144', f'{equivalent:.3f}')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    stage = int(sys.argv[1])
    assert stage in (0, 1, 2, 3)
    if stage == 0:
        print('TCY-01')
    panels = load(Path(sys.argv[2]), stage in (0, 1))
    if stage in (0, 2):
        if stage == 0:
            print('\nTCY-02')
        uncertainty(panels)
    if stage in (0, 3):
        if stage == 0:
            print('\nTCY-03')
        lean(panels['mean'])
