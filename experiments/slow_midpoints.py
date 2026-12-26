"""Reconcile the parent cohort, rebuild the past and run the midpoint probes.
Usage: python -E -B slow_midpoints.py PARENT_ROOT CLICK_DIR [cohort|tracks|probes|controls]
"""
import csv
import gzip
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vm_recount import average, check_eligible, check_windows

NAMES = {'Virginia Canyons', 'Savannah Deep', 'Cape Hatteras', 'Wilmington',
         'Jacksonville', 'Gulf of Maine, second site', 'Charleston Bump'}
SEEN = {'Savannah Deep': ('20181130', '20190424', '20190801', '20200412', '20200817'),
        'Wilmington': ('20200511',), 'Charleston Bump': ('20200808',)}
OFFSETS = np.array([0, -.15, .15, -.30, .30])


def rows(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', newline='', encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)


def verified(path, expected):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for part in iter(lambda: f.read(1 << 20), b''):
            digest.update(part)
    if digest.hexdigest() != expected:
        raise ValueError(f'wrong bytes in {path.name}')
    return path


def key(r):
    return r['recording'], int(r['half_minute']), float(r['bearing'])


def cohort(root):
    experiments = root / 'experiments'
    here, table = experiments / 'next-way-elsewhere', experiments / 'whale-minutes'
    hashes = {r['file']: r['sha256'] for r in rows(here / 'inputs.csv')}
    sites = {r['recorder']: r['place'] for r in rows(table / 'recorders.csv') if r['place'] in NAMES}
    odd = {(r['recorder'], *key(r)): r for r in rows(here / 'odd-trains.csv')
           if r['recorder'] in sites and max(float(r['own_s']), float(r['slowest_neighbour_s'])) >= 1.5}
    dates = {}
    fits = {}
    for n in sites:
        name = 'recordings/' + n + '.csv.gz'
        rec = list(rows(verified(table / name, hashes[name])))
        dates[n] = {r['recording'][:8] for r in rec}
        fits[n] = {r['recording'] for r in rec if r['fit'] and float(r['fit']) >= 70}
    held = {(r['recorder'], r['recording']) for r in rows(experiments / 'silent-neighbour/left-out.csv')}
    for r in rows(experiments / 'adeon-coupling-files.csv'):
        if r['split'] == 'held':
            held.update((n, r['path'].split('.')[-2]) for n in sites if n.startswith(r['site'])
                        and n.endswith(r['path'].split('AMAR')[-1][:3]))
    other = {(r['recorder'], r['day']) for r in rows(verified(table / 'days.csv', hashes['days.csv']))
             if r['kind'] == 'other'}
    selected = defaultdict(list)
    total = scored = 0
    assert not {'2022', '2023', '2024'}.intersection(sites)  # T-1863
    for n, site in sites.items():
        shadow = set().union(*(dates[m] for m in sites if sites[m] == site and
                               (min(dates[m]), m) < (min(dates[n]), n)))
        for f in rows(here / 'forecasts' / (n + '.csv.gz')):
            rec, cutoff, bearing = key(f)
            if rec[:8] in shadow or rec[:8] in SEEN.get(site, ()):
                continue
            total += 1
            if not f['next'] or f['next'].lower() == 'nan':
                continue
            scored += 1
            ref = odd.get((n, rec, cutoff, bearing))
            if ref is None:
                continue
            assert (n, rec) not in held and rec in fits[n] and (n, rec[:8]) not in other
            near = tuple(float(x.split(':')[0]) for x in f['neighbours'].split(';'))
            selected[n, rec].append((cutoff, bearing, near, ref))
    counts = Counter()
    for (n, rec), group in selected.items():
        counts[n] += len(group)
    print('forecasts / follow-up / slow / recordings / days', total, scored, sum(counts.values()),
          len(selected), len({k[1][:8] for k in selected}))
    print('slow forecasts', sorted(counts.items()))
    if (total, scored, sum(counts.values())) != (1909, 1344, 38):
        raise ValueError('cohort mismatch')
    return selected, hashes


def turn(a, b):
    return (a - b + 180) % 360 - 180


def groups(b):
    # Reimplement the T-3642 busiest five-degree window and median refinement.
    free = np.arange(len(b))
    while len(free) >= 10:
        x = np.sort(b[free])
        ring = np.r_[x, x+360]
        width = np.searchsorted(ring, x+5.000001, side='right') - np.arange(len(x))
        i = np.argmax(width)
        if width[i] < 10:
            return
        center = np.median(ring[i:i+width[i]])
        diff = turn(b[free], center)
        take = np.abs(diff) <= 2.500001
        if take.sum() < 10:
            return
        angle = turn(center + np.median(diff[take]), 0.)
        yield angle, free[take]
        free = free[np.abs(turn(b[free], angle)) > 5.000001]


def trace(t, b, bins):
    tracks = []
    for k in range(bins):
        where = np.flatnonzero((t >= k*30) & (t < (k+1)*30))
        found = list(groups(b[where]))
        options = []
        for i, tr in enumerate(tracks):
            last = max(tr)
            dt = k-last
            if dt <= 2:
                for j, (angle, _) in enumerate(found):
                    cost = round(float(abs(turn(angle, tr[last][0]))), 6)
                    if cost <= 4*dt:
                        options.append((cost, i, j))
        linked = {}
        for _, i, j in sorted(options):
            if i not in linked.values() and j not in linked:
                linked[j] = i
        for j, (angle, ids) in enumerate(found):
            if j not in linked:
                linked[j] = len(tracks)
                tracks.append({})
            tracks[linked[j]][k] = angle, where[ids]
    return tracks


def thin(time, level):
    keep = np.ones(len(time), bool)
    for i in np.lexsort((time, -level)):
        if keep[i]:
            keep[np.abs(time - time[i]) < .3] = False
            keep[i] = True
    return time[keep]


def usual(times):
    gaps = np.diff(times)
    ok = gaps < 3
    if ok.sum() < 15 or (ok[1:] & ok[:-1]).sum() < 10:
        return math.nan
    return float(np.median(gaps[ok]))


def pulses(folder, hashes, selected):
    import pyarrow.parquet as pq
    for n in sorted({j[0] for j in selected}):
        name = n + '.parquet'
        path = verified(folder / name, hashes[name])
        for (site, rec), block in sorted(selected.items()):
            if site != n:
                continue
            bins = max(r[0] for r in block)
            d = pq.read_table(path, columns=['second', 'bearing', 'height', 'loud'],
                              filters=[('recording', '==', rec), ('second', '<', 30*bins)])
            t, b, h, l = (d[col].to_numpy().astype(float) for col in d.column_names)
            assert len(t) and t.max() < 30*bins
            order = np.argsort(t, kind='stable')
            use = order[np.isfinite(b[order]) & (h[order] <= 60)]
            yield (site, rec), block, bins, (t[order], b[order]), (t[use], np.round(b[use], 1), l[use])


def reconstruct(selected, hashes, folder):
    raw, grouped = {}, defaultdict(list)
    role, calls = Counter(), 0
    exposures = Counter()
    for file, block, bins, all_marks, data in pulses(folder, hashes, selected):
        raw[file] = all_marks
        t, b, level = data
        tracks = trace(t, b, bins)
        for c, own, near, ref in block:
            window = {}
            for i, tr in enumerate(tracks):
                past = sorted(k for k in tr if c-8 <= k < c)
                if len(past) < 3:
                    continue
                angle = round(float(tr[past[-1]][0]), 3)
                if angle not in (own, *near):
                    continue
                if angle in window:
                    raise ValueError(('ambiguous bearing', file, c, angle))
                ix = np.concatenate([tr[k][1] for k in past])
                times = thin(t[ix], level[ix])
                window[angle] = (i, times, usual(times), {k: tr[k][0] for k in past})
            assert (len(window) == len(near)+1 and len(set(near)) == len(near) and own not in near)
            own_s = f'{window[own][2]:.2f}'
            near_s = format(max(window[z][2] for z in near), '.2f')
            if (own_s, near_s) != (ref['own_s'], ref['slowest_neighbour_s']):
                raise ValueError(('interval mismatch', file, c, own_s, near_s))
            role[float(own_s) >= 1.5, float(near_s) >= 1.5] += 1
            for angle, (i, times, value, way) in window.items():
                if float(format(value, '.2f')) >= 1.5:
                    grouped[file + (i,)].append((times, way))
                    exposures[file, c, i] += 1
                    calls += 1
    print('own only / neighbour only / both', role[True, False], role[False, True], role[True, True])
    print('slow references / file-cutoff-track / unique file-track', calls, len(exposures), len(grouped))
    boundary = 0
    for windows in grouped.values():
        for (a, _), (b, _) in itertools.combinations(windows, 2):
            lo, hi = max(a.min(), b.min()), min(a.max(), b.max())
            if hi > lo and set(a[(lo <= a) & (a <= hi)]) != set(b[(lo <= b) & (b <= hi)]):
                boundary += 1
    print('overlapping window pairs differing inside common span', boundary)
    return raw, grouped


def eligible(grouped):
    cases = []
    for track, observations in sorted(grouped.items()):
        distinct = {}
        for t, angles in observations:
            g = np.diff(t)
            take = (g >= 1.4) & (g <= 2.1) & (t[:-1]//30 == t[1:]//30)
            for j in np.flatnonzero(take):
                key = (t[j], t[j+1])
                angle = angles[int(t[j]//30)]
                assert distinct.setdefault(key, angle) == angle
        if len(distinct) >= 10:
            cases.extend(track + (u, v, a) for (u, v), a in sorted(distinct.items()))
    assert cases and set(cases) == check_eligible(grouped)
    return cases


def weights(cases):
    days = sorted({x[1][:8] for x in cases})
    files = {x[:2] for x in cases}
    sizes = Counter(x[:3] for x in cases)
    tracks = Counter(x[:2] for x in sizes)
    counts = Counter(f[1][:8] for f in files)
    w = np.zeros((len(days), len(cases)))
    for i, x in enumerate(cases):
        day = x[1][:8]
        w[days.index(day), i] = 1 / (counts[day]*tracks[x[:2]]*sizes[x[:3]])
    np.testing.assert_allclose(w.sum(1), 1)
    return days, w


def probe(raw, cases, aperture):
    hits = np.zeros((len(cases), 5), bool)
    shared = defaultdict(set)
    for i, (n, rec, track, u, v, angle) in enumerate(cases):
        t, b = raw[n, rec]
        c = (u+v)/2
        lo, hi = t.searchsorted([c-.36, c+.36])
        sep = abs(turn(b[lo:hi], angle))
        ok = (np.ones(len(sep), bool) if aperture is None else
              sep < 2.5 if aperture == 2.5 else sep <= aperture)
        close = (abs(t[lo:hi, None] - (c + OFFSETS)) <= .05) & ok[:, None]
        hits[i] = close.any(0)
        for j in np.flatnonzero(close[:, 0]):
            shared[n, rec, lo+j].add(track)
    return hits, sum(len(s) > 1 for s in shared.values())


def summary(w, hits):
    by_day = w @ (hits[:, 0].astype(float) - hits[:, 1:].mean(1))
    drop = (by_day.sum()-by_day)/(len(by_day)-1) if len(by_day) > 1 else [np.nan]
    return by_day.mean(), (by_day > 0).mean(), min(drop), max(drop)


def gate(stats):
    return bool(stats[0] >= .2 and stats[1] >= 2/3 and stats[2] >= .1)


def fmt(row):
    return ' '.join(f'{k:.6f}' for k in row)


def measure(raw, trials):
    dates, w = weights(trials)
    by_track = defaultdict(list)
    for i, x in enumerate(trials):
        by_track[x[:3]].append(i)
    enough = len(dates) >= 3 and len(by_track) >= 10
    print('dates files tracks gaps', len(dates), len({x[:2] for x in trials}), len(by_track), len(trials))
    print('aperture, center and four offsets, excess / share positive / omission range, >=half tracks, shared marks')
    for aperture in [10, None, 2.5, 5]:
        hits, shared = probe(raw, trials, aperture)
        rates = w.mean(0) @ hits
        stats = summary(w, hits)
        strong = sum(hits[ix, 0].mean() >= .5 for ix in by_track.values())
        print(aperture, fmt(rates), '/', fmt(stats), '/', strong, shared)
        if aperture == 10:
            actual = hits
            np.testing.assert_array_equal(hits, check_windows(raw, trials))
            np.testing.assert_allclose(rates, average(trials, hits), atol=1e-12)
            print('pooled hits', *hits.sum(0), 'primary', gate(stats) if enough else 'insufficient')
            print('without 20200526', fmt(summary(w[np.array(dates) != '20200526'], hits)))
            print('independent lists, votes, weights matched')
    return actual, w, enough


def challenge(cases, actual, w, enough):
    # Add marks to the probe layer with the observed tracks fixed. Include cross-track hits.
    t = np.array([(u+v)/2 for _, _, _, u, v, _ in cases])
    angle = np.array([a for *_, a in cases])
    bins = defaultdict(list)
    for i, r in enumerate(cases):
        bins[r[:2], int(r[3]//30)].append(i)
    src, dst = [], []
    for ix in bins.values():
        for i in ix:
            for j in ix:
                if abs(t[i]-t[j]) < .70 and abs(turn(angle[i]+6, angle[j])) <= 10:
                    src.append(i)
                    dst.append(j)
    src, dst = np.array(src), np.array(dst)
    rng = np.random.default_rng(3642)
    scores = [[], []]
    base = summary(w, actual)[0]
    for _ in range(200):
        mask = rng.random(len(t)) < .25
        jitter = rng.uniform(-.03, .03, len(t))
        idx = rng.integers(0, 5, len(t))
        for k, extra in enumerate([t+jitter, t+jitter+OFFSETS[idx]]):
            found = actual.copy()
            close = np.abs(extra[src, None] - (t[dst, None]+OFFSETS)) <= .05
            np.logical_or.at(found, dst, close & mask[src, None])
            stats = summary(w, found)
            scores[k].append((stats[0]-base, int(gate(stats))))
    for name, results in zip(['midpoint', 'uniform'], scores):
        differences, passes = np.array(results).T
        print(name, 'mean increment / 2.5 and 97.5 percentiles',
              fmt([differences.mean(), *np.percentile(differences, [2.5, 97.5])]),
              'pass out of 200', int(passes.sum()) if enough else 'insufficient')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep input and replay checks enabled')
    root, folder = map(Path, sys.argv[1:3])
    stage = sys.argv[3] if len(sys.argv) > 3 else 'controls'
    if stage not in {'cohort', 'tracks', 'probes', 'controls'}:
        raise ValueError('cohort, tracks, probes or controls')
    selected, hashes = cohort(root)
    if stage != 'cohort':
        raw, grouped = reconstruct(selected, hashes, folder)
        if stage != 'tracks':
            trials = eligible(grouped)
            actual, w, enough = measure(raw, trials)
            if stage == 'controls':
                challenge(trials, actual, w, enough)
