"""VP. Fit on the first two occupied bins of an already selected track."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slow_midpoints as vm

PERIODS = np.arange(1400, 2101) / 1000
OFFSETS = np.array([0., -.25, .25])
RNG = np.random.default_rng(36420)


def interior(times, k):
    return times[(times > 30*k+.3) & (times < 30*(k+1)-.3)]


def enough(bins):
    sizes = list(map(len, bins.values()))
    return sum(sizes[:2]) >= 16 and sum(sizes[2:]) >= 8


def panel(folder, queue, hashes):
    _, selected = vm.reconstruct(queue, hashes, folder)
    assert len(selected) == 42
    data = {}
    for file, _, n, _, (t, b, level) in vm.pulses(folder, hashes, queue):
        tracks = vm.trace(t, b, n)
        for key, windows in selected.items():
            if key[:2] != file:
                continue
            _, way = min(windows, key=lambda w: max(w[1]))
            occupied = sorted(way)
            source = tracks[key[2]]
            assert all(source[k][0] == way[k] for k in occupied)
            bins = {}
            for side in (occupied[:2], occupied[2:]):
                ix = np.concatenate([source[k][1] for k in side])
                kept = vm.thin(t[ix], level[ix])
                for k in side:
                    bins[k] = interior(kept, k)
            if enough(bins):
                data[key] = bins
    print('VP input, kept, training marks, later marks', len(selected), len(data),
          sum(sum(map(len, list(b.values())[:2])) for b in data.values()),
          sum(sum(map(len, list(b.values())[2:])) for b in data.values()))
    assert len(data) >= 10 and len({k[1][:8] for k in data}) >= 5
    return data


def fit(times):
    v = np.exp(2j*np.pi * (times[None, :] - times[0]) / PERIODS[:, None]).sum(1)
    best = np.argmax(np.abs(v))
    p = PERIODS[best]
    return p, times[0] + np.angle(v[best])*p/(2*np.pi)


def votes(bins, verify=False):
    if not enough(bins):
        return np.zeros(5)
    train = np.concatenate(list(bins.values())[:2])
    p, start = fit(train)
    test = dict(list(bins.items())[2:])
    marks = np.concatenate(list(test.values()))
    offsets = start + OFFSETS*p
    cycles = (marks[:, None] - offsets)/p
    ok = np.abs(cycles - np.rint(cycles))*p <= .05
    recall = ok.mean(0)
    total = matched = 0
    for k, later in test.items():
        lo, hi = k*30+.3, (k+1)*30-.3
        first = int(np.floor((lo-start)/p))+1
        ticks = start + np.arange(first, int(np.ceil((hi-start)/p)))*p
        total += len(ticks)
        matched += (np.abs(ticks[:, None]-later) <= .05).any(1).sum()
    precision = matched / total
    if verify:
        # Explicit nearest-neighbour counts without phase folding or rounding a cycle number.
        span = np.arange(-2, int(np.ceil((marks[-1]-start)/p))+4)
        for col, base in enumerate(offsets):
            tick = base + span*p
            direct = np.array([min(abs(tick-x)) <= .05 for x in marks])
            np.testing.assert_array_equal(ok[:, col], direct)
            if col == 0:
                kept = [q for q in tick if int(q//30) in test and .3 < q % 30 < 29.7]
                assert len(kept) == total and sum(min(abs(marks-q)) <= .05 for q in kept) == matched
    passed = recall[0] >= .70 and precision >= .50 and recall[0]-recall[1:].max() >= .30
    return np.array([float(passed), recall[0], precision, *recall[1:]])


def report(data):
    days = sorted({k[1][:8] for k in data})
    w = vm.weights(list(data))[1]
    rows = np.stack([votes(bins, True) for bins in data.values()])
    byday = w @ rows
    frac = byday[:, 0]
    leave = (frac.sum()-frac)/(len(frac)-1)
    print('days files tracks passing, maximum later fraction', len(days), len({k[:2] for k in data}),
          len(data), int(rows[:, 0].sum()), f'{max(rows[:, 1]):.6f}')
    print('weighted pass, mark fraction, tick fraction, minus, plus')
    print('all', vm.fmt(byday.mean(0)))
    print('omitting each date, min max', vm.fmt([min(leave), max(leave)]))
    for label, use in [('Virginia', lambda x: x[0].startswith('VAC')),
                       ('26May', lambda x: x[1][:8] == '20200526'),
                       ('omit26May', lambda x: x[1][:8] != '20200526')]:
        take = np.array([use(k) for k in data])
        if take.any():
            sub = [k for k in data if use(k)]
            print(label, len(sub), vm.fmt(vm.weights(sub)[1].mean(0) @ rows[take]))
    return w.mean(0), frac.mean(), min(leave)


def shuffle(bins):
    out = {}
    for k, x in bins.items():
        if len(x) < 3:
            out[k] = x
        else:
            y = x[0] + np.r_[0., RNG.permutation(np.diff(x)).cumsum()]
            y[-1] = x[-1]
            out[k] = y
    return out


def synthetic(bins):
    p = RNG.uniform(1.5, 2.)
    start = RNG.uniform(0., p)
    grid = np.arange(start, 30*(max(bins)+1), p)
    marks = grid + RNG.normal(0., .01, len(grid))
    marks = marks[RNG.random(len(grid)) >= .2]
    return {k: interior(marks, k) for k in bins}


def controls(data, weights, observed, worst):
    def simulate(fun, n):
        return np.array([weights @ np.array([votes(fun(b))[0] for b in data.values()]) for _ in range(n)])
    null = simulate(shuffle, 99)
    signal = simulate(synthetic, 30)
    print('shuffled panels median min max', vm.fmt([np.median(null), min(null), max(null)]))
    print('planted panels median min max', vm.fmt([np.median(signal), min(signal), max(signal)]))
    print('periodic timing common', bool(observed >= .5 and worst >= .4 and observed > max(null)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep verification enabled')
    dataset = panel(Path(sys.argv[2]), *vm.cohort(Path(sys.argv[1])))
    stats = report(dataset)
    if 'measure' not in sys.argv[3:]:
        controls(dataset, *stats)
