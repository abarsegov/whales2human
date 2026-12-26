"""T-3642 geographic transfer and outcome availability. See direction-increment.md."""
import csv
import datetime
import gzip
import hashlib
import sys
from pathlib import Path

import numpy as np

NAMES = {'Virginia Canyons', 'Savannah Deep', 'Cape Hatteras', 'Wilmington',
         'Jacksonville', 'Gulf of Maine, second site', 'Charleston Bump'}
SEEN = {'Savannah Deep': ('20181130', '20190424', '20190801', '20200412', '20200817'),
        'Wilmington': ('20200511',), 'Charleston Bump': ('20200808',)}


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


def sample(root):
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
    records, dates_seen, oddness = [], [], []
    seen = set()
    assert not {'2022', '2023', '2024'}.intersection(sites)
    for n, site in sites.items():
        shadow = set().union(*(dates[m] for m in sites if sites[m] == site and
                               (min(dates[m]), m) < (min(dates[n]), n)))
        for row in rows(here / 'forecasts' / (n + '.csv.gz')):
            rec, cutoff, bearing = key(row)
            if rec[:8] in shadow or rec[:8] in SEEN.get(site, ()):
                continue
            assert (n, rec) not in held and rec in fits[n] and (n, rec[:8]) not in other
            label = n, rec, cutoff, bearing
            assert label not in seen
            seen.add(label)
            near = tuple(tuple(map(float, p.split(':'))) for p in row['neighbours'].split(';'))
            records.append((site, n+'/'+rec, bearing, float(row['last']), float(row['long']),
                            near, float(row['next'] or 'nan')))
            dates_seen.append(datetime.datetime.strptime(rec[:8], '%Y%m%d').date())
            oddness.append(label in odd)
    return records, dates_seen, np.array(oddness)


def design(row):
    _, _, beta, last, long, nearby, _ = row
    theta = np.radians([b for b, _ in nearby])
    local = np.column_stack((-np.sin(theta), np.cos(theta)))
    delta = np.array([d for _, d in nearby])
    u = np.linalg.lstsq(np.vstack((local, np.eye(2))), np.r_[delta, 0., 0.], rcond=None)[0]
    b = np.radians(beta)
    way = np.dot([-np.sin(b), np.cos(b)], u)
    return last, long, delta.sum()/(len(nearby)+1), way


def gain(a, b):
    return 100*(1 - b/a)


def prepare(records, dates, slow):
    x = np.array([design(row) for row in records])
    y = np.array([r[-1] for r in records])
    site = np.array([r[0] for r in records])
    file = np.array([r[1] for r in records])
    monday = np.array([d.toordinal()-d.weekday() for d in dates])
    week = np.array([f'{s} | {w}' for s, w in zip(site, monday)])
    day = np.array([d.isoformat() for d in dates])
    ok = np.isfinite(y)
    assert np.isfinite(x).all() and abs(y[ok]).max() <= 4 and not np.isinf(y).any()
    counts = len(y), ok.sum(), len(set(week[ok])), len(set(site)), (ok & slow).sum()
    print('all scored weeks places slow', *counts)
    assert counts == (1909, 1344, 135, 7, 38)
    a = x[ok, :2] @ [.113, .269]
    b = x[ok] @ [.111, .240, -.162, .380]
    change = gain(((a-y[ok])**2).sum(), ((b-y[ok])**2).sum())
    slope = np.linalg.lstsq(x[ok], y[ok], rcond=None)[0][-1]
    print('reference gain percent / partial slope', f'{change:.7f} {slope:.7f}')
    assert round(float(change), 1) == .2 and round(float(slope), 3) == .226
    return x, y, ok, site, file, monday, week, day, slow


def predict(x, y, ok, site, monday, week, keep, forward=False):
    forecasts = np.full((len(y), 3), np.nan)
    label = week if forward else site
    for k in sorted(set(label[keep])):
        test = keep & (label == k)
        i = np.flatnonzero(test)[0]
        train = keep & ok & (site != site[i])
        if forward:
            train &= monday < monday[i] - 7
            if train.sum() < 100 or len(set(week[train])) < 10:
                continue
        assert not (train & test).any() and np.linalg.matrix_rank(x[train]) == 4
        for j, m in enumerate([2, 3, 4]):
            beta = np.linalg.lstsq(x[train, :m], y[train], rcond=None)[0]
            forecasts[test, j] = x[test, :m] @ beta
    return forecasts


def compare(name, pred, y, which):
    which = which & np.isfinite(y) & np.isfinite(pred).all(1)
    a, b, c = ((pred[which]-y[which, None])**2).sum(0)
    assert min(a, b, c) > 0
    change = gain(b, c)
    print(f'{name}: {which.sum()} / {a:.4f} {b:.4f} {c:.4f} / {gain(a,c):+.5f} {change:+.5f}')
    return change


def forecast(x, y, ok, site, file, monday, week, day, slow):
    def fit(use, forward=False):
        return predict(x, y, ok, site, monday, week, use, forward)

    print('label: scored / SSE A B C / percent C over A and C over B')
    all_rows = np.ones(len(y), bool)
    pred = fit(all_rows)
    assert np.isfinite(pred).all()
    main = compare('all', pred, y, ok)
    sites, removed = [], []
    for k in sorted(set(site)):
        sites.append(compare(k, pred, y, site == k))
        removed.append(compare('refit without '+k, fit(site != k), y, site != k))
    print(f'equal-place gain {np.mean(sites):+.6f}')
    regular = compare('remove slow and refit', fit(~slow), y, ~slow)
    other_days = day != '2020-05-26'
    compare('remove 26 May and refit', fit(other_days), y, other_days)
    timed = fit(all_rows, True)
    tested = np.isfinite(timed[:, 0]) & ok
    usable = tested.sum() >= 200 and len(set(site[tested])) >= 3
    print('forward support', tested.sum(), len(set(site[tested])), len(set(week[tested])))
    later = compare('past only', timed, y, tested) if tested.any() else np.nan
    # Delete one scored week at a time, keeping the fitted rules fixed for this diagnostic.
    delta = (pred[:, 1] - y)**2 - (pred[:, 2] - y)**2
    labels = sorted(set(week[ok]))
    changes = np.array([delta[ok & (week == k)].sum() for k in labels])
    remain = changes.sum() - changes
    print('weeks favoring C, largest absolute contribution', (changes > 0).sum(),
          labels[np.argmax(abs(changes))], round(float(changes[np.argmax(abs(changes))]), 6))
    print('B-C sum after any single week omission', '%.6f %.6f' % (min(remain), max(remain)))
    success = main >= 1 and sum(x > 0 for x in sites) >= 5 and min(removed) > 0 and regular > 0
    print('increment rule', bool(success and later > 0) if usable else 'insufficient')
    return pred


def flip_count(values, total):
    if total == 0:
        return 0
    # Each omitted item can be included at its most adverse endpoint or left out.
    reductions = np.sort(np.maximum(0., -np.sign(total)*values))[::-1]
    sums = np.cumsum(reductions)
    if sums[-1] < abs(total):
        return 'unreachable'
    i = int(np.searchsorted(sums, abs(total)))
    assert sums[i] >= abs(total) and (i == 0 or sums[i-1] < abs(total))
    return i + 1


def bounds(pred, y, ok, files, check):
    b, c = pred[:, 1], pred[:, 2]
    fixed = np.sum((b[ok]-y[ok])**2 - (c[ok]-y[ok])**2)
    k = (b*b - c*c)[~ok]
    d = 2*(c-b)[~ok]
    names, group = np.unique(files[~ok], return_inverse=True)
    group = group.ravel()
    assert len(k) == 565
    print('recorded total B-C / recorded mean / missing files',
          f'{fixed:.8f} {fixed/ok.sum():.8f}', len(names))
    for common in [False, True]:
        direction = np.sign(np.bincount(group, weights=d))[group] if common else np.sign(d)
        endpoints = []
        for sign in [-1, 1]:
            assigned = 4*sign*direction
            direct = ((b[~ok]-assigned)**2 - (c[~ok]-assigned)**2).sum()
            formula = (k + d*assigned).sum()
            np.testing.assert_allclose(direct, formula, rtol=1e-11)
            endpoints.append((fixed + direct)/len(y))
        if not common:
            np.testing.assert_allclose(endpoints, check, atol=1e-11)
        print('one target per', 'recording' if common else 'row',
              'mean limits %.8f %.8f' % tuple(endpoints))
    adverse = k - 4*np.sign(fixed)*np.abs(d)
    print('minimum rows and complete recording groups',
          flip_count(adverse, fixed), flip_count(np.bincount(group, weights=adverse), fixed))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled')
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from direction_recount import recount

    records, dates, slow = sample(Path(sys.argv[1]))
    data = prepare(records, dates, slow)
    pred = forecast(*data)
    independent, limits = recount(records)
    np.testing.assert_allclose(pred, independent, atol=1e-10, rtol=0)
    bounds(pred, data[1], data[2], data[4], limits)
    print('Independent design, all A/B/C forecasts and free endpoint bounds matched.')
