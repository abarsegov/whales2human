"""Descriptive profile transfer from held-out synthetic background, S20."""
from pathlib import Path
import csv
import time
from hashlib import sha256
import numpy as np

ROOT = Path(__file__).resolve().parent
CASES = ('binary', 'phase', 'saturated', 'shuffle', 'noise', 'binary_B',
         'phase_B', 'binary_early', 'phase_early')
SOURCE = '069d4c0a57c51a29b70b95f5b0dc12bd9c754f2b842735e9d3062da253a5a7a9'


def average(x, y):
    n = len(x)
    # Exclude the whole matched draw from both lists, including shared noise.
    pairs = x @ y.T
    off = ~np.eye(n, dtype=bool)
    direct = np.mean(pairs[off])
    summed = (x.sum(0) @ y.sum(0) - np.sum(x*y)) / (n*(n-1))
    assert abs(direct-summed) < 1e-12
    if n == 24:
        other = np.stack([y[np.arange(n) != i].mean(0) for i in range(n)])
        assert abs(direct-np.mean(np.sum(x*other, axis=1))) < 1e-12
    return float(direct)


def analyze(t):
    assert t.shape == (24, 9, 40) and np.isfinite(t).all()
    z = t - t.mean(axis=-1, keepdims=True)
    ss = np.sum(z*z, axis=-1, keepdims=True)
    z = np.divide(z, np.sqrt(ss), out=np.zeros_like(z), where=ss > 1e-12)
    noise = z[:, CASES.index('noise')]
    for j, name in enumerate(CASES):
        x = z[:, j]
        a, b = x[:, :-1], x[:, 1:]
        denom = np.sum(a*a + b*b, axis=1) / 2
        lag = np.divide(np.sum(a*b, axis=1), denom, out=np.zeros(len(x)), where=denom > 0)
        diff = np.sum((a-b)**2, axis=1)
        check = [1-d/(2*q) if q else 0. for d, q in zip(diff, denom)]
        assert np.max(abs(lag-check)) < 1e-12
        r = average(x, noise)
        leave = [average(x[m], noise[m]) for m in np.arange(24)[:,None] != np.arange(24)]
        assert abs(np.mean(leave)-r) < 1e-12
        yield dict(case=name, adjacent_median=np.median(lag), cross_noise=r,
                   delete_min=min(leave), delete_max=max(leave))


def main():
    start = time.monotonic()
    p = ROOT / 's20-tracks.npz'
    assert sha256(p.read_bytes()).hexdigest() == SOURCE
    with np.load(p, allow_pickle=False) as f:
        rows = [dict(arm=a, **item) for a in ('H','HR','D','DR','P') for item in analyze(f[a])]
    assert len(rows) == 45 and time.monotonic()-start < 60
    with (ROOT / 's20-background.csv').open('x', newline='', encoding='utf8') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
    print('Verified', len(rows), 'conditions and all deletions in', round(time.monotonic()-start, 3), 's')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
