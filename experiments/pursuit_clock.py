"""PC. Does knowing the order of A's two prior intervals help at B onset + 1 s?"""
from collections import Counter
import hashlib
from math import isfinite, log, log1p
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

import numpy as np

PARENT = '24eefc2e1c067d40fa493fb3d243076550a31cfaa8f4a073bc0d8978a7b8db3d'
DAYS = ('182', '186')
CAP = log(16)


class Case(NamedTuple):
    tag: str
    key: int
    ids: tuple
    b: tuple
    joint: tuple
    order: float
    before: bool
    y: float


def data(script, table):
    raw = script.read_text(encoding='utf-8').strip().encode()
    assert hashlib.sha256(raw).hexdigest() == PARENT
    p = runpy.run_path(str(script))
    return p['read'](table), p['WINDOW']


def summary(h, start):
    trains = [m for m in h if m.good and 60000 <= start-m.end <= 600000]
    if len(trains) < 2:
        return None
    old, new = trains[-2:]
    if not all(isfinite(x) for x in (old.ici, new.ici, new.depth, new.speed)):
        return None
    if min(old.ici, new.ici) <= 0:
        return None
    x, y = log(old.ici), log(new.ici)
    v = (len(trains), log1p((start-new.end)/1000), log1p(new.length),
         new.depth, new.speed, (x+y)/2, abs(y-x))
    return (old, new), v, y-x


def features(start, aa, bb, lo, run):
    # No target object in the predictor. Only the decision clock is given.
    a, b = [[m for m in seq if m.start >= lo and m.end <= start] for seq in (aa, bb)]
    if not b:
        return 'no_B_mark'
    left, right = summary(a, start), summary(b, start)
    if left is None:
        return 'A_pair'
    if right is None:
        return 'B_pair'
    ma, va, sa = left
    mb, vb, sb = right
    ba, bz = [[m for m in seq if m.buzz and start-m.end <= 600000] for seq in (a, b)]
    for marks, opposite in [(ma, b), (mb+tuple(bz[-1:]), a)]:
        if any(abs(m.start-n.start) <= 1000 and abs(m.end-n.end) <= 1000
               for m in marks for n in opposite):
            return 'copy'
    prev = (log1p((start-b[-1].end)/1000), int(start+1000 >= run), len(bz),
            log1p(bz[-1].length) if bz else 0., int(not bz))
    return tuple(m.key for m in ma+mb), prev+vb+(sb,), va+(len(ba),), sa

def select(tags, window, offset=0):
    from pursuit_clock_check import check
    out = {}
    for day in DAYS:
        lo, hi, run = (v*1000 for v in window[day])
        rows = []
        for who, sender in ('ab', 'ba'):
            bb = tags[day+who]
            aa = [m._replace(start=m.start+offset, end=m.end+offset) for m in tags[day+sender]]
            counts = Counter()
            for m in bb:
                if not m.buzz:
                    continue
                t = m.start
                if t < lo or t+16000 > hi:
                    counts['coverage'] += 1
                    continue
                if m.end <= t+1000:
                    counts['short'] += 1
                    continue
                x = features(t, aa, bb, lo, run)
                if isinstance(x, str):
                    counts[x] += 1
                    continue
                ids, own, extra, order = x
                if not offset:
                    pa, pb = [[z for z in seq if z.end <= t] for seq in (aa, bb)]
                    assert features(t, pa, pb, lo, run) == x
                    # Copy timing as a weak mark to leave the selected pair intact.
                    copy = next(z for z in pa if z.key == ids[1])._replace(key=-1, good=False)
                    added = sorted(pb+[copy], key=lambda z: z.end)
                    assert features(t, pa, added, lo, run) == 'copy'
                counts['issued'] += 1
                y = log1p(min(15., (m.end-t-1000)/1000))
                rows.append(Case(day+who, m.key, ids, own, extra, order, t+1000 < run, y))
            print('PC-01', offset, day+who, ' '.join('%s=%d' % p for p in sorted(counts.items())))
        assert len({x.key for x in rows}) == len(rows)
        groups = {x.ids[:2] for x in rows}
        print(day, 'issued', len(rows), 'distinct A pairs', len(groups),
              'capped', sum(abs(x.y-CAP) < 1e-12 for x in rows))
        if not offset:
            assert len(rows) >= 40 and len(groups) >= 10
            assert all(sum(x.tag == day+s for x in rows) >= 10 for s in 'ab')
        out[day] = rows
    other = check(tags, window, offset)
    issued = {x.key: x.ids+(x.y,) for rows in out.values() for x in rows}
    assert issued.keys() == other.keys()
    for k, v in issued.items():
        assert v[:4] == other[k][:4] and abs(v[4]-other[k][4]) < 1.e-10
    print('independent selection and targets agree', len(issued))
    return out

def design(rows):
    x = np.array([r.b+r.joint+(r.order,) for r in rows])
    y = np.array([r.y for r in rows])
    assert x.shape == (len(rows), 22) and np.isfinite(x).all()
    return x, y


def fit(train, test, check):
    x, y = train
    v, actual = test
    av, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1.
    x, v = (x-av)/sd, (v-av)/sd
    yc = y-y.mean()
    forecast = []
    for k in (13, 21, 22):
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
        forecast.append(np.clip(pred, 0., CAP))
    return (np.array(forecast).T-actual[:, None])**2, w[-1]


def report(err, label=None, coef=None):
    loss = err.mean(axis=0)
    gain = 1-loss[2]/loss[:2]
    if label:
        print(label, len(err), 'MSE', *('%.7f' % x for x in loss), 'gain_pct',
              *('%.5f' % (100*x) for x in gain), 'order_beta', '-' if coef is None else '%.6f' % coef)
    return min(gain)


def score(data, label=None):
    all_errors, coefs, gains = {}, [], []
    for held, train in (DAYS, DAYS[::-1]):
        errors, beta = fit(data[train], data[held], label is not None)
        all_errors[held] = errors
        coefs.append(beta)
        gains.append(report(errors, label+' '+held if label else None, beta))
    return min(gains), coefs[0]*coefs[1] > 0., all_errors


def rotate(rows, ds, rng):
    x, y = ds
    z = x.copy()
    for tag in sorted({r.tag for r in rows}):
        cues = {r.ids[:2]: r.order for r in rows if r.tag == tag}
        assert len(cues) > 1
        shifted = dict(zip(cues, np.roll(list(cues.values()), rng.integers(1, len(cues)))))
        for j, r in enumerate(rows):
            if r.tag == tag:
                z[j, -1] = shifted[r.ids[:2]]
    return z, y


def primary(sample):
    ds = {k: design(v) for k, v in sample.items()}
    gain, same, errors = score(ds, 'PC-02 primary')
    rng = np.random.default_rng(13716)
    null = [score({d: rotate(sample[d], ds[d], rng) for d in DAYS})[0] for _ in range(199)]
    ties_or_higher = sum(s >= gain for s in null)
    print('min_pct %.6f same_sign %s rotation_at_least %d/199 pass %s'
          % (gain*100, same, ties_or_higher, gain >= .03 and same and ties_or_higher < .05*199))
    return errors

def stress(sample, errors, tags, window):
    for day in DAYS:
        sub = sample[day]
        for label, mask in [('a', [r.tag.endswith('a') for r in sub]),
                            ('b', [r.tag.endswith('b') for r in sub]),
                            ('before', [r.before for r in sub])]:
            name = 'PC-03 '+day+' '+label
            if any(mask):
                report(errors[day][mask], name)
            else:
                print(name, 'empty')
    first = {}
    for day in DAYS:
        uniq = {}
        for r in sample[day]:
            uniq.setdefault(r.ids[:2], r)
        first[day] = design(list(uniq.values()))
    score(first, 'first')
    for offset in (-10000, 10000):
        moved = select(tags, window, offset)
        score({d: design(moved[d]) for d in DAYS}, 'shift_ms %d' % offset)


def simulate(sample):
    rng = np.random.default_rng(371601)
    results = {0.: [], .5: []}
    for trial in range(20):
        mock = {0.: {}, .5: {}}
        for day in DAYS:
            rows = sample[day]
            x, _ = design(rows)
            both = x[:, [12, 21]]
            z = (both-both.mean(axis=0))/both.std(axis=0)
            shared = {k: rng.normal(0, .2) for k in dict.fromkeys(r.ids[:2] for r in rows)}
            y = 1.4+.15*z[:, 0]+np.array([shared[r.ids[:2]] for r in rows])
            y += rng.normal(0., .15, len(rows))
            for amp in mock:
                mock[amp][day] = x, np.clip(y+amp*z[:, 1], 0., CAP)
        for amp in mock:
            results[amp].append(score(mock[amp])[0])
    for amp, gains in results.items():
        print('synthetic A %.1f count_min_at_least_3pct %d/20 median_min_pct %.4f' %
              (amp, sum(g >= .03 for g in gains), 100*np.median(gains)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    tags, window = data(*map(Path, sys.argv[1:]))
    sample = select(tags, window)
    errors = primary(sample)
    stress(sample, errors, tags, window)
    simulate(sample)
