"""Independent, direct reconstruction of the pinned slow bout detector."""
from decimal import Decimal, ROUND_CEILING
import numpy as np


def turn(x):
    return (x + 180) % 360 - 180


def bin_of(second):
    return int(((Decimal.from_float(float(second)) + Decimal('2.7')) / Decimal(5))
               .to_integral_value(rounding=ROUND_CEILING))


def bouts(t, az, snr, low):
    t, az, snr, low = map(np.asarray, (t, az, snr, low))
    if any(x.ndim != 1 or len(x) != len(t) for x in (t, az, snr, low)):
        raise ValueError('inputs must be equal-length one-dimensional arrays')
    if np.any(np.diff(t) < 0):
        raise ValueError('times must be nondecreasing')
    candidates = []
    for g in np.arange(-180, 180, 4.0):
        indices = np.flatnonzero(np.abs(turn(az - g)) < 6)
        if len(indices) < 5:
            continue
        groups = []
        start = 0
        for j in range(1, len(indices) + 1):
            if j == len(indices) or t[indices[j]] - t[indices[j - 1]] > 0.7:
                part = indices[start:j]
                top = part[np.argmax(snr[part])]
                groups.append((t[part[0]], t[part[-1]], snr[top], low[top], az[top]))
                start = j
        selected = []
        for j, (begin, end, level, fraction, angle) in enumerate(groups):
            before = 99 if j == 0 else begin - groups[j - 1][1]
            after = 99 if j + 1 == len(groups) else groups[j + 1][0] - end
            if (end - begin < 0.6 and before > 2.5 and after > 2.5
                    and fraction > 0.55 and abs(turn(angle - g)) < 4):
                selected.append((begin, level, fraction, angle))
        start = 0
        for j in range(1, len(selected) + 1):
            if j != len(selected) and selected[j][0] - selected[j - 1][0] <= 20:
                continue
            section = selected[start:j]
            start = j
            if len(section) < 5:
                continue
            times = np.asarray([v[0] for v in section])
            delta = np.diff(times)
            u = np.log(delta[(delta > 3.5) & (delta < 9)])
            if len(u) < 4 or len(u) < .5 * len(delta):
                continue
            r = [u[k] - np.median(u[max(0, k - 2):k + 3]) for k in range(len(u))]
            scatter = np.sqrt(np.mean(np.minimum(np.abs(r), .4) ** 2))
            angle = turn(g + np.median(turn(np.asarray([v[3] for v in section]) - g)))
            candidates.append((times[0], times[-1], len(times), np.exp(np.median(u)),
                               scatter, angle, np.median([v[1] for v in section]),
                               np.median([v[2] for v in section]), tuple(times)))
    candidates.sort(key=lambda v: (v[4] > .12, -v[2]))
    keep = []
    for row in candidates:
        if not any(abs(turn(row[5] - y[5])) < 10 and row[0] < y[1] + 20
                   and y[0] < row[1] + 20 for y in keep):
            keep.append(row)
    return [v for v in keep if v[4] < .12 and 4.3 < v[3] < 8]


def _fixtures():
    def run(t, az=None, snr=None, low=None):
        t = np.asarray(t, dtype=float)
        n = len(t)
        return bouts(t, np.zeros(n) if az is None else np.asarray(az),
                     np.full(n, 20.) if snr is None else np.asarray(snr),
                     np.full(n, .8) if low is None else np.asarray(low))
    assert not run([0, 5, 10, 15])
    assert run([0, 5, 10, 15, 20])[0][-1] == (0, 5, 10, 15, 20)
    assert len(run([0, 5, 10, 15, 20, 50, 55, 60, 65, 70])) == 2
    assert run([0, 5, 10, 15, 20, 25, 30], [0, 0, 90, 0, 0, 0, 0])[0][-1] == (0, 5, 15, 20, 25, 30)
    row = run([0, .2, 5, 10, 15, 20, 25, 30], snr=[10, 30, 20, 20, 20, 20, 20, 20],
              low=[.8, .9, .8, .1, .8, .8, .8, .8])[0]
    assert row[-1] == (0, 5, 15, 20, 25, 30) and row[6] == 20 and row[7] == .8
    assert abs(abs(run([0, 5, 10, 15, 20], [179, -179, 179, -179, 179])[0][5]) - 180) <= 1
    assert bin_of(2.3) == 1 and bin_of(float(np.nextafter(np.float32(2.3), np.float32(3)))) == 2
    assert bin_of(-2.7) == 0 and bin_of(7.3) == 2
    print('sro_verify: synthetic fixtures passed')


if __name__ == '__main__':
    _fixtures()
