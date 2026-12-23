import csv, math, sys
from pathlib import Path
import numpy as np
from scipy.io import loadmat

root = Path(sys.argv[1])
with (root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
traces = {}
for tag in 'ab':
    d = loadmat(root / ('S06/sw15_090' + tag + 'prh10.mat'), variable_names=['p', 'fs'])
    traces[tag] = (np.ravel(d['p']), float(np.ravel(d['fs'])[0]))

def series(tag, start):
    p, fs = traces[tag]
    def median(k):
        lo = math.ceil((start + k) * fs - 1e-9)
        hi = math.ceil((start + k + 1) * fs - 1e-9)
        if lo < 0 or hi > len(p) or lo >= hi: raise ValueError('window outside trace')
        x = p[lo:hi]
        if not np.isfinite(x).all(): raise ValueError('nonfinite pressure')
        return float(np.median(x))
    return {k: median(k) for k in range(-22, 21)}

def crossing(z):
    for k in range(1, 21):
        d = z[k] - z[0]
        if abs(d) >= 3: return k, d
    return None

def rms(a,b):
    return float(np.sqrt(np.mean(np.square([(a[k]-a[0])-(b[k]-b[0]) for k in range(1,21)]))))

print('Recorded openings; native one-second half-open medians, sample zero at tag time zero.')
print('Prior = z(-2)-z(-22); crossing = first k=1..20 with |z(k)-z(0)| >= 3 m.')
print('RMS = RMS of (A[k]-A[0])-(B[k]-B[0]), k=1..20; B shifts apply only to B.')
for ai, bi, expected in [(2058,2343,16),(2136,2421,10),(2217,2504,12)]:
    ar, br = rows[ai-2], rows[bi-2]
    assert ar['Tag']=='sw090a' and br['Tag']=='sw090b'
    at, bt = float(ar['TsTo']), float(br['TsTo'])
    a, b = series('a',at), series('b',bt)
    ca, cb = crossing(a), crossing(b)
    print(f'lines {ai}/{bi}: prior A={a[-2]-a[-22]:+.4f} B={b[-2]-b[-22]:+.4f} m')
    for shift in (0, -.5, .5):
        bs = b if shift == 0 else series('b',bt+shift)
        print(f'  B shift {shift:+.1f}s: crossing A={ca} B={crossing(bs)}; post RMS={rms(a,bs):.4f} m')
    if ca is None or cb is None or ca[0] != expected or cb[0] != expected:
        raise RuntimeError(f'parent crossing mismatch, expected {expected}')
print('All three parent crossing seconds reproduced.')
