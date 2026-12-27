"""PC-04. Post-score falsification of the unordered context result."""
import contextlib
import io
from math import isfinite, log1p
from pathlib import Path
import sys

import numpy as np
import pursuit_clock as pc


def known(z):
    return (z, 0.) if isfinite(z) else (0., 1.)


def matrix(rows, tags, window):
    by_id = {m.key: m for stream in tags.values() for m in stream}
    x, hour = [], []
    for r in rows:
        lo, _, run = [s*1000 for s in window[r.tag[:3]]]
        t = by_id[r.key].start
        last = max((m for m in tags[r.tag] if lo <= m.start and m.end <= t), key=lambda m: m.end)
        recent = by_id[r.ids[3]]
        assert recent.end <= last.end
        dt = (last.start-recent.start)/1000
        change = (last.depth-recent.depth)/dt if dt > 0 else np.nan
        elapsed = (t+1000-lo)/3600000
        timing = elapsed, elapsed**2, max(0., (t+1000-run)/60000)
        flags = (log1p(last.length), int(last.buzz), int(last.speed < -.5), int(last.speed > .5))
        phase = known(last.depth)+known(last.speed)+flags+known(change)
        a = r.joint
        x.append(r.b+timing+phase+a[:5]+a[7:]+a[5:7])
        hour.append(int(elapsed))
    x = np.array(x)
    assert x.shape == (len(rows), 34) and np.isfinite(x).all()
    return x, np.array([r.y for r in rows]), np.array(hour)


def fit(train, test, check):
    x, y = train[:2]
    v, actual = test[:2]
    av, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1.
    x, v = (x-av)/sd, (v-av)/sd
    yc = y-y.mean()
    forecast = []
    for k in (26, 32, 34):
        # Eliminate unpenalized intercept after standardization.
        z = x[:, :k]
        center = z.mean(axis=0)
        z = z-center
        scale = .1*len(y)
        w = np.linalg.solve(z.T@z+scale*np.eye(k), z.T@yc)
        pred = y.mean()+(v[:, :k]-center)@w
        if check:
            raw = np.column_stack((np.ones(len(x)), x[:, :k]))
            aug = np.vstack((raw, np.column_stack((np.zeros(k), np.eye(k)*np.sqrt(scale)))))
            beta = np.linalg.lstsq(aug, np.r_[y, np.zeros(k)], rcond=None)[0]
            assert np.max(abs(pred-beta[0]-v[:, :k]@beta[1:])) < 1.e-8
        forecast.append(np.clip(pred, 0., pc.CAP))
    return (np.array(forecast).T-actual[:, None])**2


def saving(err, name=None):
    assert len(err)
    mse = err.mean(axis=0)
    pair = 1-mse[-1]/mse[:2]
    if name:
        print(name, len(err), 'MSE', *('%.7f' % z for z in mse),
              'gain_pct', *('%.5f' % (100*z) for z in pair))
    return pair


def rotate(x, rows, rng):
    v = x.copy()
    for tag in sorted({r.tag for r in rows}):
        groups = {r.ids[:2]: r.joint[5:7] for r in rows if r.tag == tag}
        values = np.roll(list(groups.values()), rng.integers(1, len(groups)), axis=0)
        shifts = dict(zip(groups, values))
        for i, r in enumerate(rows):
            if r.tag == tag:
                v[i, -2:] = shifts[r.ids[:2]]
    return v


def errors(tables, verify=True):
    return {d: fit(tables[other], tables[d], verify) for d, other in (pc.DAYS, pc.DAYS[::-1])}


def run(tags, window):
    offsets = (-10000, 0, 10000)
    with contextlib.redirect_stdout(io.StringIO()):
        sample = {k: pc.select(tags, window, k) for k in offsets}
    rows = sample[0]
    orig = {d: matrix(rows[d], tags, window) for d in pc.DAYS}
    main = errors(orig)
    full, partial = [], []
    for d, e in main.items():
        full.append(saving(e, 'nominal '+d))
        for tag in sorted({r.tag for r in rows[d]}):
            a = e[[r.tag == tag for r in rows[d]]]
            partial.append(saving(a, tag)[1])
        before = e[[r.before for r in rows[d]]]
        saving(before, 'early '+d)
        hours = orig[d][2]
        cuts = [saving(e[hours != h])[1] for h in sorted(set(hours))]
        print(d, 'delete one hour', len(cuts), 'pace gain_pct %.5f to %.5f'
              % (min(cuts)*100, max(cuts)*100))
        partial += cuts

    common = {d: set.intersection(*[{r.key for r in sample[k][d]} for k in offsets])
              for d in pc.DAYS}
    same = {}
    for k in offsets:
        common_rows = {d: sorted([r for r in sample[k][d] if r.key in common[d]],
                                 key=lambda r: r.key) for d in pc.DAYS}
        ds = {d: matrix(common_rows[d], tags, window) for d in pc.DAYS}
        for d, (v, y, h) in ds.items():
            b = np.column_stack((v[:, :26], y, h))
            assert np.array_equal(same.setdefault(d, b), b)
        for d, e in errors(ds).items():
            gain = saving(e, 'common %d %s' % (k, d))
            if k:
                partial.append(gain[1])

    rng = np.random.default_rng(413716)
    null = []
    for _ in range(199):
        shifted = {d: (rotate(v, rows[d], rng), y, h) for d, (v, y, h) in orig.items()}
        null.append(min(saving(e)[1] for e in errors(shifted, False).values()))
    score = min(v[1] for v in full)
    higher = sum(val >= score for val in null)
    print('pace min_pct %.5f rotations_at_least %d/199 pass %s' %
          (100*score, higher, np.min(full) >= .03 and min(partial) > 0 and higher < .05*199))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    run(*pc.data(*map(Path, sys.argv[1:])))
