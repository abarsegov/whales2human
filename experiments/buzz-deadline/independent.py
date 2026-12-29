"""Independent FL42 verifier, written from the three frozen plans only.

No file/data loading or real-record scoring. Times are integer milliseconds;
minute measurements belong to the interval beginning at their row boundary.
Run this file for synthetic checks; import make and predict for comparison.
"""
from collections import defaultdict
import numpy as np

MINUTE = 60000
PAIRS = [('199', '199a', '199b'), ('199', '199b', '199c'),
         ('199', '199c', '199a')]
for _date, _a, _b in [('182', '182a', '182b'), ('186', '186a', '186b'),
                      ('244', '244a', '245a'), ('255', '255b', '255c'),
                      ('259', '259a', '259b')]:
    PAIRS.extend([(_date, _a, _b), (_date, _b, _a)])


def _windows(ends, t):
    return ((ends > t - 75000) & (ends <= t - 15000),
            (ends > t - 255000) & (ends <= t - 195000))


def _history(track, j, t, donor):
    if j < 5:
        return None
    times = np.asarray(track['time'])[j-5:j+1]
    if len(times) != 6 or not np.all(np.diff(times) == MINUTE):
        return None
    depth = np.asarray(track['depth'])[j-5:j+1]
    effort = np.asarray(track['effort'])[j-5:j]
    strokes = np.asarray(track['strokes'])[j-5:j]
    valid = np.asarray(track['valid'])[j-5:j]
    if not (np.all(valid) and np.all(np.isfinite(depth)) and depth[-1] >= 100
            and np.all(np.isfinite(effort)) and np.all(effort > 0)
            and np.all(np.isfinite(strokes)) and np.all(strokes >= 0)):
        return None
    ends = np.asarray(track['end'])
    keep = (ends > times[0]) & (ends <= times[-1])
    if donor:
        recent, older = _windows(ends, t)
        keep &= ~(recent | older)
    logs = np.log(effort)
    return [depth[-1], depth[-1]-depth[-2], depth[-1]-depth[0],
            logs[-1], logs.mean(), strokes[-1], strokes.mean(),
            np.count_nonzero(keep)]


def make(tracks, guard):
    """Rebuild complete eligible scored rows; guard shifts only A boundary."""
    if not isinstance(guard, (int, np.integer)) or isinstance(guard, bool) or guard < 0:
        raise ValueError('guard must be a nonnegative integer number of ms')
    answer = {}
    for date, a, b in PAIRS:
        if a not in tracks or b not in tracks:
            continue
        A, B = tracks[a], tracks[b]
        at, bt = np.asarray(A['time']), np.asarray(B['time'])
        if np.any(np.diff(at) <= 0) or np.any(np.diff(bt) <= 0):
            raise ValueError('boundaries must be strictly increasing')
        stop = min(A['stop'], B['stop'])
        ae, ast = np.asarray(A['end']), np.asarray(A['start'])
        be, bst = np.asarray(B['end']), np.asarray(B['start'])
        for i, raw_t in enumerate(bt):
            t = int(raw_t)
            cutoff = t - int(guard)
            j = int(np.searchsorted(at, cutoff, side='right')) - 1
            if j < 0 or cutoff-at[j] >= MINUTE:
                continue
            ah, bh = _history(A, j, t, True), _history(B, i, t, False)
            if ah is None or bh is None:
                continue
            recent, older = _windows(ae, t)
            copied = False
            for k in np.flatnonzero(recent | older):
                if np.any((be <= t) & (np.abs(be-ae[k]) <= 1000)
                          & (np.abs(bst-ast[k]) <= 1000)):
                    copied = True
                    break
            if copied:
                continue
            y = B['effort'][i]
            if not (B['valid'][i] and np.isfinite(y) and y > 0
                    and t + MINUTE <= stop):
                continue
            row = int(B['row'][i])
            if row in answer:
                raise ValueError('recipient row identifiers must be globally unique')
            x = np.asarray(ah + bh + [abs(ah[0]-bh[0]), (t-at[j])/1000.], float)
            label = np.array([np.log(y), bool(np.any(recent)), bool(np.any(older))], float)
            answer[row] = (date, b, t, x, label)
    return answer


def _fit(train_x, train_y, test_x):
    mean, scale = train_x.mean(axis=0), train_x.std(axis=0)
    scale = np.where(scale == 0, 1., scale)
    design = np.column_stack([np.ones(len(train_x)), (train_x-mean)/scale])
    penalty = np.sqrt(10.) * np.eye(design.shape[1])
    penalty[0, 0] = 0.
    coef = np.linalg.lstsq(np.vstack([design, penalty]),
                          np.vstack([train_y, np.zeros((len(penalty), 3))]),
                          rcond=None)[0]
    return np.column_stack([np.ones(len(test_x)), (test_x-mean)/scale]) @ coef


def predict(data):
    """Return history, clipped two q's, then three total adapted forecasts.

    Each date is held out. Each recipient tag forms its own adaptation stream.
    Prefix ridge uses Sherman--Morrison inverse updates, not normal solves.
    Arbitrary feature count is accepted.
    """
    if not data:
        return {}
    ids = sorted(data)
    records = [data[k] for k in ids]
    dates = np.array([r[0] for r in records])
    x = np.stack([r[3] for r in records]).astype(float)
    y = np.stack([r[4] for r in records]).astype(float)
    base = np.zeros((len(ids), 3))
    for date in sorted(set(dates)):
        test = dates == date
        if not np.any(~test):
            raise ValueError('at least two dates are required')
        base[test] = _fit(x[~test], y[~test], x[test])
    base[:, 1:] = np.clip(base[:, 1:], 0., 1.)
    streams = defaultdict(list)
    for i, r in enumerate(records):
        streams[(r[0], r[1])].append(i)
    out = {}
    for indices in streams.values():
        indices.sort(key=lambda i: (records[i][2], ids[i]))
        designs = []
        for i in indices:
            small = np.array([1., base[i, 1], base[i, 2]])
            designs.append([small, np.append(small, y[i, 1]), np.append(small, y[i, 2])])
        inverses = [np.eye(p)/10. for p in (3, 4, 4)]
        rhs = [np.zeros(p) for p in (3, 4, 4)]
        completed = 0
        for pos, i in enumerate(indices):
            t = records[i][2]
            while completed < pos and records[indices[completed]][2] + MINUTE <= t:
                previous = indices[completed]
                residual = y[previous, 0]-base[previous, 0]
                for m in range(3):
                    z = designs[completed][m]
                    v = inverses[m] @ z
                    inverses[m] -= np.outer(v, v)/(1. + z @ v)
                    rhs[m] += z*residual
                completed += 1
            adjusted = [base[i, 0] + designs[pos][m] @ inverses[m] @ rhs[m]
                        for m in range(3)]
            out[ids[i]] = np.r_[base[i], adjusted]
    return out


def _smoke():
    tracks = {}
    for n, tag in enumerate(sorted({tag for _, a, b in PAIRS for tag in (a, b)})):
        t = np.arange(12)*MINUTE
        tracks[tag] = dict(time=t, depth=150.+np.arange(12), effort=1.+np.arange(12)/20,
                           strokes=np.zeros(12), valid=np.ones(12, bool),
                           row=n*100+np.arange(12)+1, start=np.array([], dtype=int),
                           end=np.array([], dtype=int), stop=12*MINUTE)
    nominal, delayed = make(tracks, 0), make(tracks, 15000)
    assert len(nominal) == 13*7 and len(delayed) == 13*6
    assert all(r[3].shape == (18,) and r[4].shape == (3,) for r in nominal.values())
    assert all(r[3][-1] == 60 for r in delayed.values())
    assert len(make(tracks, 75000)) == 13*5
    # Cutoff tie selects the boundary itself; a one-ms increase steps back.
    tied = make(tracks, 60000)
    assert set(tied) == set(delayed)
    assert all(r[3][-1] == 120 for r in make(tracks, 60001).values())
    # Independently compare every online forecast with augmented least squares.
    rng = np.random.default_rng(91)
    data = {}
    for d in range(6):
        for i in range(18):
            data[d*100+i] = (str(d), f'tag{d}', i*40000,
                              np.r_[rng.normal(size=4), 0.],
                              np.r_[rng.normal(), rng.integers(2, size=2)])
    forecasts = predict(data)
    for row, (date, tag, t, _, label) in data.items():
        pred = forecasts[row]
        prefix = [k for k, r in data.items() if r[1] == tag and r[2]+MINUTE <= t]
        for m in range(3):
            def z(k):
                v = np.r_[1., forecasts[k][1:3]]
                return v if m == 0 else np.r_[v, data[k][4][m]]
            current = z(row)
            matrix = np.array([z(k) for k in prefix]).reshape(-1, len(current))
            target = np.array([data[k][4][0]-forecasts[k][0] for k in prefix])
            coeff = np.linalg.lstsq(np.vstack([matrix, np.sqrt(10.)*np.eye(len(current))]),
                                    np.r_[target, np.zeros(len(current))], rcond=None)[0]
            assert abs(pred[3+m] - (pred[0]+current@coeff)) < 1e-10
    print('FL42 independent synthetic reconstruction and prefix checks passed')


if __name__ == '__main__':
    _smoke()
