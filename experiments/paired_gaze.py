"""Match the earlier and arrival samples from T-3143 on the published key."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

DIGEST = {
    'events.csv': '9242b2b14c49c22404dc3a0f847722c1d735d9f4bf6fc5eecd0516e5dff70b56',
    'placebo.csv': '6f2ce1aefcdd720c6b5ce13bd4cb0f16fa8d1bfe4055753f215d5c015a3a6e08',
    'summary.json': '572c95080eeb2604afcaadcc76c781719dd6367f43844d9828cca0eea7505443',
}


def read(root, name):
    text = (root / name).read_text(encoding='utf-8-sig').strip()
    assert hashlib.sha256(text.encode()).hexdigest() == DIGEST[name]
    if name.endswith('.json'):
        return json.loads(text)
    return list(csv.DictReader(text.splitlines()))


def ms(text):
    v = Decimal(text)*1000
    assert int(v) == v
    return int(v)


def key(r):
    t = ms(r['t_issue']) if 't_issue' in r else ms(r['t_plac'])+30000
    return r['file'], r['night'], r['listener_id'], r['cue'], Decimal(r['g_head']), t


def contrast(rows):
    pos, neg = [], []
    for r in rows:
        g = float(r['g_head'])
        assert g != 0
        (pos if g > 0 else neg).append(float(r['d_slhf']))
    if min(len(pos), len(neg)) < 2:
        raise ValueError('too few cases per sign')
    return sum(pos)/len(pos)-sum(neg)/len(neg)


def match(a, p, tolerance):
    earlier = defaultdict(list)
    for j, r in enumerate(p):
        earlier[key(r)].append(j)
    edges = []
    for i, r in enumerate(a):
        *fixed, t = key(r)
        for dt in range(-tolerance, tolerance+1):
            edges.extend((i, j) for j in earlier.get((*fixed, t+dt), ()))
    da, dp = Counter(i for i, j in edges), Counter(j for i, j in edges)
    paired = [(a[i], p[j]) for i, j in edges if da[i] == dp[j] == 1]
    assert all(key(x)[:-1] == key(y)[:-1] for x, y in paired)
    uncertain = len(da)-len(paired), len(dp)-len(paired)
    print('tolerance ms / pairs / unresolved among links (actual, earlier)',
          tolerance, len(paired), *uncertain)
    return paired


def audit(root):
    a, p, summary = [read(root, name) for name in DIGEST]
    n = summary['n_primary'] + summary['exclusions']['few_clicks']
    assert len(a) == summary['n_primary'] and len(p) == summary['n_placebo']
    assert round(contrast(a), 4) == summary['D_slhf']
    assert round(contrast(p), 4) == summary['D_placebo']
    print('after geometry / actual / earlier', n, len(a), len(p))
    print('full actual / earlier / difference dB',
          *(f'{x:+.7f}' for x in [contrast(a), contrast(p), contrast(a)-contrast(p)]))
    print('duplicate key excess', len(a)-len(set(map(key, a))), len(p)-len(set(map(key, p))))
    pairs = match(a, p, 0)
    wider = match(a, p, 1)
    if len(set(map(key, a))) == len(a) and len(set(map(key, p))) == len(p):
        neither = n - len(a) - len(p) + len(pairs)
        assert neither >= 0
        print('assuming exact printed keys: both / actual only / earlier only / neither',
              len(pairs), len(a)-len(pairs), len(p)-len(pairs), neither)
    print('paired listener tracks / nights / positive / negative',
          len({x['listener_id'] for x, _ in pairs}), len({x['night'] for x, _ in pairs}),
          *(sum(float(x['g_head'])*s > 0 for x, _ in pairs) for s in (1, -1)))
    return a, p, pairs, wider


def compare(pairs):
    actual, earlier = zip(*pairs)
    da, dp = contrast(actual), contrast(earlier)
    delta = contrast([dict(g_head=x['g_head'], d_slhf=float(x['d_slhf'])-float(y['d_slhf']))
                      for x, y in pairs])
    assert abs((da-dp)-delta) < 1e-10
    return da, dp, delta


def primary(a, p, pairs):
    da, dp, delta = compare(pairs)
    xa, xp = da-contrast(a), dp-contrast(p)
    residual = contrast(a)-contrast(p)-delta
    assert abs(residual-(xp-xa)) < 1e-10
    print('paired actual / earlier / difference dB', *(f'{x:+.7f}' for x in (da, dp, delta)))
    print('restricting actual / restricting earlier / full difference minus paired dB',
          *(f'{x:+.7f}' for x in (xa, xp, residual)))
    print('first inequality on matched rows', delta > 0)


def challenge(pairs, wider):
    # Each row contributes the within-cue difference. Preserve shared draws
    # of all the positive and negative observations on a listener track.
    tracks = sorted({x['listener_id'] for x, _ in pairs})
    ids = {t: k for k, t in enumerate(tracks)}
    stats = np.zeros((len(tracks), 4), dtype=np.float64)
    overlap = []
    for x, y in pairs:
        k = ids[x['listener_id']]
        j = int(float(x['g_head']) < 0)
        stats[k, j] += 1
        stats[k, j+2] += float(x['d_slhf']) - float(y['d_slhf'])
        overlap.append(max(0, 50000-abs(ms(x['t_arr'])-ms(y['t_plac']))))
    rng = np.random.default_rng(3143001)
    draws = []
    for _ in range(100):
        sample = rng.integers(0, len(stats), (100, len(stats)))
        a, b, ya, yb = stats[sample].sum(axis=1).T
        ok = (a >= 2) & (b >= 2)
        draws.extend(ya[ok]/a[ok] - yb[ok]/b[ok])
    print('track resamples scored / percentile range dB', len(draws),
          *(f'{x:+.7f}' for x in np.percentile(draws, [2.5, 97.5])))
    nights = sorted({x['night'] for x, _ in pairs})
    omitted = [compare([(x, y) for x, y in pairs if x['night'] != night])[2] for night in nights]
    print('each night omitted dB', *(f'{x:+.7f}' for x in omitted))
    print('1 ms paired difference dB', f'{compare(wider)[2]:+.7f}')
    print('intersection seconds min max', min(overlap)/1000, max(overlap)/1000)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    a, p, pairs, wider = audit(Path(sys.argv[1]))
    primary(a, p, pairs)
    challenge(pairs, wider)
