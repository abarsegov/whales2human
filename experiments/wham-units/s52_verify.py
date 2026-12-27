"""Independent S52 verifier. Use --toy for manufactured checks only."""
import csv
import math
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
STATES = ('Local', 'Early', 'Late', 'Solo')
EFFECTS = STATES + ('LocalGap', 'EarlyGap', 'LateGap', 'Remote') + tuple(
    mask + suffix for mask in ('Core', 'Wide')
    for suffix in ('In', 'Out', 'WithIn', 'WithOut', 'Cross'))
FIELDS = ('draw', 'policy', 'effect', 'region', 'rms_B', 'rms_E', 'sync',
          'shift', 'excess', 'other', 'ratio_B', 'ratio_E', 'aligned', 'large')


def tail_indices(ticks, targets):
    clock = [int(ticks[0, i]) + int(ticks[1, i]) for i in range(459)]
    indices = []
    for target in targets:
        wanted = int(target) * 176400
        start = min(range(459), key=lambda i: (abs(clock[i] - wanted), i))
        assert 12 <= start and start + 14 < 447, 'Tail outside valid centers'
        indices.extend(range(start, start + 15))
    assert len(indices) == 75
    return indices


def effects(raw, patch):
    # raw: version, receiver, channel, frame; patch: mask, arm, edit, receiver, frame.
    out = []
    for receiver in range(2):
        values = raw[:, receiver, 0, :]
        mean = math.fsum(float(v) for v in values.flat) / values.size
        sd = math.sqrt(math.fsum((float(v) - mean) ** 2 for v in values.flat) / values.size)
        assert math.isfinite(sd) and sd > 1e-12, 'Degenerate normalization'
        d = {name: [(float(values[2*i+1, t]) - float(values[2*i, t])) / sd
                    for t in range(459)] for i, name in enumerate(STATES)}
        for name in STATES[:3]:
            d[name+'Gap'] = [(a-b)/2 for a, b in zip(d[name], d['Solo'])]
        d['Remote'] = [(a-b)/2 for a, b in zip(d['Early'], d['Late'])]
        for mask, name in enumerate(('Core', 'Wide')):
            a, b = [[(float(patch[mask, arm, 1, receiver, t]) -
                       float(patch[mask, arm, 0, receiver, t])) / sd
                      for t in range(459)] for arm in range(2)]
            local, solo = d['Local'], d['Solo']
            d[name+'In'] = [(x-y)/2 for x, y in zip(a, solo)]
            d[name+'Out'] = [(x-y)/2 for x, y in zip(b, solo)]
            d[name+'WithIn'] = [(x-y)/2 for x, y in zip(local, a)]
            d[name+'WithOut'] = [(x-y)/2 for x, y in zip(local, b)]
            d[name+'Cross'] = [(l-x-y+s)/4 for l, x, y, s in zip(local, a, b, solo)]
        out.append(d)
    return out


def rms(x):
    return math.sqrt(math.fsum(v*v for v in x) / len(x))


def cosine(x, y):
    assert len(x) == len(y) and x
    rx, ry = rms(x), rms(y)
    if min(rx, ry) < 1e-10:
        return 0.0
    return math.fsum(a*b for a, b in zip(x, y)) / (len(x)*rx*ry)


def calculate(b, e, other_es, solo_b, solo_e, lag):
    rb, re = rms(b), rms(e)
    shift = lag % len(e)
    rotated = e[-shift:] + e[:-shift] if shift else e[:]
    sync = cosine(b, e)
    shifted = cosine(b, rotated)
    excess = sync - shifted
    other = max(cosine(b, x) for x in other_es)
    ratio_b = rb / max(rms(solo_b), 1e-12)
    ratio_e = re / max(rms(solo_e), 1e-12)
    aligned = int(min(rb, re) >= 1e-10 and excess >= .30 and sync > other)
    large = int(min(rb, re) >= .10 and excess >= .30)
    return (rb, re, sync, shifted, excess, other, ratio_b, ratio_e, aligned, large)


def verify():
    with np.load(ROOT/'s52-tracks.npz', allow_pickle=False) as data:
        tracks, patch, ticks, targets = (data[k] for k in ('tracks', 'patch', 'ticks', 'targets'))
    assert tracks.shape == (24, 2, 8, 2, 6, 459) and tracks.dtype == np.float64
    assert patch.shape == (24, 2, 2, 2, 2, 2, 459) and patch.dtype == np.float64
    assert ticks.shape == (2, 459) and ticks.dtype == np.int64
    assert targets.shape == (24, 5) and targets.dtype == np.int64
    assert np.isfinite(tracks).all() and np.isfinite(patch).all()
    with (ROOT/'s52-measures.csv').open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        assert tuple(reader.fieldnames) == FIELDS
        rows = list(reader)
    assert len(rows) == 1728
    observed = {}
    for row in rows:
        key = (int(row['draw']), row['policy'], row['effect'], row['region'])
        assert key not in observed, ('Duplicate', key)
        observed[key] = row
    all_effects = [[effects(tracks[d, p], patch[d, p]) for p in range(2)] for d in range(24)]
    tails = [tail_indices(ticks, targets[d]) for d in range(24)]
    checked, largest = set(), 0.0
    for p, policy in enumerate(('Matched', 'Raw')):
        for effect in EFFECTS:
            for region, lag in (('Full', 217), ('Tail', 30)):
                indices = [list(range(12, 447)) if region == 'Full' else tails[d] for d in range(24)]
                series = [[[all_effects[d][p][r][effect][i] for i in indices[d]]
                           for r in range(2)] for d in range(24)]
                solos = [[[all_effects[d][p][r]['Solo'][i] for i in indices[d]]
                          for r in range(2)] for d in range(24)]
                for d in range(24):
                    key = (d, policy, effect, region)
                    row = observed[key]
                    result = calculate(series[d][0], series[d][1],
                                       [series[j][1] for j in range(24) if j != d],
                                       solos[d][0], solos[d][1], lag)
                    for name, expected in zip(FIELDS[4:12], result[:8]):
                        actual = float(row[name])
                        delta = abs(actual-expected)
                        assert math.isfinite(actual) and delta <= 1e-9, (key, name, actual, expected)
                        largest = max(largest, delta)
                    for name, expected in zip(FIELDS[12:], result[8:]):
                        assert row[name] in ('0', '1') and int(row[name]) == expected, (key, name)
                    checked.add(key)
    assert checked == set(observed)
    print(f'PASS: {len(checked)} rows; maximum absolute difference {largest:.3g}')


def toy():
    ticks = np.array([np.arange(459)*88200]*2, dtype=np.int64)
    assert tail_indices(ticks, [20, 40, 60, 80, 100]) == [j for t in (20, 40, 60, 80, 100) for j in range(t, t+15)]
    ticks[:, 20] = ticks[:, 21]
    assert tail_indices(ticks, [21]*5)[0] == 20
    raw = np.zeros((8, 2, 6, 459), dtype=np.float64)
    for i, value in enumerate((8., 4., -2., 1.)):
        raw[2*i+1, :, 0, :] = value
    patch = np.zeros((2, 2, 2, 2, 459), dtype=np.float64)
    for m, values in enumerate(((5., 3.), (7., -1.))):
        for a, value in enumerate(values):
            patch[m, a, 1, :, :] = value
    e = effects(raw, patch)[0]
    sd = float(np.std(raw[:, 0, 0, :]))
    for name, expected in dict(Local=8, Early=4, Late=-2, Solo=1, LocalGap=3.5,
                               EarlyGap=1.5, LateGap=-1.5, Remote=3, CoreIn=2,
                               CoreOut=1, CoreWithIn=1.5, CoreWithOut=2.5,
                               CoreCross=.25, WideIn=3, WideOut=-1,
                               WideWithIn=.5, WideWithOut=4.5, WideCross=.75).items():
        assert abs(e[name][0]*sd - expected) < 1e-12, name
    b = [1., 0., 0., 0., 0.]
    zero = [0.]*5
    r = calculate(b, b, [zero]*23, b, b, 2)
    assert r[2:] == (1., 0., 1., 0., 1., 1., 1, 1)
    r = calculate(b, [0., 0., 0., 1., 0.], [zero]*23, b, b, 2)
    assert r[2:5] == (0., 1., -1.)
    r = calculate(b, b, [zero]*22+[b], b, b, 2)
    assert r[5] == 1. and r[-2:] == (0, 1)
    r = calculate(b, [-x for x in b], [zero]*23, b, b, 2)
    assert r[2] == -1. and r[-2:] == (0, 0)
    assert calculate([1e-11]*5, b, [zero]*23, b, b, 2)[2:6] == (0., 0., 0., 0.)
    print('PASS: synthetic contrasts, mask labels, clocks, direction, thresholds and other scenes')


if __name__ == '__main__':
    if sys.argv[1:] == ['--toy']:
        toy()
    elif not sys.argv[1:]:
        verify()
    else:
        raise SystemExit('Usage: s52_verify.py [--toy]')
