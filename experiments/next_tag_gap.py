"""NG-01. Predict the interval after a B click with prefixes from paired tags."""
import os
os.environ.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
from collections import defaultdict
from itertools import permutations
from pathlib import Path
from bisect import bisect_right
import math
import sys

import numpy as np
from scipy.special import expit
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hunt_phase as hp


def detections(x, y):
    """Keep match completion times. Adapted from companion_stop.shared in #1229."""
    gx, gy = np.diff(x), np.diff(y)
    i = np.arange(len(x)-4)
    near = y.searchsorted(x[i])
    found = []
    for step in range(-9, 10):
        j = near + step
        ok = (j >= 0) & (j+4 < len(y))
        a, b = i[ok], j[ok]
        same = np.abs(x[a]-y[b]) < 2.5
        for k in range(4):
            same &= np.abs(gx[a+k]-gy[b+k]) < .002
        found.append(np.maximum(x[a[same]+4], y[b[same]+4]))
    return np.concatenate(found)


def view(a, z, cut):
    r = a.searchsorted(cut, side='right')
    left = a.searchsorted(cut-60, side='right')
    last = np.maximum(0, r-1)
    age = cut - a[last]
    ok = (r-left >= 12) & (age <= 30) & np.isfinite(z[last]) & (z[last] >= 200)
    return ok, (age >= 5)


def audit(a, za, b, zb, idx, buf, keep, X, y):
    """Rebuild sampled positive and negative eligibility decisions using prefixes."""
    rows = np.cumsum(keep)-1
    for j in np.unique(np.r_[np.arange(0, len(idx), 307), np.flatnonzero(keep)[::251]]):
        i = idx[j]
        t = b[i]
        prefix = b[:i+1]
        left = bisect_right(prefix, t-60)
        short = bisect_right(prefix, t-10)
        history = prefix[left:]
        h = t-b[i-1]
        ok = (t-60 >= b[0] and t-buf-120 >= a[0] and t+5 <= b[-1] and t <= a[-1]
              and len(history) >= 12 and .2 < h <= 2 and math.isfinite(zb[i]) and zb[i] >= 200)
        flags = []
        for cut in (t-buf-60, t-buf):
            stop = bisect_right(a, cut)
            pre = a[:stop]
            ok = (ok and stop-bisect_right(pre, cut-60) >= 12 and cut-pre[-1] <= 30
                  and math.isfinite(za[stop-1]) and za[stop-1] >= 200)
            flags.append(bool(stop and cut-pre[-1] >= 5))
        assert ok == bool(keep[j])
        if ok:
            k = i
            while k and b[k]-b[k-1] < 480 and t-b[k] < 3600:
                k -= 1
            row = [1., h, h*h, math.log1p(len(prefix)-short), math.log1p(short-left),
                   math.log1p(sum(v-u >= 5 for u,v in zip(history, history[1:]))),
                   zb[i]/1000, (zb[i]-zb[left])/100 if math.isfinite(zb[left]) else 0,
                   math.log1p(min(3600, t-b[k])), *flags]
            np.testing.assert_allclose(X[rows[j]], row, atol=1e-11, rtol=0)
            assert (b[i+1]-t >= 5) == y[rows[j]]


def events(a, za, b, zb, det, buf):
    i = np.arange(1, len(b)-1)
    t = b[i]
    h = t-b[i-1]
    left = b.searchsorted(t-60, side='right')
    cutoff = t-buf
    older, stale = view(a, za, cutoff-60)
    recent, current = view(a, za, cutoff)
    keep = ((t-60 >= b[0]) & (cutoff-120 >= a[0]) & (t+5 <= b[-1]) & (t <= a[-1])
            & (i+1-left >= 12) & (h > .2) & (h <= 2) & np.isfinite(zb[i]) & (zb[i] >= 200)
            & recent & older)
    j = i[keep]
    l = left[keep]
    now = t[keep]
    short = b.searchsorted(now-10, side='right')
    gaps = np.r_[0., np.diff(b)]
    nlong = np.cumsum(gaps >= 5)
    start = np.maximum.accumulate(np.where(gaps >= 480, b, b[0]))
    X = np.column_stack([np.ones(len(j)), h[keep], h[keep]**2,
                         np.log1p(j+1-short), np.log1p(short-l), np.log1p(nlong[j]-nlong[l]),
                         zb[j]/1000, np.where(np.isfinite(zb[l]), (zb[j]-zb[l])/100, 0.),
                         np.log1p(np.minimum(now-start[j], 3600)), stale[keep], current[keep]])
    follow = gaps[j+1]
    y = follow >= 5
    diff = np.sum((b.searchsorted(now+5, side='left') == j+1) != y)
    clear = det.searchsorted(now, 'right') == det.searchsorted(now-60, 'right')
    audit(a, za, b, zb, i, buf, keep, X, y)
    assert np.isfinite(X).all()
    return np.column_stack([X, y, clear, follow < 480]), diff


def build(m, clicks, dates, buffers):
    sets = {k: defaultdict(list) for k in buffers}
    mismatch = defaultdict(int)
    keys = set()
    for date, groups in dates.items():
        for number, g in enumerate(groups):
            times = {}
            for tag, shift in g.items():
                t,z = clicks[tag]
                lo,hi = m.cs.SPAN.get((date, number, tag), (m.LATE.get(tag,0), np.inf))
                take = (t >= lo) & (t <= hi) & (t+shift >= m.cs.QUIET.get(date,-np.inf))
                times[tag] = (t[take]+shift, z[take])
            cache = {}
            for a,b in permutations(g, 2):
                assert (date,a,b) not in keys and a != b
                keys.add((date,a,b))
                key = tuple(sorted((a,b)))
                if key not in cache:
                    x,y = times[a][0],times[b][0]
                    cache[key] = np.union1d(detections(x,y), detections(y,x))
                for buf in buffers:
                    d, err = events(*times[a], *times[b], cache[key], buf)
                    sets[buf][date].append(d)
                    mismatch[buf] += err
    for buf in buffers:
        print('buffer',buf,'directions',len(keys),'label boundary disagreements',mismatch[buf])
    return {k:{d:np.concatenate(z) for d,z in v.items()} for k,v in sets.items()}


def fit(x, y):
    x = np.ascontiguousarray(x)
    assert y.max() > y.min()
    b = np.zeros(x.shape[1])
    b[0] = math.log(y.mean()/(1-y.mean()))
    p = np.ones_like(b)
    p[0] = 0
    def cost(q):
        z = x@q
        return np.logaddexp(0, z).sum() - y@z + .5*(p*q)@q
    for _ in range(60):
        a = expit(x@b)
        grad = x.T@(a-y) + p*b
        if np.max(np.abs(grad)) < 1e-6:
            return b
        J = (x.T*(a*(1-a)))@x + np.diag(p)
        step = np.linalg.solve(J, grad)
        old = cost(b)
        for k in range(28):
            rate = 2.**(-k)
            trial = b-rate*step
            if cost(trial) <= old - .0001*rate*(grad@step) + 1e-9:
                b = trial
                break
        else:
            raise ArithmeticError('line search')
    raise ArithmeticError('gradient did not converge')


def train(data):
    a = np.concatenate(list(data))
    return [fit(a[:,:k], a[:,11]) for k in [9,10,11]]


def predict(a, models):
    y = a[:,11]
    z = np.stack([a[:,:len(b)]@b for b in models], axis=1)
    loss = np.logaddexp(0, z*(1-2*y[:,None])).mean(axis=0)
    brier = ((expit(z)-y[:,None])**2).mean(axis=0)
    return np.r_[loss, brier, models[-1][-1]]


def counts(a):
    flag = a[:,10] > 0
    y = a[:,11] > 0
    return [len(a), y.sum(), flag.sum(), (flag & y).sum()]


def show(label, scores, data, detail=False, test=True):
    keys = sorted(scores)
    print(label, 'dates', len(keys), 'rows outcomes cue joint', *counts(np.concatenate([data[d] for d in keys])))
    a = np.stack([scores[d] for d in keys])
    gains = (a[:,:2]-a[:,2:3])*1000
    if detail:
        print('date  rows outcomes cue joint  H-N S-N per1000  N slope')
        for i,d in enumerate(keys):
            print(d, *counts(data[d]), '%.6f %.6f %.6f' % (*gains[i],a[i,-1]))
    print('logloss H S N then Brier H S N', ' '.join('%.9f' % x for x in a[:,:6].mean(axis=0)))
    wins = ((gains > 0).all(axis=1)).sum()
    pos = (a[:,-1] > 0).sum()
    print('gain per1000 %.6f %.6f' % tuple(gains.mean(axis=0)), 'both win', wins, 'positive slopes', pos)
    n = len(keys)
    if n < 2:
        print('insufficient dates')
        return
    r = gains[:,1]
    margin = student.ppf(.975,n-1)*r.std(ddof=1)/np.sqrt(n)
    omit = (gains.sum(axis=0)-gains)/(n-1)
    print('S-N t interval %.6f %.6f' % (r.mean()-margin,r.mean()+margin),
          'omission minima %.6f %.6f' % tuple(omit.min(axis=0)))
    if test:
        support = n >= 6 and all(len(np.unique(data[d][:,k])) == 2 for d in keys for k in [10,11])
        success = ((gains.mean(axis=0) > 0).all() and (omit > 0).all()
                   and 3*wins >= 2*n and 3*pos >= 2*n)
        print('criterion', ('pass' if success else 'fail') if support else 'inconclusive')
    return gains


def held(label, data, detail=False):
    scores = {}
    for d, a in sorted(data.items()):
        if not len(a):
            print('unsupported',d)
            continue
        models = train([v for k,v in data.items() if d != k])
        scores[d] = predict(a,models)
    show(label, scores, data, detail)
    return scores


def checks():
    a = np.arange(0., 80.)
    z = np.full(len(a), 200.)
    cut = np.array([83.999,84.,109.,109.001])
    ok, cue = view(a,z,cut)
    assert ok.tolist() == [True,True,True,False] and cue.tolist() == [False,True,True,True]
    b = np.delete(a, [31,32,33,34])
    assert b[31]-b[30] == 5
    np.testing.assert_array_equal(detections(a[:5],a[:5]+.5),[4.5])
    rng = np.random.default_rng(175501)
    toy = {}
    for d in range(9):
        x = rng.normal(size=(2000,8))
        s = rng.binomial(1,.2,2000)
        n = rng.binomial(1,.2,2000)
        y = rng.binomial(1,expit(-3 + .3*x[:,0] + 1.5*n))
        toy[d] = np.column_stack([np.ones(2000), x, s, n, y])
    res = np.stack(list(held('planted', toy).values()))
    assert (res[:,-1] > 0).all() and (res[:,:2].mean(axis=0) > res[:,2].mean()).all()


def main(root, path):
    if not __debug__:
        raise ValueError('assertions required')
    checks()
    m = hp.source(root)
    clicks = m.cs.read(str(path))
    near = build(m, clicks, m.ht.NEAR, [3,15])
    far = build(m, clicks, m.ht.FAR, [3])[3]
    print('prefix audit passed')
    base = near[3]
    scores = held('primary', base, True)
    for key, buzz in [('buzz lists',True), ('other dates',False)]:
        show(key, {d:s for d,s in scores.items() if (d in m.BUZZES)==buzz}, base, test=False)
    model = train(base.values())
    show('far', {d:predict(a,model) for d,a in far.items() if len(a)}, far, True, test=False)
    held('no recent matches', {d:a[a[:,12]>0] for d,a in base.items()})
    held('next gap below 480', {d:a[a[:,13]>0] for d,a in base.items()})
    held('buffer 15', near[15])


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
