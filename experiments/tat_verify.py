"""Independent, transparent verifier for third-arrival scheduling."""
import numpy as np


def decisions(t, az, loud, low, length):
    t, az, loud, low = (np.asarray(x) for x in (t, az, loud, low))
    if any(x.ndim != 1 for x in (t, az, loud, low)) or len({len(x) for x in (t, az, loud, low)}) != 1:
        raise ValueError('inputs must be equally sized one-dimensional arrays')
    if np.any(np.diff(t) < 0):
        raise ValueError('times must be sorted')
    az = (az + 180) % 360 - 180
    centers = range(-180, 180, 4)
    sectors = {}
    events = {}
    for g in centers:
        distance = np.abs((az - g + 180) % 360 - 180)
        idx = np.flatnonzero(distance < 6)
        ts = t[idx]
        sectors[g] = ts
        eligible = []
        start = 0
        while start < len(idx):
            end = start + 1
            while end < len(idx) and ts[end] - ts[end - 1] <= .7:
                end += 1
            isolated = (start == 0 or ts[start] - ts[start - 1] > 2.5) and (end == len(idx) or ts[end] - ts[end - 1] > 2.5)
            # argmax returns the earliest mark when loudness is tied.
            peak = idx[start + int(np.argmax(loud[idx[start:end]]))]
            if (ts[end - 1] - ts[start] < .6 and isolated and low[peak] > .55 and distance[peak] < 4):
                eligible.append(float(ts[start]))
            start = end
        events[g] = eligible

    candidates = []
    for g in centers:
        es = events[g]
        for a, b in zip(es, es[1:]):
            d = b - a
            p = b + d
            if 4.3 <= d <= 8 and b >= 60 and p + 24 <= length:
                candidates.append((b, g, a, p))
    candidates.sort(key=lambda row: (row[0], row[1]))
    result = []
    last = -float('inf')
    for b, g, a, p in candidates:
        if b - last < 45:
            continue
        lock = b + 3.2
        best = None
        for k in centers:
            if abs((k - g + 180) % 360 - 180) < 30:
                continue
            ts = sectors[k]
            lo = np.searchsorted(ts, lock - 40, side='left')
            hi = np.searchsorted(ts, lock, side='left')
            window = ts[lo:hi]
            count = len(window)
            if count < 12 or count - np.searchsorted(window, lock - 10, side='left') < 3:
                continue
            gaps = np.diff(window)
            good = int(np.count_nonzero((gaps > .25) & (gaps < 1.6)))
            if good < 8:
                continue
            key = (good, count, -k)
            if best is None or key > best[0]:
                best = (key, k)
        if best is None:
            continue
        es = events[g]
        i = np.searchsorted(es, p - .8, side='left')
        hit = int(i < len(es) and es[i] <= p + .8)
        result.append((b, g, a, best[1], hit))
        last = b
    return result


def _fixture(third=True, later=False):
    rows = [(60., 0., 5., .8), (65., 0., 5., .8)]
    if third:
        rows.append((70., 0., 5., .8))
    rows += [(55. + i, 60., 1., 0.) for i in range(12)]
    if later:
        rows += [(95., 0., 5., .8)]
    rows.sort()
    return tuple(np.array(x) for x in zip(*rows))


def _test():
    base = decisions(*_fixture(), 120)
    assert base == [(65., 0, 60., 56, 1)], base
    assert decisions(*_fixture(False), 120) == [(65., 0, 60., 56, 0)]
    assert decisions(*_fixture(True, True), 120) == base
    assert decisions(*_fixture(), 93) == []  # cutoff + 20 is 94
    assert decisions(*_fixture(), 94) == base
    # Strict angular, low and span gates, plus cluster isolation.
    t = np.array([60., 65., 70.] + [55. + i for i in range(12)])
    az = np.array([0., 0., 0.] + [60.] * 12)
    loud = np.ones(len(t)); low = np.array([.55, .8, .8] + [0.] * 12)
    order = np.argsort(t, kind='stable')
    assert all(row[2] != 60. for row in decisions(t[order], az[order], loud[order], low[order], 120))
    # Strict 0.25 and 1.6 listener gap bounds.
    for step in (.25,):
        rows = [(60., 0., 2., .8), (65., 0., 2., .8)] + [(48. + i * step, 60., 1., 0.) for i in range(12)]
        rows.sort(); arrays = tuple(np.array(x) for x in zip(*rows))
        assert not decisions(*arrays, 120)
    print('tat_verify: synthetic scheduling fixtures passed')


if __name__ == '__main__':
    _test()
