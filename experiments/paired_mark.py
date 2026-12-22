"""SP-03. python -I paired_mark.py INPUT_ROOT alongside SP-01, SP-02 and #616."""
from collections import Counter
from functools import lru_cache
import hashlib
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paired_correction as cc
import paired_peak as sp
vm = sp.vm
raw = (HERE/'receiver_sample.py').read_bytes()
digest = hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
assert digest == '701d36fb39993c4d7379447fd41bcee559001bc7'
import receiver_sample as rs


def audit(root, rows):
    calls, dates = vm.load(root)
    flags = vm.flags(calls, dates)

    @lru_cache(None)
    def sensor(tag):
        return vm.sensors(root, tag, dates[tag])

    @lru_cache(None)
    def links(x, y):
        full = rs.clock(x, y, calls[x], calls[y])
        timed = [(u, v) for u in calls[x] for v in calls[y]
                 if abs(v.start-u.start-full) <= 1.5 and vm.same(u, v)]
        marked = {u.row: v for u, v in rs.unique(timed)}
        span = sorted((v for v in calls[y] if v.valid), key=lambda v: v.start)
        return full, marked, span[0].start, span[-1].end

    def local(c):
        x, y = c['pair']
        full, marked, left, right = links(x, y)
        b = marked.get(c['row'])
        if b is None or not rs.nonwearer(b) or not left <= b.end <= right:
            return None
        hist = (v for v in calls[y] if v.claimed and b.end-30 <= v.end <= b.end)
        if any((y, v.row) in flags for v in hist):
            return None
        p, q, fs = sensor(y)
        j, k, h = vm.index(fs, b.start), vm.index(fs, b.end), round(10*fs)
        if j < h or k+h >= len(p) or not all(np.isfinite(z[j-h:k+h+1]).all() for z in (p, q)):
            return None
        return k, p[k+h]-p[k]

    def key(c):
        return tuple(c['pair']), c['row']

    table = vm.build(root, verbose=False)
    ref = {key(c): local(c) for c in table}
    assert len(ref)==206
    n = Counter(c['date'] for c in table if ref[key(c)] is not None)
    print('references among 206', [n[d] for d in sp.DAYS])
    assert [n[d] for d in sp.DAYS]==[15, 8, 60, 33]
    for c in rows:
        x, y = c['pair']
        p, q, fs = sensor(y)
        end = c['t0'] + links(x, y)[0]
        k, h, l = vm.index(fs, end), round(10*fs), round(5*fs)
        assert k/fs <= end+1e-9 and end < (k+1)/fs+1e-9
        actual = p[k], p[k]-p[k-h], q[k], abs(q[k]-q[k-l]), p[k+h]-p[k]
        np.testing.assert_allclose(actual, [*c['x'][:4], c['y']], atol=1e-9, rtol=0)
        b = ref[key(c)]
        c.update(k=k, stop=k+h, end=end, marked=b is not None, fs=fs,
                 pitch=(q[k-l], q[k]), max_step=abs(np.diff(q[k-l:k+1])).max())
        if b is not None:
            c.update(shift=b[0]-k, dy=b[1]-c['y'])


def blocks(rows):
    out = []
    for c in sorted(rows, key=lambda c:(c['pair'][1], c['k'], c['row'])):
        if not out or out[-1][-1]['pair'][1]!=c['pair'][1] or c['k']>=out[-1][-1]['stop']:
            out.append([])
        out[-1].append(c)
    return out


def main(root):
    rows = sp.get_cases(root)
    audit(root, rows)
    days = np.array([r['date'] for r in rows])
    assert len(rows)==109 and [(days==d).sum() for d in sp.DAYS]==[10,18,48,33]
    y = np.array([r['y'] for r in rows])
    X = np.array([r['x'] for r in rows])
    X = np.column_stack([X, np.log1p(np.maximum(0, X[:,[4,0]])/10)])
    Z = np.column_stack([X, [r['peak'] for r in rows]])
    result = []
    for j, d in enumerate(sp.DAYS):
        tr = days!=d
        a, _ = sp.fit(X, y, tr, True)
        b, _ = sp.fit(Z, y, tr, True)
        err = np.column_stack(((y-a)**2, (y-b)**2))[~tr]
        np.testing.assert_allclose(err.mean(0), cc.REFERENCE[j], atol=1e-6, rtol=0)
        z = abs((X[~tr,3]-X[tr,3].mean())/X[tr,3].std())
        day = [r for r in rows if r['date']==d]
        n = len(day)
        saving = err[:,0]-err[:,1]
        for c, g in zip(day, saving):
            c['gain'] = g
        marked = np.array([r['marked'] for r in day])
        cells = blocks(day)
        print(d, 'n / blocks / largest', n, len(cells), max(map(len,cells)))
        assert sum(map(len, cells))==n
        def split(mask, name):
            print(' ', name, mask.sum(), 'contribution %.8f' % (saving[mask].sum()/n),
                  'within', '%.8f' % saving[mask].mean() if mask.any() else 'NA')
            return saving[mask].sum()/n
        m = split(marked, 'marked')
        u = split(~marked, 'other')
        t = split(z>5, 'pitch change above 5 SD')
        assert abs(m+u-saving.mean())<1e-9
        result.append((m, u, t))
        if marked.any():
            seen = [c for c in day if c['marked']]
            print('  changed cutoffs / max samples / max seconds / max delta y (m)',
                  sum(c['shift']!=0 for c in seen), max(abs(c['shift']) for c in seen),
                  '%.5f %.7f' % (max(abs(c['shift'])/c['fs'] for c in seen),max(abs(c['dy']) for c in seen)))
        if d=='2015-03-19':
            c = day[np.argmax(z)]
            print('  extreme row / A B / marked / B end (s) / fs / index', c['row'], *c['pair'],
                  c['marked'], '%.6f' % c['end'], c['fs'], c['k'])
            print('  pitch degrees before / now / max step / depth m / abs z',
                  '%.6f %.6f %.6f %.6f %.6f' % (*c['pitch'], c['max_step'], c['x'][0], z.max()))
            print('  majority from other rows', u>m if marked.any() else 'no comparison')
            omit = []
            for group in cells:
                g = sum(r['gain'] for r in group)
                print('  B / n / marked / contribution', group[0]['pair'][1], len(group),
                      sum(r['marked'] for r in group), '%.8f' % (g/n))
                if n>len(group):
                    omit.append((saving.sum()-g)/(n-len(group)))
            if omit:
                print('  omit one block min / max %.8f %.8f' % (min(omit), max(omit)))
    m, u, t = np.mean(result, axis=0)
    print('equal-date marked / other / separately above 5 SD %.8f %.8f %.8f' % (m,u,t))
    assert abs(m+u-.16138156)<1e-7
    print('sample, reference and accounting checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
