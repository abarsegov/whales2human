"""Independent reconstruction of per-track recording draws."""

from datetime import datetime

import numpy as np


def picks(rec, site, hour, mid, exact):
    """Return selected (distant, earlier) recordings for eligible tracks."""
    rec = np.asarray(rec)
    site = np.asarray(site)
    hour = np.asarray(hour)
    mid = np.asarray(mid)
    rng = np.random.default_rng(2)
    result = {}
    if exact:
        timestamps = np.array([
            datetime.strptime(str(name).split('.')[-1], '%Y%m%dT%H%M%SZ')
            for name in rec
        ], dtype='datetime64[us]')
    for s in np.unique(site):
        indices = np.flatnonzero(site == s)
        for i in indices:
            same = indices[(rec[indices] == rec[i]) & (indices != i)]
            gap = np.abs((mid[same] - mid[i] + 180) % 360 - 180)
            if not np.any(gap >= 15):
                continue
            distant = np.unique(rec[indices[np.abs(hour[indices] - hour[i]) >= 72]])
            if exact:
                lag = (timestamps[i] - timestamps[indices]) / np.timedelta64(1, 'm')
                earlier = np.unique(rec[indices[(lag >= 20) & (lag <= 90)]])
            else:
                lag = hour[i] - hour[indices]
                earlier = np.unique(rec[indices[(lag >= 20 / 60) & (lag <= 1.5)]])
            a = str(rng.choice(distant)) if distant.size else ''
            b = str(rng.choice(earlier)) if earlier.size else ''
            result[int(i)] = (a, b)
    return result


def _test():
    rec = np.array(['AMAR001.20170104T120000Z'] * 3 + [
        'AMAR001.20170104T114000Z', 'AMAR001.20170104T103000Z',
        'AMAR001.20170101T120000Z', 'AMAR001.20170107T120000Z',
        'AMAR002.20170104T120000Z'])
    site = np.array(['a'] * 7 + ['b'])
    hour = np.array([84, 84, 84, 84 - 20 / 60, 82.5, 12, 156, 84])
    mid = np.array([350, 10, np.nan, 0, 0, 0, 0, 180])
    first = picks(rec, site, hour, mid, True)
    assert set(first) == {0, 1}
    assert first == picks(rec, site, hour, mid, True)
    for distant, earlier in first.values():
        assert distant in {rec[5], rec[6]}
        assert earlier in {rec[3], rec[4]}
    assert picks(rec[:3], site[:3], hour[:3], mid[:3], False) == {0: ('', ''), 1: ('', '')}
    # Isolate both inclusive timestamp boundaries and the circular 15-degree boundary.
    for candidate in (3, 4):
        ix = [0, 1, candidate]
        assert picks(rec[ix], site[ix], hour[ix], np.array([355., 10., 0.]), True)[0][1] == rec[candidate]
    # NaN and a circular gap below 15 degrees cannot establish eligibility.
    assert not picks(rec[:3], site[:3], hour[:3], np.array([359., 1., np.nan]), False)
    assert picks(rec, site, hour, mid, False) == picks(rec, site, hour, mid, False)
    print('crg_verify: synthetic fixtures passed')


if __name__ == '__main__':
    _test()
