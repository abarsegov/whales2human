"""Independent scalar S46 artifact verifier; no output files are written."""
import argparse
import csv
import math
from pathlib import Path

import numpy as np

CONTEXTS = ('Solo', 'Fast', 'Base', 'Slow', 'Irregular')
VIEWS = ('B', 'E')
AXES = ('C', 'Z', 'S', 'U', 'H', 'A')
LAGS = tuple(range(-5, 15))


def closest(ticks, target):
    # Explicit integer arithmetic: never round clocks through float64.
    frame = min(range(len(ticks)), key=lambda i: (abs(int(ticks[i])-int(target)), i))
    if abs(int(ticks[frame])-int(target)) > 12288000:
        raise ValueError('Target clock error exceeds half-frame')
    return frame


def curve(tracks, ticks, targets, draw, context, view, axis):
    frames = [closest(ticks[view], int(t)*88200) for t in targets[draw]]
    if any(i+LAGS[0] < 0 or i+LAGS[-1] >= tracks.shape[-1] for i in frames):
        raise ValueError('Lag window outside crop')
    return tuple(math.fsum(float(tracks[draw, context, 1, view, axis, i+k]) -
                           float(tracks[draw, context, 0, view, axis, i+k])
                           for i in frames)/len(frames) for k in LAGS)


def statistics(values, solo):
    amplitude = max(values)
    peak = LAGS[values.index(amplitude)]
    reference = math.sqrt(math.fsum(x*x for x in values[:4])/4)
    difference = math.sqrt(math.fsum((x-y)**2 for x, y in zip(values, solo))/
                           max(math.fsum(y*y for y in solo), 1e-24))
    return (peak, amplitude, values[LAGS.index(7)], reference,
            amplitude/max(reference, 1e-12), difference)


def table(path, header, key_count):
    result = {}
    with path.open(newline='', encoding='utf-8') as source:
        reader = csv.reader(source)
        if next(reader, None) != list(header):
            raise ValueError(f'{path.name}: incorrect columns')
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f'{path.name}: incorrect field count')
            key = (int(row[0]), *row[1:key_count])
            if key_count == 5:
                key = (*key[:4], int(key[4]))
            if key in result:
                raise ValueError(f'{path.name}: duplicate key {key}')
            values = tuple(float(x) for x in row[key_count:])
            if not all(math.isfinite(x) for x in values):
                raise ValueError(f'{path.name}: nonfinite value')
            result[key] = values
    return result


def compare(actual, expected, name):
    if actual.keys() != expected.keys():
        raise ValueError(f'{name}: incorrect or incomplete keys')
    maximum = 0.0
    for key, wanted in expected.items():
        for observed, value in zip(actual[key], wanted):
            error = abs(observed-value)/max(1.0, abs(value))
            maximum = max(maximum, error)
            if error > 1e-9:
                raise ValueError(f'{name}: numerical mismatch at {key}')
    return maximum


def verify(directory):
    with np.load(directory/'s46-tracks.npz', allow_pickle=False) as archive:
        tracks, ticks, targets = (archive[name] for name in ('tracks', 'ticks', 'targets'))
    if tracks.dtype != np.float64 or tracks.shape != (24, 5, 2, 2, 6, 459):
        raise ValueError('Incorrect tracks dtype or shape')
    if ticks.dtype != np.int64 or ticks.shape != (2, 459):
        raise ValueError('Incorrect ticks dtype or shape')
    if targets.dtype != np.int64 or targets.shape != (24, 5):
        raise ValueError('Incorrect targets dtype or shape')
    if not np.isfinite(tracks).all():
        raise ValueError('Nonfinite tracks')
    for view in range(2):
        if any(int(ticks[view, i+1])-int(ticks[view, i]) != 24576000 for i in range(458)):
            raise ValueError('Incorrect clock step')
    if any(int(ticks[0, i])-int(ticks[1, i]) != 3000000 for i in range(459)):
        raise ValueError('Incorrect B clock offset')
    profiles, peaks = {}, {}
    for d in range(24):
        for v, view in enumerate(VIEWS):
            for a, axis in enumerate(AXES):
                solo = curve(tracks, ticks, targets, d, 0, v, a)
                for c, context in enumerate(CONTEXTS):
                    values = curve(tracks, ticks, targets, d, c, v, a)
                    key = (d, context, view, axis)
                    profiles.update({(*key, k): (value,) for k, value in zip(LAGS, values)})
                    peaks[key] = statistics(values, solo)
    p = table(directory/'s46-profiles.csv', ('draw','context','view','axis','lag','delta'), 5)
    q = table(directory/'s46-peaks.csv', ('draw','context','view','axis','peak','amplitude','amplitude7','reference','prominence','difference'), 4)
    ep = compare(p, profiles, 'profiles')
    eq = compare(q, peaks, 'peaks')
    print(f'PASS scalar verification: {len(p)} profile rows, {len(q)} peak rows; max normalized errors {ep:.3g}, {eq:.3g}')


def toy():
    ticks = np.stack((np.arange(459, dtype=np.int64)*24576000+3000000,
                      np.arange(459, dtype=np.int64)*24576000))
    assert closest(ticks[1], 10*24576000+12288000) == 10
    assert closest(ticks[0], 10*24576000+12288000+1) == 10
    assert closest(ticks[1], 10*24576000+12288000+1) == 11
    targets = np.array([[6000, 12000, 18000, 24000, 30000]], dtype=np.int64)
    tracks = np.zeros((1, 5, 2, 2, 6, 459), dtype=np.float64)
    for v in range(2):
        for frame in range(459):
            tracks[0, 0, 0, v, 0, frame] = 1000+frame
            tracks[0, 0, 1, v, 0, frame] = 1000+frame-2
        for t in targets[0]:
            i = closest(ticks[v], int(t)*88200)
            tracks[0, 0, 1, v, 0, i+7] += 9
        values = curve(tracks, ticks, targets, 0, 0, v, 0)
        assert values == tuple(7.0 if k == 7 else -2.0 for k in LAGS)
        assert statistics(values, values) == (7, 7.0, 7.0, 2.0, 3.5, 0.0)
    tied = tuple(4.0 if k in (2, 7) else 0.0 for k in LAGS)
    assert statistics(tied, tied)[0] == 2
    assert statistics(tuple(0.0 for _ in LAGS), tuple(0.0 for _ in LAGS)) == (-5,0,0,0,0,0)
    try:
        curve(tracks, ticks, np.zeros((1,5), dtype=np.int64), 0, 0, 1, 0)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid crop was accepted')
    print('PASS toy: sign, earlier clock tie, B/E clock offset, paired crops, lag 7, peak tie, zero floor, crop rejection')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy', action='store_true')
    args = parser.parse_args()
    try:
        toy() if args.toy else verify(Path(__file__).resolve().parent)
    except (ValueError, KeyError, OSError, AssertionError) as error:
        raise SystemExit(f'FAIL: {error}') from error
