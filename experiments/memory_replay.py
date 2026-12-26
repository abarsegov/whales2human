"""Independent replay of the public exploratory Gulf course statistic.

Usage: python memory_replay.py distances.csv path/to/rho.csv
Known observations only; not a test on unseen recordings.
"""
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime
from itertools import combinations

import numpy as np
from scipy.stats import t

SITES = {'AEON2-507': 'second', 'AEON2ECS-507': 'second',
         'AE22023-705': 'second', 'AEON4-504': 'jordan',
         'AEON4JOB-929': 'jordan'}
EPOCH = datetime(2020, 1, 1)


def read_observations(path):
    rows = []
    with open(path, newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            site = SITES.get(r['recorder'], r.get('place'))
            if site not in ('second', 'jordan') or not r['turn_deg_min'] or not r['bearing']:
                continue
            rec = r['recording']
            start = datetime.strptime(rec[:13], '%Y%m%dT%H%M')
            h = (start - EPOCH).total_seconds() / 3600
            lo, hi = float(r['from']), float(r['to'])
            rows.append({'site': site, 'recorder': r['recorder'], 'rec': rec,
                         'date': rec[:8], 'day': int(h // 24),
                         'hour': h + (lo + hi) / 120, 'lo': lo, 'hi': hi,
                         'bearing': float(r['bearing']), 'whale': r['whale'],
                         'z': float(np.clip(float(r['turn_deg_min']) * max(hi-lo, 1) / .4, -3, 3))})
    return rows


def bearing_gap(a, b):
    return abs((a['bearing'] - b['bearing'] + 180) % 360 - 180)


def build_pairs(rows):
    recordings = defaultdict(list)
    ears = defaultdict(list)
    for w in rows:
        recordings[(w['recorder'], w['rec'])].append(w)
        ears[w['recorder']].append(w)
    together = [(a, b) for group in recordings.values() for a, b in combinations(group, 2)
                if bearing_gap(a, b) >= 12 and min(a['hi'], b['hi']) - max(a['lo'], b['lo']) >= 2]
    later = []
    for ear in sorted(ears):
        group = sorted(ears[ear], key=lambda x: x['hour'])
        times = np.array([w['hour'] for w in group])
        for a in group:
            left, right = np.searchsorted(times, [a['hour'] + 3, a['hour'] + 26])
            later.extend((a, b) for b in group[left:right] if a['rec'] != b['rec'])
    return together, later


def scores(pairs):
    return np.array([np.cos(np.deg2rad(bearing_gap(a, b))) * a['z'] * b['z'] for a, b in pairs])


def block_ids(pairs):
    dates = sorted({a['day'] for a, _ in pairs})
    index = {}
    n, start, previous = -1, -99, -99
    for day in dates:
        if day - previous > 1 or day - start >= 7:
            n += 1
            start = day
        index[day] = n
        previous = day
    return np.array([index[a['day']] for a, _ in pairs], dtype=int), n + 1


def effective_weight(den):
    return np.divide(1., np.sqrt(np.maximum(den, 1e-9)), out=np.zeros_like(den), where=den > 0)


def contributions(P, Q, rho, mixture=False):
    unit, blocks = block_ids(P + Q)
    up, uq = unit[:len(P)], unit[len(P):]
    x, z = scores(P), scores(Q)
    count = lambda u, v: np.bincount(u, weights=v, minlength=blocks)
    den = count(up, abs(x))
    w = effective_weight(den)
    pnum, pden = count(up, x) * w, den * w
    lag = np.array([abs(a['hour'] - b['hour']) for a, b in Q])
    if mixture:
        design = np.column_stack((np.cos(2 * np.pi * lag / 12.4206012), np.ones(len(lag))))
    else:
        design = np.interp(lag, np.arange(len(rho)), rho)[:, None]
    denq = count(uq, abs(z))
    v = effective_weight(denq)
    ncol = design.shape[1]
    y = np.column_stack([count(uq, z * design[:, j]) * v for j in range(ncol)])
    matrix = np.stack([count(uq, abs(z) * design[:, i] * design[:, j]) * v
                       for i in range(ncol) for j in range(ncol)], axis=1).reshape(blocks, ncol, ncol)
    return pnum, pden, y, matrix, denq * v


def effective_n(den):
    return den.sum()**2 / max(np.dot(den, den), 1e-9)


def standalone_joint(P, draws=4000, seed=5):
    unit, n = block_ids(P)
    s = scores(P)
    den = np.bincount(unit, weights=abs(s), minlength=n)
    weight = effective_weight(den)
    num = np.bincount(unit, weights=s, minlength=n) * weight
    den = den * weight
    chosen = np.random.default_rng(seed).integers(n, size=(draws, n))
    samples = num[chosen].sum(axis=1) / np.maximum(den[chosen].sum(axis=1), 1e-9)
    mid = num.sum() / den.sum()
    lo, hi = np.percentile(samples, [2.5, 97.5])
    worth = effective_n(den)
    wide = t.ppf(.975, max(worth - 1, 1)) / 1.96
    return {'estimate_ci': [float(mid), float(mid-(mid-lo)*wide), float(mid+(hi-mid)*wide)],
            'blocks': n, 'effective_blocks': worth}


def evaluate(contrib, draws=4000, seed=5):
    num, den, y, matrix, denq = contrib
    n = len(num)
    selected = np.vstack((np.arange(n), np.random.default_rng(seed).integers(n, size=(draws, n))))
    joint = num[selected].sum(axis=1) / np.maximum(den[selected].sum(axis=1), 1e-9)
    mat = matrix[selected].sum(axis=1) + 1e-9 * np.eye(y.shape[1])
    coefs = np.linalg.solve(mat, y[selected].sum(axis=1)[..., None])[..., 0]
    inferred = coefs.sum(axis=1)
    worth = [effective_n(den), effective_n(denq)]
    wide = max(t.ppf(.975, max(w-1, 1)) / 1.96 for w in worth)
    result = []
    for samples in (joint, inferred, inferred - joint):
        lo, hi = np.percentile(samples[1:], [2.5, 97.5])
        mid = samples[0]
        result.append([float(mid), float(mid - (mid-lo)*wide), float(mid + (hi-mid)*wide)])
    return {'joint': result[0], 'water_implied': result[1], 'gap': result[2],
            'effective_joint_blocks': worth[0], 'effective_later_blocks': worth[1]}


def run(data_path, rho_path):
    rows = read_observations(data_path)
    with open(rho_path, newline='', encoding='utf-8-sig') as f:
        rho_rows = list(csv.DictReader(f))
    P, Q = build_pairs(rows)
    if not P or not Q:
        raise ValueError('Insufficient eligible same-time or later pairs')
    result = {'status': 'exploratory known observations', 'observations': len(rows),
              'joint_pairs': len(P), 'later_pairs': len(Q),
              'joint_dates': len({a['date'] for a, _ in P}),
              'later_dates': len({a['date'] for a, _ in Q}),
              'combined_blocks': block_ids(P + Q)[1], 'bootstrap_draws': 4000, 'seed': 5}
    result['same_recording_lag_pairs'] = sum(a['rec'] == b['rec'] for a, b in Q)
    result['standalone_joint'] = standalone_joint(P)
    result['models'] = {}
    for kind in ('mean', 'top', 'at_50', 'at_200', 'mixture'):
        rho = np.array([float(row['mean' if kind == 'mixture' else kind]) for row in rho_rows])
        result['models'][kind] = evaluate(contributions(P, Q, rho, mixture=(kind == 'mixture')))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python memory_replay.py distances.csv rho.csv')
    run(sys.argv[1], sys.argv[2])
