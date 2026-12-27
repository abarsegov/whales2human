"""Independent S59 peak/clock/interval audit. --toy reads no study data."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s56_detector import retained_peaks
from s58_verify import grid, matches_fine, offset

ARMS = ('H0', 'H1', 'E0', 'E1', 'B')
CASES = ('Binary', 'PhaseBits', 'Uniform', 'Oscillator', 'Permuted',
         'OnGrid', 'Ambiguous', 'Shuffle', 'Noise')
VIEWS = ('A', 'B', 'E', 'F')
WINDOW = 800 * 88200
LIMIT = 560 * 88200


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ints(values):
    return type(values) is list and all(type(x) is int for x in values)


def increasing(values):
    return all(a < b for a, b in zip(values, values[1:]))


def energy_peaks(track, ticks):
    threshold = 4 * np.mean(track, dtype=np.float64)
    candidates = [int(i) for i in np.flatnonzero(track >= threshold)]
    kept = []
    for i in sorted(candidates, key=lambda p: (-track[p], p)):
        if all(abs(int(ticks[i])-int(ticks[j])) > WINDOW for j in kept):
            kept.append(i)
    return sorted(kept)


def scene_metrics(truth, actual):
    """Use actual predicted integer ticks, with Python integer accumulation."""
    require(len(truth) == 36, 'scene must contain 36 tracks')
    complete = True
    quiet = True
    n = error = 0
    for item in truth:
        found = actual[item['row']]
        if item['case'] == 'Noise':
            quiet = quiet and not found
            continue
        expected = [s * 88200 for s in item['samples']]
        good = (len(found) == len(expected) and
                all(abs(a-b) <= LIMIT for a,b in zip(found, expected)))
        complete = complete and good
        if good:
            n += max(0, len(expected)-1)
            error += sum(abs((b-a)-(d-c)) for a,b,c,d in
                         zip(found, found[1:], expected, expected[1:]))
    return int(complete), int(quiet), n if complete else -1, error if complete else -1


def load(path):
    with path.open(encoding='utf-8') as stream:
        return json.load(stream)


def verify(bank_path, native_path, predictions_path, truth_path, intervals_path):
    with np.load(bank_path, allow_pickle=False) as bank:
        require(set(bank.files) == {'tracks', 'ticks'}, 'bank array keys')
        tracks, ticks = bank['tracks'], bank['ticks']
    require(tracks.shape == (864, 2, 459) and tracks.dtype == np.float64,
            'bank track shape/dtype')
    require(ticks.shape == (864, 459) and ticks.dtype == np.int64,
            'bank tick shape/dtype')
    require(np.isfinite(tracks).all(), 'nonfinite track')
    truth = load(truth_path)
    require(type(truth) is list and len(truth) == 864, 'truth count')
    rows, identities = set(), set()
    scenes = {d: [] for d in range(24)}
    for item in truth:
        require(type(item) is dict and set(item) ==
                {'row','draw','case','view','samples','offset','labels'}, 'truth fields')
        row, draw, case, view = (item[k] for k in ('row','draw','case','view'))
        require(type(row) is int and 0 <= row < 864 and row not in rows, 'truth row')
        require(type(draw) is int and 0 <= draw < 24 and type(case) is str and
                case in CASES and type(view) is str and view in VIEWS, 'truth identity')
        require((draw,case,view) not in identities, 'duplicate truth identity')
        rows.add(row)
        identities.add((draw,case,view))
        require(ints(item['samples']) and increasing(item['samples']), 'truth sample ticks')
        require((case == 'Noise') == (len(item['samples']) == 0), 'truth event presence')
        require(np.array_equal(ticks[row], grid(view)), f'clock row {row}')
        scenes[draw].append(item)
    require(rows == set(range(864)) and identities ==
            {(d,c,v) for d in range(24) for c in CASES for v in VIEWS}, 'truth coverage')
    native = load(native_path)
    require(type(native) is list and len(native) == 864 and
            all(ints(v) and increasing(v) for v in native), 'native times')
    predictions = load(predictions_path)
    require(type(predictions) is list and len(predictions) == 4320, 'prediction count')
    actual = {arm: {} for arm in ARMS}
    refined = allowances = 0
    for item in predictions:
        require(type(item) is dict and set(item) ==
                {'row','arm','times','period','call','flat','score'}, 'prediction fields')
        row, arm, times = (item[k] for k in ('row','arm','times'))
        require(type(row) is int and 0 <= row < 864 and type(arm) is str and arm in ARMS,
                'prediction identity')
        require(row not in actual[arm], 'duplicate prediction')
        require(ints(times) and increasing(times), 'prediction times')
        actual[arm][row] = times
        if arm == 'B':
            require(times == native[row], f'native mismatch row {row}')
            continue
        track = tracks[row, 0 if arm[0] == 'H' else 1]
        peaks = (retained_peaks if arm[0] == 'H' else energy_peaks)(track, ticks[row])
        require(len(times) == len(peaks), f'peak count row {row}/{arm}')
        if arm[1] == '0':
            require(times == [int(ticks[row,p]) for p in peaks], f'coarse row {row}/{arm}')
        else:
            for p, time in zip(peaks, times):
                good, near = matches_fine(track, ticks[row], p, time)
                require(good, f'fine row {row}/{arm} peak {p}')
                refined += 1
                allowances += int(near)
    require(all(set(v) == set(range(864)) for v in actual.values()), 'prediction coverage')
    seen = set()
    with intervals_path.open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ['draw','arm','complete','quiet','n','error'], 'interval columns')
        for item in reader:
            require(set(item) == set(reader.fieldnames) and None not in item.values(), 'interval fields')
            draw, arm = int(item['draw']), item['arm']
            require(0 <= draw < 24 and arm in ARMS and (draw,arm) not in seen, 'interval identity')
            seen.add((draw,arm))
            observed = tuple(int(item[k]) for k in ('complete','quiet','n','error'))
            require(observed == scene_metrics(scenes[draw], actual[arm]), f'interval draw {draw}/{arm}')
    require(seen == {(d,a) for d in range(24) for a in ARMS}, 'interval coverage')
    print(f'PASS: 864 clocks, 4320 peak lists, 120 intervals; {refined} refined peaks, {allowances} half-tick allowances')


def toy():
    ticks = np.array([0,WINDOW,WINDOW+1,2*WINDOW+1] +
                     [10*WINDOW+i for i in range(16)], dtype=np.int64)
    x = np.zeros(20)
    x[:4] = [10,10,10,10]
    require(energy_peaks(x,ticks) == [0,2], 'energy ties and inclusive suppression')
    x = np.array([4.,0.,0.,0.])
    require(energy_peaks(x,np.arange(4)*WINDOW) == [0], 'energy threshold equality')
    # Literal >= threshold intentionally retains zero-track candidates.
    require(energy_peaks(np.zeros(2),np.array([0,WINDOW+1])) == [0,1], 'zero threshold')
    curve = 3-(np.arange(-1,2,dtype=float)-.25)**2
    fine = 24576000+round(offset(curve,1)[0])
    require(matches_fine(curve,np.arange(3)*24576000,1,fine)[0], 'fine vertex')
    require(not matches_fine(curve,np.arange(3)*24576000,1,fine+2)[0], 'fine tamper')
    truth = [{'row':r,'case':'Noise' if r>=32 else 'Binary','samples':[] if r>=32 else [1000,3000,5000]}
             for r in range(36)]
    actual = {r:[] if r>=32 else [88200000,264600000+LIMIT,441000000] for r in range(36)}
    require(scene_metrics(truth,actual) == (1,1,64,64*LIMIT), 'interval absolute errors')
    actual[32] = [1]
    require(scene_metrics(truth,actual) == (1,0,64,64*LIMIT), 'quiet independent')
    actual[0][1] += 1
    require(scene_metrics(truth,actual) == (0,0,-1,-1), 'timing tolerance')
    actual[0] = []
    require(scene_metrics(truth,actual) == (0,0,-1,-1), 'missing event')
    print('PASS: manufactured threshold/suppression, vertex, interval, quiet and tolerance checks')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    parser.add_argument('--toy', action='store_true')
    for name, suffix in [('bank','npz'),('native','json'),('predictions','json'),('truth','json'),('intervals','csv')]:
        parser.add_argument('--'+name,type=Path,default=here/f's59-{name}.{suffix}')
    args = parser.parse_args()
    try:
        if args.toy:
            toy()
        else:
            verify(args.bank,args.native,args.predictions,args.truth,args.intervals)
        return 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError, csv.Error) as exc:
        print(f'FAIL: {exc}',file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
