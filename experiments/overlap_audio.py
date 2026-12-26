"""OO-07. Retrospective endpoint check. No audio, per-click times or rows written."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

base = Path(__file__).resolve().parent
sys.argv[1] = 'baseline'
with redirect_stdout(StringIO()):
    audit = runpy.run_path(str(base / 'overlap_offset.py'))
sys.path.insert(0, str(base))
from oo_verify import recount

k = 'sw140b_Coda_25'
clip = audit['may'] / 'S04' / (k+'.flac')
assert sha256(clip.read_bytes()).hexdigest() == '554f19d76e826bab028887259e0635f820003c9a0448b669b9bdefdfbe552087'
data, fs = sf.read(clip)
assert fs == 60000 and data.ndim == 1 and np.isfinite(data).all()
filtered = sosfiltfilt(butter(4, [2000, 20000], fs=fs, btype='bandpass', output='sos'), data)
energy = filtered ** 2
# Index by window center, 12 samples to the left and 12 from the center.
ms = np.pad(np.convolve(energy, np.ones(24)/24, mode='valid'), (12,11))
v = audit['panel']['may'][k]
order = sorted(range(len(v)), key=lambda i: (v[i]['s'], v[i]['e']))
times = {(i,j): round(float(t)*fs) for i, c in enumerate(v) for j,t in enumerate(c['clicks'])}
all_t = np.array(list(times.values()))
assert min(all_t) >= 0 and max(all_t) < len(data)
anchors = []
for q, prev, x, y, touching, aba in recount(v, {'0':0., '1':0.}):
    if touching and aba and x and y:
        pos = order.index(q)
        a, b, c = order[pos-2:pos+1]
        assert b == prev
        anchors.append((a,b,c))
assert len(anchors) == 3 and len(set(sum(anchors, ()))) == 9


def ratio(t, independent=False):
    if not 3012 <= t <= len(ms)-3012:
        return None
    if independent:
        def power(u):
            return sum(float(z)**2 for z in filtered[u-12:u+12])/24
        peak = max(power(u) for u in range(t-60, t+61))
        bg = [power(u) for d in range(600,3001,24) for u in [t-d,t+d]
              if min(abs(int(r)-u) for r in all_t) >= 180]
    else:
        d = np.arange(600,3001,24)
        win = np.r_[t-d, t+d]
        keep = (abs(win[:,None]-all_t) >= 180).all(axis=1)
        bg = ms[win[keep]]
        peak = ms[t-60:t+61].max()
    if len(bg) < 25 or np.median(bg) <= 0:
        return None
    return 10*np.log10(peak/np.median(bg))


def isolated(key, width):
    return all(i == key or abs(times[key]-t) >= width for i,t in times.items())


def strong(r):
    return r is not None and r >= 10


def test():
    levels = []
    controls = []
    stats = []
    counts = []
    for a,b,c in anchors:
        marks = [(a,0),(b,0),(c,0),(a,len(v[a]['clicks'])-1),(b,len(v[b]['clicks'])-1)]
        s, t, u, end_a, end_b = [times[m] for m in marks]
        guard = min(t-s, u-t, end_a-u, end_b-u) > 120
        observed = []
        for key in marks:
            tick = times[key]
            value = ratio(tick)
            independent = ratio(tick, True)
            assert (value is None and independent is None) or abs(value-independent) < 1e-8
            observed.append([strong(value), isolated(key,60), isolated(key,300)])
            levels.append(value)
            for offset in [-2400,-1200,1200,2400]:
                center = tick+offset
                if min(abs(all_t-center)) >= 300:
                    controls.append(ratio(center))
        m = np.array(observed)
        stats.append([guard, m[:,0].all(), (m[:,0] & m[:,1]).all() and guard, m.all() and guard])
        counts += observed
    q = np.array(counts)
    print('OO-07 single 60 kHz clip, verified hashes, 3 triples, 15 endpoints')
    print('assessable, >=10 dB, isolated 1ms, isolated 5ms, level+1, level+5',
          sum(x is not None for x in levels), *q.sum(0), (q[:,0] & q[:,1]).sum(), q.all(1).sum())
    print('triples order robust, all strong, all + order + 1ms, all + order + 5ms',
          *np.sum(stats,axis=0))
    print('control windows remote from annotations, assessable, strong',
          len(controls), sum(x is not None for x in controls), sum(map(strong, controls)))
    good = [x for x in levels if x is not None]
    if good:
        print('real mark dB min median max', *(f'{x:.2f}' for x in np.percentile(good,[0,50,100])))
    passing = [sum(isolated(key,300) and strong(ratio(t)) for key,t in times.items() if key[0]==r)
               for r in sum(anchors, ())]
    print('of 9 rows, >=3 strong and isolated marks', sum(n>=3 for n in passing))
    print('direct energy evaluation agrees at all real marks')


test()
