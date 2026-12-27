"""Independent scalar S48 verifier; --toy performs manufactured checks only."""
import csv
import json
import math
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
AXES = ('C', 'A', 'H', 'L', 'R', 'O')
STATES = ('Local', 'Early', 'Late', 'Absent')
EFFECTS = STATES + ('LEarly', 'LLate', 'LAbsent', 'Remote')


def normalize(values):
    flat = [float(x) for row in values for x in row]
    mean = math.fsum(flat) / len(flat)
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in flat) / len(flat))
    assert sd > 1e-12 and math.isfinite(sd), 'Degenerate normalization'
    return [[(float(x) - mean) / sd for x in row] for row in values]


def predict(rows, model):
    assert all(len(model[k]) == 25 for k in ('mean', 'sd', 'beta'))
    assert all(float(x) > 0 for x in model['sd'])
    return [[float(model['intercept']) + math.fsum(
        (row[t + j - 12] - float(model['mean'][j])) *
        float(model['beta'][j]) / float(model['sd'][j])
        for j in range(25)) for t in range(12, 447)] for row in rows]


def build_axes(raw, model):
    # raw is edit, axis, time; normalize over edit and time together.
    c = normalize(raw[:, 0, :])
    a = normalize(raw[:, 5, :])
    h = normalize(raw[:, 4, :])
    latent = predict(a, model)
    own_c = [normalize([row])[0] for row in raw[:, 0, :]]
    own_a = [normalize([row])[0] for row in raw[:, 5, :]]
    own_l = predict(own_a, model)
    residual = [[c[v][t + 12] - latent[v][t] for t in range(435)] for v in range(8)]
    own = [[own_c[v][t + 12] - own_l[v][t] for t in range(435)] for v in range(8)]
    return dict(C=[x[12:447] for x in c], A=[x[12:447] for x in a],
                H=[x[12:447] for x in h], L=latent, R=residual, O=own)


def contrasts(rows):
    assert len(rows) == 8
    result = {state: [float(b)-float(a) for a, b in zip(rows[2*i], rows[2*i+1])]
              for i, state in enumerate(STATES)}
    for state in STATES[1:]:
        result['L'+state] = [(a-b)/2 for a, b in zip(result['Local'], result[state])]
    result['Remote'] = [(a-b)/2 for a, b in zip(result['Early'], result['Late'])]
    return result


def shape_metrics(local, other):
    assert len(local) == len(other) and len(local) > 0
    nl = math.sqrt(math.fsum(x*x for x in local))
    no = math.sqrt(math.fsum(x*x for x in other))
    relative = math.sqrt(math.fsum((x-y)**2 for x, y in zip(other, local))) / max(nl, 1e-12)
    cosine = 0.0 if min(nl, no) < 1e-10 else math.fsum(x*y for x, y in zip(other, local))/(nl*no)
    return relative, cosine, int(relative <= .30 and cosine >= .80)


def metrics(b, e, shift):
    n = len(b)
    assert n == len(e) and n > 0
    bb = math.fsum(x*x for x in b)
    ee = math.fsum(x*x for x in e)
    rb, re = math.sqrt(bb/n), math.sqrt(ee/n)
    if min(rb, re) < 1e-10:
        sync = shifted = 0.0
    else:
        denom = math.sqrt(bb*ee)
        sync = math.fsum(x*y for x, y in zip(b, e))/denom
        # Positive roll: final shift elements precede the original beginning.
        shift %= n
        rotated = list(e[n-shift:]) + list(e[:n-shift]) if shift else list(e)
        shifted = math.fsum(x*y for x, y in zip(b, rotated))/denom
    excess = sync-shifted
    return rb, re, sync, shifted, excess, int(min(rb, re) >= .10 and excess >= .30)


def tail_indices(ticks, targets):
    clock = [int(ticks[0, i]) + int(ticks[1, i]) for i in range(459)]
    selected = []
    for target in targets:
        sample_tick = 2 * int(target) * 88200
        start = min(range(459), key=lambda i: (abs(clock[i]-sample_tick), i))
        assert 12 <= start and start + 14 < 447, 'Tail outside valid centers'
        selected.extend(range(start-12, start-12+15))
    assert len(selected) == 75
    return selected


def verify():
    model = json.loads((ROOT/'s45-model.json').read_text())['L12']
    with np.load(ROOT/'s48-tracks.npz', allow_pickle=False) as data:
        tracks, ticks, targets = data['tracks'], data['ticks'], data['targets']
    assert tracks.shape == (24, 2, 8, 2, 6, 459) and tracks.dtype == np.float64
    assert ticks.shape == (2, 459) and ticks.dtype == np.int64
    assert targets.shape == (24, 5) and targets.dtype == np.int64
    assert np.isfinite(tracks).all()
    with (ROOT/'s48-measures.csv').open(newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ['draw','policy','axis','effect','region',
                                     'rms_B','rms_E','sync','shift','excess','hit']
        records = list(reader)
    assert len(records) == 4608
    observed = {}
    for row in records:
        key = (int(row['draw']), row['policy'], row['axis'], row['effect'], row['region'])
        assert key not in observed, ('Duplicate', key)
        observed[key] = row
    with (ROOT/'s48-shapes.csv').open(newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ['draw','policy','axis','state','region','view','relative','cosine','stable']
        shape_rows = list(reader)
    assert len(shape_rows) == 1152
    shapes = {}
    for row in shape_rows:
        key = (int(row['draw']), row['policy'], row['axis'], row['state'], row['region'], row['view'])
        assert key not in shapes, ('Duplicate shape', key)
        shapes[key] = row
    largest = 0.0
    checked = set()
    shape_checked = set()
    for d in range(24):
        tail = tail_indices(ticks, targets[d])
        for p, policy in enumerate(('Matched', 'Raw')):
            axes = [build_axes(tracks[d, p, :, r, :, :], model) for r in range(2)]
            for axis in AXES:
                effects = [contrasts(x[axis]) for x in axes]
                if axis in ('R', 'O'):
                    for state in STATES[1:]:
                        for region, indices in [('Full', range(435)), ('Tail', tail)]:
                            for receiver, view in enumerate(('B', 'E')):
                                key = (d, policy, axis, state, region, view)
                                shape_checked.add(key)
                                row = shapes[key]
                                local = [effects[receiver]['Local'][i] for i in indices]
                                other = [effects[receiver][state][i] for i in indices]
                                expected = shape_metrics(local, other)
                                for name, value in zip(('relative', 'cosine'), expected):
                                    actual = float(row[name])
                                    delta = abs(actual-value)
                                    assert math.isfinite(actual) and delta < 1e-9, (key, name, actual, value)
                                    largest = max(largest, delta)
                                assert int(row['stable']) == expected[-1], (key, 'stable')
                for effect in EFFECTS:
                    for region, indices, shift in [('Full', range(435), 217), ('Tail', tail, 30)]:
                        key = (d, policy, axis, effect, region)
                        checked.add(key)
                        row = observed[key]
                        b, e = [[part[effect][i] for i in indices] for part in effects]
                        result = metrics(b, e, shift)
                        for name, expected in zip(('rms_B','rms_E','sync','shift','excess'), result):
                            actual = float(row[name])
                            delta = abs(actual-expected)
                            assert math.isfinite(actual) and delta < 1e-9, (key, name, actual, expected)
                            largest = max(largest, delta)
                        assert int(row['hit']) == result[-1], (key, 'hit')
    assert checked == set(observed)
    assert shape_checked == set(shapes)
    print(f'PASS: {len(checked)} unique measure rows, {len(shape_checked)} unique shape rows; maximum absolute difference {largest:.3g}')


def toy():
    b = [1., 0., 0., 0., 0.]
    assert metrics(b, b, 2)[2:] == (1., 0., 1., 1)
    assert metrics(b, [-x for x in b], 2)[2:] == (-1., 0., -1., 0)
    # E has its pulse at 3: moving it forward by two wraps exactly to B.
    assert metrics(b, [0., 0., 0., 1., 0.], 2)[2:] == (0., 1., -1., 0)
    assert metrics([0.]*5, b, 2)[2:] == (0., 0., 0., 0)
    assert metrics([1e-11]*5, b, 2)[2:] == (0., 0., 0., 0)
    rows = [[7.], [15.], [12.], [16.], [-3.], [-5.], [9.], [10.]]
    assert contrasts(rows) == dict(Local=[8.], Early=[4.], Late=[-2.], Absent=[1.],
                                  LEarly=[2.], LLate=[5.], LAbsent=[3.5], Remote=[3.])
    assert shape_metrics(b, b) == (0., 1., 1)
    assert shape_metrics(b, [-x for x in b]) == (2., -1., 0)
    relative, cosine, stable = shape_metrics(b, [1.2, 0., 0., 0., 0.])
    assert abs(relative-.2) < 1e-12 and cosine == 1. and stable == 1
    assert shape_metrics([0.]*5, [0.]*5) == (0., 0., 0)
    assert shape_metrics([0.]*5, b) == (1e12, 0., 0)
    assert shape_metrics([1e-11], [1e-11]) == (0., 0., 0)
    assert shape_metrics([1.], [1.31])[-1] == 0
    base = [[float(v*100+t) for t in range(459)] for v in range(8)]
    z = normalize(base)
    flat = [x for row in z for x in row]
    assert abs(math.fsum(flat)) < 1e-10
    assert abs(math.fsum(x*x for x in flat)/len(flat)-1) < 1e-12
    model = dict(mean=[0.]*25, sd=[1.]*25, beta=[0.]*25, intercept=2.)
    model['beta'][12] = 3.
    prediction = predict(z, model)
    assert abs(prediction[2][100]-(2+3*z[2][112])) < 1e-12
    ticks = np.array([np.arange(459)*88200]*2, dtype=np.int64)
    ix = tail_indices(ticks, [20, 40, 60, 80, 100])
    assert ix == [j-12 for t in (20,40,60,80,100) for j in range(t,t+15)]
    ticks[:, 20] -= 88200
    ticks[:, 19] -= 88200
    # Earliest clock frame wins exact ties.
    ticks[:, 20] = ticks[:, 21]
    assert tail_indices(ticks, [21]*5)[0] == 8
    print('PASS: manufactured polarity, lag, local/remote contrasts, shape stability, zero/near-zero cosine, normalization, regression, tail/tie checks')


if __name__ == '__main__':
    if sys.argv[1:] == ['--toy']:
        toy()
    elif not sys.argv[1:]:
        verify()
    else:
        raise SystemExit('Usage: s48_verify.py [--toy]')
