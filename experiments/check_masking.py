"""Independent same-click mixture audit; integer-grid decisions."""
import sys, importlib.util, datetime, json
from pathlib import Path
from collections import Counter
import numpy as np
p = Path(sys.argv[1])
root = Path(sys.argv[2])
spec = importlib.util.spec_from_file_location('pinned_tracker', p)
tracker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tracker)
manifest = p.with_name('beat-clicks.md5').read_text().splitlines()
results = {}
for date in tracker.HELD_OUT:
    starts = []
    for line in manifest:
        fields = line.split()
        if fields[-1] != date:
            continue
        stem = Path(fields[1]).stem.split('_')
        starts.append(datetime.datetime.strptime(stem[1] + stem[2], '%Y%m%d%H%M%S'))
    starts = np.array([int((t - starts[0]).total_seconds()) * 100000 for t in starts], dtype=np.int64)
    bad = np.zeros(len(starts), bool)
    irregular = np.flatnonzero(np.diff(starts) != 6000000)
    bad[irregular] = True
    bad[irregular + 1] = True
    segment = np.r_[0, np.cumsum(np.diff(starts) != 6000000)]
    a = np.load(root / 'S08K' / f'{date}.npy').astype(np.int64)
    print(date, 'rows', len(a), 'files', len(starts), 'bad', int(bad.sum()), flush=True)
    tracks = tracker.follow(*(a / (100000.0, 10000.0)).T)
    targets = []
    for raw in tracks:
        ix = raw[np.r_[True, np.diff(a[raw, 0]) > 3000]]
        for k in range(17, len(ix) - 2):
            hist = a[ix[k - 5:k + 3]]
            t = hist[:, 0]
            gaps = np.diff(t[:6])
            period = int(np.median(gaps))
            f = int(np.searchsorted(starts, t[5], side='right') - 1)
            if f < 0 or bad[f] or t[0] < starts[f] or (t[-1] >= starts[f] + 6000000):
                continue
            if np.any(gaps < 25000) or np.any(gaps > 150000) or np.any(5 * np.abs(gaps - period) > period):
                continue
            if 5 * (starts[f] + 6000000 - t[5] - 10000) < 11 * period:
                continue
            if not (4 * period <= 5 * (t[6] - t[5]) <= 6 * period and 9 * period <= 5 * (t[7] - t[5]) <= 11 * period):
                continue
            targets.append((int(ix[k + 1]), f, hist[5:].copy()))
    counters = Counter()
    exposures = {}
    lookup = {int(t): i for i, t in enumerate(starts)}
    for offset in (13, 17, 21, 25):
        shift = offset * 6000000
        for identity, f, b in targets:
            g = lookup.get(int(starts[f] + shift))
            if g is None or bad[g] or segment[f] != segment[g]:
                counters['no_pair'] += 1
                continue
            expected = int(b[1, 0] + shift)
            j = int(np.searchsorted(a[:, 0], expected))
            options = [h for h in (j - 1, j) if 0 <= h < len(a) and starts[g] <= a[h, 0] < starts[g] + 6000000]
            if not options:
                counters['no_neighbor'] += 1
                continue
            j = min(options, key=lambda h: (abs(int(a[h, 0]) - expected), int(a[h, 0])))
            distance = abs(int(a[j, 0]) - expected)
            if distance >= 4500:
                counters['outside_45ms'] += 1
                continue
            if abs(int(a[j, 1]) - int(b[1, 1])) < 5000:
                counters['direction_excluded'] += 1
                continue
            bin = int(np.searchsorted([600, 1500, 3000], distance, side='right'))
            added = a[j].copy()
            added[0] -= shift
            exposures[identity, offset] = (bin, b, added)
    outcomes = {}

    def retained(m, q, loose=False):
        tol = 200 if loose else 100
        dt = 2000 if loose else 1000
        l = np.searchsorted(m[:, 0], q[0] - tol)
        r = np.searchsorted(m[:, 0], q[0] + tol, side='right')
        return bool(np.any(np.abs(m[l:r, 1] - q[1]) < dt))
    for offset in (13, 17, 21, 25):
        m = np.load(root / 'S08K' / 'mix' / f'{date}-{offset}.npy').astype(np.int64)
        for (identity, off), (bin, b, added) in exposures.items():
            if off != offset:
                continue
            loss = not retained(m, b[1])
            loose = not retained(m, b[1], True)
            flank = retained(m, b[0]) and retained(m, b[2])
            plus = retained(m, added)
            counters[f'bin{bin}_exposures'] += 1
            counters[f'bin{bin}_lost'] += loss
            counters[f'bin{bin}_flanks_added_lost'] += bool(flank and plus and loss)
            outcomes.setdefault(identity, []).append((bin, int(loss), int(loose)))
    summary = {}
    for bin in (0, 1, 2):
        pairs = []
        for rows in outcomes.values():
            near = [r[1:] for r in rows if r[0] == bin]
            far = [r[1:] for r in rows if r[0] == 3]
            if near and far:
                pairs.append((np.mean(near, axis=0), np.mean(far, axis=0)))
        if pairs:
            x = np.array(pairs)
            delta = x[:, 0, :] - x[:, 1, :]
            summary[bin] = {'n': len(x), 'near': x[:, 0, :].mean(axis=0).tolist(), 'far': x[:, 1, :].mean(axis=0).tolist(), 'delta': delta.mean(axis=0).tolist(), 'positive': (delta > 0).mean(axis=0).tolist(), 'negative': (delta < 0).mean(axis=0).tolist()}
        else:
            summary[bin] = {'n': 0}
    results[date] = summary
    print(json.dumps({'date': date, 'targets': len(targets), 'clicks_with_exposures': len(outcomes), 'attrition': dict(counters), 'contrasts': summary}), flush=True)
for b in (0, 1, 2):
    print('equal_date', b, np.mean([results[d][b]['delta'] for d in results], axis=0).tolist())
