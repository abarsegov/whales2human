"""DE-01. Python 3.11+, NumPy. See depth-envelope.md for pins and invocation."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
import importlib.util
import math
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from depth_certificate import certify

PIN = '94d04c245e9f54198d1dd693e110be076c3294f2302e46d67cb64775448bebb4'
DATA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
NS = 10**9
DATES = {
    'sw14_119': ('ab', 187017), 'sw15_061': ('bc', 383384),
    'sw15_090': ('ab', 144972), 'sw18_140': ('ab', 209346),
    'sw19_241': ('ab', 423011), 'sw21_215': ('ab', 1357005)
}


def reference(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('need original T-1581 score.py, LF')
    spec = importlib.util.spec_from_file_location('pinned', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def audit_primary(path):
    """Rebuild half-open bins on absolute 10 s indices directly from clall."""
    selected = {day + tag: (day, tag, pos * offset * 10**7)
                for day, (tags, offset) in DATES.items() for pos, tag in enumerate(tags)}
    bins = defaultdict(list)
    with path.open('rb') as src:
        next(src)
        for raw in src:
            row, seconds, name, z = raw.split()
            info = selected.get(name[1:-1].decode())
            if not info:
                continue
            day, tag, delta = info
            t = round(Decimal(seconds.decode()) * NS) + delta
            bins[day, tag, t // (10*NS)].append(
                (t, float(z) if z != b'NA' else math.nan, int(row[1:-1])))
    for marks in bins.values():
        marks.sort()

    def speed(b):
        return 10 * (b[-1][1] - b[0][1]) / ((b[-1][0] - b[0][0]) / NS)

    def pace(b):
        if len(b) < 6 or b[-1][0] - b[0][0] < 6*NS:
            return 0
        if any(not math.isfinite(x[1]) for x in b):
            return 0
        gaps = [p[0] - q[0] for p, q in zip(b[1:], b)]
        return median(gaps)/NS if min(gaps) >= NS/4 and max(gaps) <= NS*1.5 else 0

    found = {}
    for day, (tags, _) in DATES.items():
        for k in sorted(j for d, t, j in bins if d == day and t == tags[0] and j%4 == 0):
            past = [[bins.get((day, t, k+v), []) for v in range(3)] for t in tags]
            m = [[pace(b) for b in stream] for stream in past]
            if min(map(min, m)) == 0:
                continue
            z = [a[2][-1][1] for a in past]
            dist = abs(z[0]-z[1])
            if min(z) < 100 or dist < 10:
                continue
            x, y = [np.array([a[0] for b in group for a in b], dtype=np.int64)
                    for group in past]
            diffs = np.subtract.outer(x, y)
            d = np.sort(diffs[abs(diffs) <= 3*NS])
            sizes = np.searchsorted(d, d+4000000, side='right') - np.arange(len(d))
            if np.any((sizes >= 4) & (5*sizes >= min(len(x), len(y)))):
                continue
            for i, j in [(0, 1), (1, 0)]:
                f = bins.get((day, tags[j], k+3), [])
                if len(f) < 2 or f[-1][0]-f[0][0] < 6*NS or not math.isfinite(speed(f)):
                    continue
                s = 1 if z[i] > z[j] else -1
                key = (day, tags[i]+tags[j], 10*k, past[i][-1][-1][2],
                       past[j][-1][-1][2], f[0][2], f[-1][2])
                q = np.clip(np.log(m[i][0]/m[i][1])/np.log(1.2), -1, 1)
                vals = [q, s*speed(f)] + [s*speed(b) for r in (i,j) for b in past[r]]
                vals += [z[i], z[j], dist, s, *m[j], *sorted(m[i][:2]), m[i][2]]
                assert key not in found
                found[key] = vals
    return found


def rebuild(ref, records, other, offset=0, strict=False):
    rows = list(ref.cases(records, shift=offset, strict=strict, audit=other is not None))
    if other is not None:
        assert len(other) == len(rows) == 716 and set(other) == {r[:7] for r in rows}
        np.testing.assert_allclose([other[r[:7]] for r in rows], [r[7:] for r in rows],
                                   atol=2e-12, rtol=0)
    days = np.array([t[0] for t in rows])
    q, y, *cols = np.array([r[7:] for r in rows]).T
    x = np.array(cols).T
    base = np.empty(len(y))
    max_err = 0.
    for d in DATES:
        test = days == d
        fit = ~test
        base[test], _ = ref.forecast(x, y, q, fit, test)
        # Independent augmented least-squares solve with explicit free intercept.
        scale = np.std(x[fit], axis=0)
        a = np.column_stack([np.ones(len(x)), (x-np.mean(x[fit], axis=0))/np.where(scale,scale,1)])
        aug = np.vstack([a[fit], math.sqrt(10)*np.eye(a.shape[1])[1:]])
        estimate = np.linalg.lstsq(aug, np.r_[y[fit], np.zeros(x.shape[1])], rcond=None)[0]
        max_err = max(max_err, max(abs(a[test]@estimate-base[test])))
    assert max_err < 1e-9
    # Median gaps are integral half-nanoseconds. Reconstruct exact ratios for ties.
    halves = x[:,13:15] * 2e9
    assert np.max(abs(halves-np.rint(halves))) < 1e-5
    cue = []
    for (a,b), p in zip(np.rint(halves).astype(int), q):
        assert (b > a) == (p != 0)
        v = F(int(b),int(a)) - 1
        assert abs(min(1, math.log1p(float(v))/math.log(1.2))-abs(p)) < 1e-12
        cue.append(v if p >= 0 else -v)
    print('cases', len(rows), 'date counts', [int(sum(days==d)) for d in DATES],
          'ridge agrees within 1e-9')
    return days, y-base, q, cue

def project(cue, r, weights, odd, cap):
    """Exact arithmetic on the supplied residuals, tied ratios pooled."""
    out = [F() for _ in r]
    for side in ([0] if odd else [1,-1]):
        ids = defaultdict(list)
        for i, z in enumerate(cue):
            if z and (not side or z*side > 0):
                ids[abs(z)].append(i)
        blocks = []
        for z in sorted(ids):
            which = ids[z]
            a = sum(weights[i] for i in which)
            b = sum(weights[i]*r[i]*(1 if cue[i] > 0 else -1) for i in which)
            blocks.append((b, a, which))
            while len(blocks) >= 2:
                v, w, left = blocks[-2]
                t, h, right = blocks[-1]
                if v*h <= t*w:
                    break
                blocks[-2:] = [(v+t, w+h, left+right)]
        for t, h, group in blocks:
            c = max(F(), t/h)
            if cap is not None:
                c = min(c, F(cap))
            for i in group:
                out[i] = c if cue[i] > 0 else -c
        # At an uncapped solution no increase of a whole suffix should help.
        if cap is None:
            gradient = F()
            for z in sorted(ids, reverse=True):
                gradient += sum(weights[i]*(r[i]-out[i])*(1 if cue[i]>0 else -1) for i in ids[z])
                assert gradient <= 0
    return out


def bound(label, days, resid, cue, odd=False, cap=None, detail=False):
    groups = list(dict.fromkeys(days))
    sizes = {g:int(np.sum(days==g)) for g in groups}
    w = [F(1,len(groups)*sizes[g]) for g in days]
    r = list(map(F, map(float, resid)))
    u = project(cue, r, w, odd, cap)
    lower, upper = certify(cue, r, w, u, odd=odd, cap=cap)
    base = sum(wi*ri**2 for ri,wi in zip(r,w))
    gain = sum(wi*(ri**2-(ri-ui)**2) for ri,ui,wi in zip(r,u,w))
    assert 0 <= gain and F(lower) <= gain <= F(upper)
    if cap is None:
        assert gain == sum(wi*ui*ui for wi,ui in zip(w,u))
    change = resid**2-(resid-np.array(list(map(float,u))))**2
    delta = [float(change[days==d].mean()) for d in groups]
    assert abs(np.mean(delta)-float(gain)) < 1e-10
    peak = max(map(abs,u))
    print(label, 'MSE %.8f saving %.9f best_pct %.8f' %
          (float(base), float(gain), float(100*gain/base)),
          'below_1pct', F(upper)*100 < base, 'wins', sum(x>1e-12 for x in delta),
          'peak %.6f n=%d' % (float(peak),sum(abs(x)==peak for x in u)))
    if detail:
        print('  bounds',lower,upper,'zero rows',u.count(0),'levels',len(set(u)))
        print('  date savings', ' '.join('%.7f'%v for v in delta))
        for val in sorted(set(u)):
            if val:
                mask = [i for i,x in enumerate(u) if x==val]
                vals = [float(abs(cue[i]))+1 for i in mask]
                print('  adjustment %+.7f ratio %.6f-%.6f n=%d dates=%d' %
                      (float(val),min(vals),max(vals),len(vals),len(set(days[mask]))))
    return gain,base


def run(table, score):
    if not __debug__:
        raise RuntimeError('requires assertions')
    assert sha256(table.read_bytes()).hexdigest() == DATA
    ref = reference(score)
    other = audit_primary(table)
    data = ref.load(table)
    days,r,q,cue = rebuild(ref, data, other)
    counts = [(sum((days==d)&(q>0)),sum((days==d)&(q<0))) for d in DATES]
    assert counts == [(58,49),(73,55),(97,63),(80,45),(46,36),(70,44)]
    history,fixed = [np.mean([np.mean(a[days==d]**2) for d in DATES]) for a in (r,r-.5*q)]
    assert ('%.6f'%history,'%.6f'%fixed) == ('5.796230','5.872748')
    print('independent keys, features and outcomes agree',len(other),'original %.8f fixed %.8f'%(history,fixed))
    full,base = bound('full',days,r,cue,detail=True)
    clipped = [max(-F(1,5),min(F(1,5),z)) for z in cue]
    for label,order,odd,cap in [('cap',cue,False,.5), ('odd',cue,True,None),
                                 ('both',cue,True,.5), ('clipped',clipped,False,None)]:
        value,_ = bound(label,days,r,order,odd,cap)
        assert 0 <= value <= full
    dated = F()
    for date in DATES:
        keep = days != date
        bound('omit '+date,days[keep],r[keep],[z for z,b in zip(cue,keep) if b])
        dated += bound('only '+date,days[~keep],r[~keep],[z for z,b in zip(cue,keep) if not b])[0]
    assert dated/len(DATES) >= full
    print('date-specific unrestricted best_pct %.8f'%float(100*dated/len(DATES)/base))
    for label,offset,strict in [('minus2',-2,False),('plus2',2,False),('strict',0,True)]:
        days,r,q,cue = rebuild(ref,data,None,offset,strict)
        bound(label,days,r,cue)
    print('all checks passed')


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]))
