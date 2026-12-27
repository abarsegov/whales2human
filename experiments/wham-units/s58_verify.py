"""Independent S58 artifact audit; --toy reads no study artifacts."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import sys

import numpy as np

# Isolated Python excludes the script directory from its import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from s56_detector import retained_peaks

STEP = 24576000
CASES = ('ShortX', 'ShortY', 'LongX', 'LongY', 'Noise')
VIEWS = ('A', 'B', 'E', 'F')


def integer(x):
    return type(x) is int


def require(ok, message):
    if not ok:
        raise ValueError(message)


def offset(track, p):
    """Exact binary-input vertex from the left and right first differences.

    Return exact offset and a conservatively bounded, capped half-tick
    neighbourhood for accepting alternate floating-point evaluation orders.
    """
    if p == 0 or p == len(track) - 1:
        return Fraction(0), 0.0
    left, center, right = map(float, track[p-1:p+2])
    if left > center or right > center:
        return Fraction(0), 0.0
    l, c, r = map(Fraction.from_float, (left, center, right))
    rise, fall = c-l, c-r
    curvature = rise + fall
    if curvature <= 0:
        return Fraction(0), 0.0
    value = Fraction(STEP, 2) * (rise-fall) / curvature
    # Exact rational recomputation establishes the true half-tick distance.
    # Cap the permitted neighbourhood even for ill-conditioned amplitudes.
    amplitude_error = sum(math.ulp(v) for v in (left, center, right))
    curvature_float = float(curvature)
    tolerance = min(1e-6, 8 * STEP * amplitude_error / curvature_float
                    + 8 * math.ulp(float(value)))
    return value, tolerance


def matches_fine(track, ticks, p, actual):
    value, tolerance = offset(track, p)
    expected = int(ticks[p]) + round(value)
    if actual == expected:
        return True, False
    if abs(actual - expected) != 1 or tolerance == 0:
        return False, False
    lower = value.numerator // value.denominator
    distance = abs(value - Fraction(2*lower+1, 2))
    neighbours = {int(ticks[p])+lower, int(ticks[p])+lower+1}
    accepted = actual in neighbours and distance <= Fraction.from_float(tolerance)
    return accepted, accepted


def grid(view):
    origin = 16000 if view in ('A', 'B') else 9000
    raw = origin * 88200 + np.arange(768, 575*1536, 1536, dtype=np.int64)*16000
    return raw[(raw >= 32000*88200) & (raw < 160000*88200)][-459:]


def schedule(draw, case):
    if case == 'Noise':
        return []
    rng = np.random.default_rng([26122758, draw, 0])
    start = int(rng.integers(35000, 36501))
    anchors = start + np.r_[0, np.cumsum(rng.integers(3000, 4001, 29))]
    signs = np.random.default_rng([26122758, draw, 1]).permutation(np.repeat([-1, 1], 15))
    return (anchors + (32 if case.endswith('Y') else -32)*signs).tolist()


def read_json(path):
    with path.open(encoding='utf-8') as handle:
        return json.load(handle)


def verify(bank_path, predictions_path, truth_path):
    with np.load(bank_path, allow_pickle=False) as bank:
        require(set(bank.files) == {'tracks', 'ticks'}, 'unexpected bank arrays')
        tracks, ticks = bank['tracks'], bank['ticks']
    require(tracks.shape == (480, 2, 459) and tracks.dtype == np.float64,
            'tracks shape/dtype mismatch')
    require(ticks.shape == (480, 459) and ticks.dtype == np.int64,
            'ticks shape/dtype mismatch')
    require(np.isfinite(tracks).all(), 'nonfinite tracks')
    truth = read_json(truth_path)
    require(type(truth) is list and len(truth) == 480, 'truth must have 480 rows')
    rows, combinations = set(), set()
    for item in truth:
        require(type(item) is dict and set(item) == {'row','draw','case','view','samples'},
                'unexpected truth fields')
        row, draw, case, view = (item[k] for k in ('row','draw','case','view'))
        require(integer(row) and 0 <= row < 480 and row not in rows, 'invalid/duplicate truth row')
        require(integer(draw) and 0 <= draw < 24 and case in CASES and view in VIEWS,
                f'row {row}: invalid truth identity')
        key = draw, case, view
        require(key not in combinations, f'row {row}: duplicate truth identity')
        rows.add(row)
        combinations.add(key)
        samples = item['samples']
        require(type(samples) is list and all(integer(v) for v in samples),
                f'row {row}: noninteger samples')
        require(samples == schedule(draw, case), f'row {row}: sample schedule mismatch')
        require(all(a < b for a,b in zip(samples, samples[1:])), f'row {row}: unsorted samples')
        require(np.array_equal(ticks[row], grid(view)), f'row {row}: clock grid mismatch')
    require(rows == set(range(480)), 'truth row set mismatch')
    require(combinations == {(d,c,v) for d in range(24) for c in CASES for v in VIEWS},
            'truth identity set mismatch')
    predictions = read_json(predictions_path)
    require(type(predictions) is list and len(predictions) == 960, 'predictions must have 960 rows')
    seen = set()
    total = near_half = 0
    for item in predictions:
        require(type(item) is dict and set(item) == {'row','arm','peaks','fine'},
                'unexpected prediction fields')
        row, arm = item['row'], item['arm']
        require(integer(row) and 0 <= row < 480 and type(arm) is str and arm in ('H','A'),
                'invalid prediction identity')
        require((row,arm) not in seen, f'row {row}/{arm}: duplicate prediction')
        seen.add((row,arm))
        peaks, fine = item['peaks'], item['fine']
        require(type(peaks) is list and all(integer(v) for v in peaks), 'noninteger peaks')
        require(type(fine) is list and all(integer(v) for v in fine), 'noninteger fine ticks')
        track = tracks[row, 0 if arm == 'H' else 1]
        require(peaks == retained_peaks(track, ticks[row]), f'row {row}/{arm}: coarse mismatch')
        require(len(fine) == len(peaks), f'row {row}/{arm}: fine count mismatch')
        for p, actual in zip(peaks, fine):
            good, tolerated = matches_fine(track, ticks[row], p, actual)
            require(good, f'row {row}/{arm} peak {p}: fine mismatch')
            total += 1
            near_half += int(tolerated)
    require(seen == {(r,a) for r in range(480) for a in ('H','A')}, 'prediction set mismatch')
    print(f'PASS: 480 truth rows, 960 predictions, {total} refined peaks; {near_half} near-half allowances')


def toy():
    ticks = np.arange(3, dtype=np.int64)*STEP
    symmetric = np.array([1., 2., 1.])
    require(offset(symmetric, 1)[0] == 0, 'symmetric toy')
    require(offset(symmetric, 0)[0] == 0 and offset(symmetric, 2)[0] == 0, 'border toy')
    for values in ([1.,1.,1.], [2.,1.,0.], [0.,1.,2.]):
        require(offset(np.array(values), 1)[0] == 0, 'invalid toy')
    parabola = 3 - (np.arange(-1,2, dtype=float)-.25)**2
    require(offset(parabola, 1)[0] == STEP//4, 'parabola toy')
    require(matches_fine(parabola, ticks, 1, STEP+STEP//4) == (True,False), 'fine toy')
    require(not matches_fine(parabola, ticks, 1, STEP+STEP//4+1)[0], 'reject offset toy')
    # Construct exactly representable amplitudes giving a half-tick offset.
    half = np.array([0., float(STEP+1), 2.])
    require(offset(half, 1)[0] == Fraction(1,2), 'half toy')
    require(round(offset(half,1)[0]) == 0, 'ties-even toy')
    require(matches_fine(half,ticks,1,STEP+1) == (True,True), 'half allowance toy')
    require(not matches_fine(half,ticks,1,STEP-1)[0], 'wrong half neighbour toy')
    print('PASS: fabricated vertex, invalid/border, exact rounding and half-tick checks')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--bank', type=Path, default=here/'s58-bank.npz')
    parser.add_argument('--predictions', type=Path, default=here/'s58-predictions.json')
    parser.add_argument('--truth', type=Path, default=here/'s58-truth.json')
    args = parser.parse_args()
    try:
        if args.toy:
            toy()
        else:
            verify(args.bank, args.predictions, args.truth)
        return 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
