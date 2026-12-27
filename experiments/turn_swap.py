"""R47. Auxiliary-turn sign test on the fixed one_world design, synthetic data only."""
from collections import defaultdict
import csv
import gzip
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

FAR = '1c708bea62a94969985d1f5367979198bcade54f3ccb0f59bfb73266a1f4e875'
SHIPS = '3bd865f70509ad5f6f16506e7b2e662a891c42c1008f449db21848b9c2c26a9f'
H = ['HAT2017-509', 'HAT2018-381', 'HAT2018-501', 'HAT2019-378']
N = 2000


def design(root):
    path = root/'adeon/far-first-test.csv.gz'
    table = root/'recorder-turns/stretches.csv'
    assert sha256(path.read_bytes()).hexdigest() == FAR
    assert sha256(table.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == SHIPS
    ships = defaultdict(list)
    with table.open(newline='') as f:
        for row in csv.DictReader(f):
            val = float(row['left_over'])
            if float(row['by_wrong_place']) < .2 and abs(val) < 3:
                ships[row['recorder']].append(val)
    libraries = [np.array(sum((ships[name] for name in hs), [])) for hs in (H, H[1:2])]
    assert all(len(r) for r in libraries)
    groups = defaultdict(lambda: defaultdict(list))
    with gzip.open(path, 'rt', newline='') as f:
        for r in csv.DictReader(f):
            if int(r['tilt']) or not r['station_day'].startswith('hat'):
                continue
            groups[r['recording'], r['station_day']][int(r['whale'])].append(
                (float(r['second']), float(r['bearing'])))
    return groups, libraries


def drift(data):
    t = (data[:, 0]-data[:, 0].mean())/60
    b = t@data[:, 1]/(t@t)
    resid = data[:, 1]-data[:, 1].mean()-b*t
    noise = max(resid@resid/max(1, len(t)-2), .05**2)
    return b, np.sqrt(2*noise/(t@t))


def angle(x):
    return (x+180) % 360-180


def graph(groups):
    tracks, edges = [], []
    for rec, ((name, day), members) in enumerate(groups.items()):
        offset = len(tracks)
        data = [np.array(v) for v in members.values()]
        for i, u in enumerate(data):
            tracks.append((rec, name.split('.')[0], day, u[:, 1].mean(), drift(u)[0]))
            for j, v in enumerate(data[:i]):
                lo = max(u[0, 0], v[0, 0])
                hi = min(u[-1, 0], v[-1, 0])
                if hi-lo < 120:
                    continue
                p, q = [w[(w[:, 0] >= lo) & (w[:, 0] <= hi)] for w in (u, v)]
                if min(len(p), len(q)) < 4:
                    continue
                gap = angle(p[:, 1].mean()-q[:, 1].mean())
                if abs(gap) >= 12:
                    edges.append((offset+i, offset+j, np.cos(np.radians(gap)), *drift(p), *drift(q)))
    rec, ear, day, bearing, rate = map(np.asarray, zip(*tracks))
    assert len(edges) == 71 and len(set(day[x[0]] for x in edges)) == 13
    donors = []
    for i in range(len(tracks)):
        near = (ear == ear[i]) & (day != day[i]) & (abs(angle(bearing-bearing[i])) < 20)
        donors.append(np.flatnonzero(near if near.any() else ear == ear[i]))
    # one_world takes its scale from every original pair, before the cut.
    heard = np.r_[[x[3] for x in edges], [x[5] for x in edges]]
    adj = defaultdict(list)
    for a, b, *_ in edges:
        adj[a].append(b)
        adj[b].append(a)
    side = np.zeros(len(tracks), dtype=int)
    for i in sorted(adj, key=lambda t: (-len(adj[t]), t)):
        side[i] = -1 if side[adj[i]].sum() > 0 else 1
    retained = [x for x in edges if side[x[0]] != side[x[1]]]
    i, j, weight, _, ei, _, ej = map(np.asarray, zip(*retained))
    assert (rec[i] == rec[j]).all() and (side[i]*side[j] == -1).all()
    active, g = np.unique(rec[i], return_inverse=True)
    assert len(active) >= 6
    uses = np.bincount(np.r_[i, j])
    print('TS-01 original', len(edges), 'retained', len(i), 'recordings', len(active),
          'days', len(set(day[i])), 'tracks', int((uses > 0).sum()), 'reused', int((uses > 1).sum()))
    return (i, j, ei, ej, weight, g), (rec, bearing, rate, donors, heard, side)


def scale(heard, turns):
    # Match the author's generator, never used by the sign test.
    rng = np.random.default_rng(3)
    a = rng.choice(heard, 40000)
    t = rng.choice(turns, 40000)
    goal = np.median(abs(heard))
    if np.median(abs(t)) >= goal:
        return 0.
    lo, hi = 0., 1.
    for _ in range(25):
        mid = (lo+hi)/2
        if np.median(abs(mid*a+t)) < goal:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def recording_scores(edges, tracks, observed, auxiliary):
    i, j, ei, ej, weight, group = edges
    rec, _, _, _, _, side = tracks
    x = observed + side*auxiliary[:, rec]
    y = weight*np.clip(x[:, i]/ei, -3, 3)*np.clip(x[:, j]/ej, -3, 3)
    return np.column_stack([y[:, group == k].sum(1) for k in range(group.max()+1)])


def identity(edges, tracks):
    rec, _, _, _, _, side = tracks
    rng = np.random.default_rng(470026)
    u = rng.standard_normal((100, len(side)))
    t, s = rng.exponential(size=(2, 100, rec.max()+1))
    original = recording_scores(edges, tracks, u+t[:, rec], s)
    flipped = recording_scores(edges, tracks, u*side+s[:, rec], t)
    assert np.max(abs(original+flipped)) < 1e-10
    print('100 sign-swap checks pass including asymmetric turns')


def counts(scores, rng):
    # One sign per recording and draw, including every reused edge together.
    n = len(scores)
    ge = np.empty(n, int)
    for a in range(0, n, 32):
        y = scores[a:a+32]
        signs = rng.integers(0, 2, (len(y), 999, y.shape[1]), dtype=np.int8)*2-1
        null = np.einsum('ijk,ik->ij', signs, y)
        ge[a:a+len(y)] = (null >= (y.sum(axis=1)-1e-10)[:, None]).sum(axis=1)
    return int(np.sum(ge+1 <= 50))


def interval(k):
    p, z = k/N, 1.959963984540054
    den = 1+z*z/N
    mid = (p+z*z/(2*N))/den
    delta = z*np.sqrt((p*(1-p)+z*z/(4*N))/N)/den
    return mid-delta, mid+delta


def scenario(number, label, R, edges, tracks):
    rec, bearing, rate, donors, heard, _ = tracks
    rng = np.random.default_rng([470027, number])
    # Vectorized version of the one_world null. Magnitudes are conditionally
    # fixed before signs. Each track has one drift, even across many edges.
    amp = scale(heard, R)
    source = np.column_stack([rng.choice(m, N) for m in donors])
    magnitude = amp*abs(rate[source])
    dims = (N, rec.max()+1)
    t, s = rng.choice(R, size=(2, *dims))
    if number == 2:
        s *= .5
    if number == 3:
        s *= 1.5
    if number == 4:
        t += .5
        s += .5
    if number == 5:
        theta = rng.uniform(0, 2*np.pi, dims)
        sign = np.where(np.cos(np.radians(bearing)-theta[:, rec]) >= 0, 1, -1)
    else:
        sign = rng.choice([-1, 1], size=magnitude.shape)
    h = sign*magnitude+t[:, rec]
    k = counts(recording_scores(edges, tracks, h, s), rng)
    lo, hi = interval(k)
    print(label, k, 'of', N, '%.2f%% [%.2f, %.2f]' % (100*k/N, 100*lo, 100*hi), flush=True)
    return k/N


if __name__ == '__main__':
    groups, libraries = design(Path(sys.argv[1]))
    edges, tracks = graph(groups)
    identity(edges, tracks)
    for turns in libraries:
        print('ships', len(turns), 'RMS %.4f scale %.4f' %
              (np.sqrt(np.mean(turns**2)), scale(tracks[4], turns)))
    print('TS-02 rejection at .05, Wilson 95% MC intervals in percent')
    main = scenario(0, 'all-four', libraries[0], edges, tracks)
    one = scenario(1, '381-only', libraries[1], edges, tracks)
    print('calibration screen', all(.035 <= p <= .065 for p in (main, one)))
    if len(sys.argv) < 3 or sys.argv[2] != '2':
        print('TS-03 all four')
        for i, label in enumerate(('half-auxiliary', '1.5x-auxiliary', 'matched-offset', 'common-heading'), 2):
            rate = scenario(i, label, libraries[0], edges, tracks)
        print('common-heading at least 50%', rate >= .5)
