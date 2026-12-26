"""Replay S28 results independently with python s28_check.py [directory]."""
import csv
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Assertions required. Run without -O.')
ARMS = ('H', 'HR', 'D', 'P')
CASES = ('Binary', 'Spread', 'Flat', 'Noise')
VIEWS = ('A', 'B', 'E')
TABLE = 'draw,case,view,arm,actual,peaks,matched,correct,changes,proposed,hits,oracle,timing,marked,switch'
SUMMARY = 'arm,case,timing,marked,switch,oracle,joint,flat_ok,noise_A,noise_B,noise_E,paired,passed'
DEN = 88200

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def read_csv(path, header):
    with path.open(newline='', encoding='utf-8') as f:
        require(f.readline().rstrip('\r\n') == header, f'{path.name}: header')
        return list(csv.reader(f, strict=True))

def truth(draw):
    r = np.random.default_rng(np.random.SeedSequence([26122728, draw, 0]))
    first = int(r.integers(640, 1920))
    centers = np.concatenate(([first], first + np.cumsum(r.integers(1280, 2561, size=200))))
    centers = centers[centers < 175360]
    r = np.random.default_rng(np.random.SeedSequence([26122728, draw, 4]))
    signs = 2 * r.integers(0, 2, size=len(centers)) - 1
    inside = (centers >= 96000) & (centers < 160000)
    return centers[inside], signs[inside]

def f1(hits, predicted, actual):
    return 1.0 if predicted + actual == 0 else 2.0 * hits / (predicted + actual)

def score(ticks, pred, case, draw):
    centers, signs = truth(draw)
    if case == 'Flat':
        signs = np.ones_like(signs)
    elif case == 'Noise':
        centers, signs = centers[:0], signs[:0]
    # Compare integer sample numerators: exact inclusive 50 ms and one frame.
    order = sorted(range(len(ticks)), key=lambda i: (-pred[i, 0], int(ticks[i])))
    chosen = []
    for i in order:
        if pred[i, 0] < 2:
            break
        if all(abs(int(ticks[i]) - int(ticks[j])) > 800 * DEN for j in chosen):
            chosen.append(i)
    chosen.sort(key=lambda i: int(ticks[i]))
    marks = np.where(pred[chosen, 1] >= 0, 1, -1)
    matches = []
    for i in chosen:
        candidates = [j for j, c in enumerate(centers) if abs(int(ticks[i]) - int(c) * DEN) <= 768 * 16000 * 2]
        require(len(candidates) <= 1, 'ambiguous event match')
        matches.append(candidates[0] if candidates else -1)
    matched_ids = [m for m in matches if m >= 0]
    require(len(matched_ids) == len(set(matched_ids)), 'event matched twice')
    correct = sum(m >= 0 and marks[k] == signs[m] for k, m in enumerate(matches))
    changes = int(np.count_nonzero(signs[1:] != signs[:-1]))
    proposed = int(np.count_nonzero(marks[1:] != marks[:-1]))
    hits = sum(marks[k] != marks[k+1] and matches[k] >= 0 and matches[k+1] == matches[k]+1 and marks[k] == signs[matches[k]] and marks[k+1] == signs[matches[k+1]] for k in range(len(chosen)-1))
    oracle = sum((1 if pred[min(range(len(ticks)), key=lambda i: (abs(int(ticks[i]) - int(c)*DEN), int(ticks[i]))), 1] >= 0 else -1) == s for c, s in zip(centers, signs))
    mask = np.zeros(len(ticks), dtype=np.uint8)
    mask[chosen] = 1
    ints = (len(centers), len(chosen), len(matched_ids), int(correct), changes, proposed, int(hits), int(oracle))
    values = ints + (f1(len(matched_ids), len(chosen), len(centers)), f1(correct, len(chosen), len(centers)), f1(hits, proposed, changes))
    return mask, values

def main(folder):
    with np.load(folder / 's28-tracks.npz', allow_pickle=False) as z:
        require(set(z.files) == {'arms', 'cases', 'views', 'ticks', 'pred', 'keep'}, 'archive keys')
        require(tuple(z['arms'].tolist()) == ARMS and tuple(z['cases'].tolist()) == CASES and tuple(z['views'].tolist()) == VIEWS, 'axis labels')
        ticks, pred, keep = z['ticks'], z['pred'], z['keep']
    clocks = []
    for advance in (0, 0, 7000):
        t = np.array([(16000-advance)*DEN + (2*f+1)*768*16000 for f in range(575)], dtype=np.int64)
        clocks.append(t[(t >= 96000*DEN) & (t < 160000*DEN)])
    F = max(map(len, clocks))
    require(np.issubdtype(ticks.dtype, np.integer) and ticks.shape == (3, F), 'ticks type/shape')
    require(pred.dtype == np.float64 and pred.shape == (24, 4, 3, 4, F, 2) and np.isfinite(pred).all(), 'prediction type/shape/finite')
    require(keep.dtype == np.uint8 and keep.shape == (24, 4, 3, 4, F) and np.isin(keep, (0, 1)).all(), 'mask type/shape')
    for vi, t in enumerate(clocks):
        n = len(t)
        require(np.array_equal(ticks[vi, :n], t) and np.all(ticks[vi, n:] == -1), 'clock/padding')
        require(np.all(pred[:, :, vi, :, n:, :] == 0) and np.all(keep[:, :, vi, :, n:] == 0), 'prediction/mask padding')
    expected = {}
    for di in range(24):
        for ci, case in enumerate(CASES):
            for vi, view in enumerate(VIEWS):
                n = len(clocks[vi])
                for ai, arm in enumerate(ARMS):
                    mask, vals = score(clocks[vi], pred[di, ci, vi, ai, :n], case, di+24)
                    require(np.array_equal(mask, keep[di, ci, vi, ai, :n]), 'peak mask')
                    expected[(str(di+24), case, view, arm)] = vals
    rows = read_csv(folder / 's28-table.csv', TABLE)
    seen = set()
    for row in rows:
        require(len(row) == 15, 'table column count')
        key = tuple(row[:4]); require(key in expected and key not in seen, 'table key')
        seen.add(key); vals = expected[key]
        require(all(row[4+i] == str(vals[i]) for i in range(8)), 'table integer mismatch')
        require(all(np.isfinite(float(row[12+i])) and abs(float(row[12+i])-vals[8+i]) <= 1e-12 for i in range(3)), 'table F1 mismatch')
    require(len(seen) == len(expected), 'missing table rows')
    result = {}
    for arm in ARMS:
        flags = {}
        for case in ('Binary', 'Spread'):
            flags[case] = []
            for d in range(24, 48):
                v = [expected[(str(d), case, view, arm)] for view in VIEWS]
                timing = all(x[8] >= .90 for x in v)
                marked = all(x[9] >= .90 for x in v)
                switch = all(x[10] >= .80 for x in v)
                oracle = all(x[0] > 0 and x[7] / x[0] >= .90 for x in v)
                flags[case].append((timing, marked, switch, oracle, timing and marked and switch))
        flat = sum(all(expected[(str(d), 'Flat', view, arm)][9] >= .90 and expected[(str(d), 'Flat', view, arm)][5] == 0 for view in VIEWS) for d in range(24, 48))
        noise = [sum(expected[(str(d), 'Noise', view, arm)][1] > 0 for d in range(24,48)) for view in VIEWS]
        paired = sum(flags['Binary'][i][4] and flags['Spread'][i][4] for i in range(24))
        passed = int(paired >= 20 and flat >= 20 and all(x <= 3 for x in noise))
        for case in ('Binary', 'Spread'):
            counts = [sum(f[i] for f in flags[case]) for i in range(5)]
            result[(arm, case)] = tuple(counts + [flat] + noise + [paired, passed])
    rows = read_csv(folder / 's28-summary.csv', SUMMARY)
    seen = set()
    for row in rows:
        require(len(row) == 13, 'summary column count')
        key = tuple(row[:2]); require(key in result and key not in seen, 'summary key')
        seen.add(key)
        require(row[2:] == [str(x) for x in result[key]], 'summary mismatch')
    require(len(seen) == len(result), 'missing summary rows')
    print('S28 clocks, truth, peaks, metrics and gates verified. Fit replay is separate.')

if __name__ == '__main__':
    require(len(sys.argv) <= 2, 'usage: python s28_check.py [directory]')
    main(Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT)
