"""Independent scalar S51 verifier; --toy performs manufactured checks only."""
import csv
import json
import math
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
AXES = ('C', 'A', 'H', 'L', 'R', 'O')
STATES = ('Local', 'Early', 'Late', 'Solo')
EFFECTS = STATES + ('LocalGap', 'EarlyGap', 'LateGap', 'LEarly', 'LLate', 'Remote')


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
    for state in STATES[:3]:
        result[state+'Gap'] = [(a-b)/2 for a, b in zip(result[state], result['Solo'])]
    for name, left, right in (('LEarly', 'Local', 'Early'), ('LLate', 'Local', 'Late'), ('Remote', 'Early', 'Late')):
        result[name] = [(a-b)/2 for a, b in zip(result[left], result[right])]
    return result


def cosine(x, y):
    assert len(x) == len(y) and len(x) > 0
    nx = math.sqrt(math.fsum(v*v for v in x))
    ny = math.sqrt(math.fsum(v*v for v in y))
    return 0.0 if min(nx, ny) < 1e-10 else math.fsum(a*b for a, b in zip(x, y))/(nx*ny)


def prediction_metrics(b, e, solo_b, solo_e, shift):
    n = len(b)
    assert n > 0 and all(len(v) == n for v in (e, solo_b, solo_e))
    gains, excesses = [], []
    for x, y in ((b, solo_e), (e, solo_b)):
        gain = 1 - math.fsum((a-c)**2 for a, c in zip(x, y))/max(math.fsum(a*a for a in x), 1e-12)
        lag = shift % n
        rotated = list(y[n-lag:]) + list(y[:n-lag]) if lag else list(y)
        gains.append(gain)
        excesses.append(cosine(x, y)-cosine(x, rotated))
    shared = math.fsum(a*c for a, c in zip(b, e))/n
    q = (1 - math.fsum((a-c)*(d-f) for a, c, d, f in zip(b, solo_b, e, solo_e)) /
         (n*max(shared, 1e-12))) if shared >= .01 else 0.0
    forecast = int(all(g > 0 for g in gains) and all(v >= .30 for v in excesses))
    return (*gains, *excesses, shared, q, forecast)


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
    with np.load(ROOT/'s51-tracks.npz', allow_pickle=False) as data:
        tracks, ticks, targets = data['tracks'], data['ticks'], data['targets']
    assert tracks.shape == (24, 2, 8, 2, 6, 459) and tracks.dtype == np.float64
    assert ticks.shape == (2, 459) and ticks.dtype == np.int64
    assert targets.shape == (24, 5) and targets.dtype == np.int64
    assert np.isfinite(tracks).all()
    with (ROOT/'s51-measures.csv').open(newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ['draw','policy','axis','effect','region',
                                     'rms_B','rms_E','sync','shift','excess','hit']
        records = list(reader)
    assert len(records) == 5760
    observed = {}
    for row in records:
        key = (int(row['draw']), row['policy'], row['axis'], row['effect'], row['region'])
        assert key not in observed, ('Duplicate', key)
        observed[key] = row
    with (ROOT/'s51-predictions.csv').open(newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ['draw','policy','axis','source','state','region',
                                     'gain_B','gain_E','excess_B','excess_E','shared','q','forecast']
        prediction_rows = list(reader)
    assert len(prediction_rows) == 1728
    predictions = {}
    for row in prediction_rows:
        key = (int(row['draw']), row['policy'], row['axis'], row['source'], row['state'], row['region'])
        assert key not in predictions, ('Duplicate prediction', key)
        predictions[key] = row
    largest = 0.0
    checked = set()
    prediction_checked = set()
    for d in range(24):
        tail = tail_indices(ticks, targets[d])
        for p, policy in enumerate(('Matched', 'Raw')):
            axes = [build_axes(tracks[d, p, :, r, :, :], model) for r in range(2)]
            for axis in AXES:
                effects = [contrasts(x[axis]) for x in axes]
                if axis in ('C', 'R', 'O'):
                    for source, state in (('Solo', 'Local'), ('Solo', 'Early'), ('Solo', 'Late'),
                                          ('Early', 'Local'), ('Late', 'Local'), ('Early', 'Late')):
                        for region, indices, shift in [('Full', range(435), 217), ('Tail', tail, 30)]:
                            key = (d, policy, axis, source, state, region)
                            prediction_checked.add(key)
                            row = predictions[key]
                            b, e = [[part[state][i] for i in indices] for part in effects]
                            solo_b, solo_e = [[part[source][i] for i in indices] for part in effects]
                            result = prediction_metrics(b, e, solo_b, solo_e, shift)
                            for name, expected in zip(('gain_B','gain_E','excess_B','excess_E','shared','q'), result):
                                actual = float(row[name])
                                delta = abs(actual-expected)
                                assert math.isfinite(actual) and delta < 1e-9, (key, name, actual, expected)
                                largest = max(largest, delta)
                            assert int(row['forecast']) == result[-1], (key, 'forecast')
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
    assert prediction_checked == set(predictions)
    print(f'PASS: {len(checked)} unique measure rows, {len(prediction_checked)} unique prediction rows; maximum absolute difference {largest:.3g}')


def toy():
    b = [1., 0., 0., 0., 0.]
    assert metrics(b, b, 2)[2:] == (1., 0., 1., 1)
    assert metrics(b, [-x for x in b], 2)[2:] == (-1., 0., -1., 0)
    # E has its pulse at 3: moving it forward by two wraps exactly to B.
    assert metrics(b, [0., 0., 0., 1., 0.], 2)[2:] == (0., 1., -1., 0)
    assert metrics([0.]*5, b, 2)[2:] == (0., 0., 0., 0)
    assert metrics([1e-11]*5, b, 2)[2:] == (0., 0., 0., 0)
    rows = [[7.], [15.], [12.], [16.], [-3.], [-5.], [9.], [10.]]
    assert contrasts(rows) == dict(Local=[8.], Early=[4.], Late=[-2.], Solo=[1.],
                                   LocalGap=[3.5], EarlyGap=[1.5], LateGap=[-1.5],
                                   LEarly=[2.], LLate=[5.], Remote=[3.])
    # Matching opposite receivers: positive gains, unshifted pulse, and positive forecast.
    p = prediction_metrics(b, b, b, b, 2)
    assert p == (1., 1., 1., 1., .2, 1., 1)
    # Sign inversion gives negative gains, negative excess and rejects forecast.
    p = prediction_metrics(b, b, [-v for v in b], [-v for v in b], 2)
    assert p == (-3., -3., -1., -1., .2, -3., 0)
    # Receiver crossing is intentional: unequal examples detect accidental same-side pairing.
    p = prediction_metrics(b, [2*v for v in b], [2*v for v in b], b, 2)
    assert p[0] == 1. and p[1] == 1. and p[-1] == 1
    # Zero denominator uses 1e-12; zero vectors have zero cosine.
    p = prediction_metrics([0.]*5, [0.]*5, b, b, 2)
    assert p[0] == 1.-1e12 and p[1] == 1.-1e12 and p[2:6] == (0., 0., 0., 0.)
    assert cosine([1e-11], [1.]) == 0.
    # Exactly .01 activates q; negative or sub-threshold shared returns zero.
    p = prediction_metrics([.1], [.1], [0.], [0.], 1)
    assert abs(p[5]) < 1e-12
    assert prediction_metrics([.09], [.1], [0.], [0.], 1)[5] == 0.
    assert prediction_metrics([1.], [-1.], [0.], [0.], 1)[5] == 0.
    # Positive rotation wraps, including shifts equal to or larger than length.
    y = [0., 0., 0., 1., 0.]
    p = prediction_metrics(b, b, y, y, 2)
    assert p[2:4] == (-1., -1.) and p[-1] == 0
    assert prediction_metrics(b, b, b, b, 5)[2:4] == (0., 0.)
    assert prediction_metrics(b, b, b, b, 7)[2:4] == (1., 1.)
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
    print('PASS: manufactured polarity, lag, state contrasts, predictions, zero/near-zero cosine, normalization, regression, tail/tie checks')


if __name__ == '__main__':
    if sys.argv[1:] == ['--toy']:
        toy()
    elif not sys.argv[1:]:
        verify()
    else:
        raise SystemExit('Usage: s51_verify.py [--toy]')
