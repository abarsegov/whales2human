"""OS-02. Hold tag pair and time from joint hunt end fixed across different hunts."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, product
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hunt_phase as hp


@dataclass
class Stretch:
    key: tuple
    dives: tuple
    start: tuple
    end: tuple
    observed: bool
    lo: int
    hi: int
    gap: np.ndarray
    mask: np.ndarray

    def earlier(self):
        return int(np.sign(self.end[0] - self.end[1]))


def tag_dive(m, clicks, key, tag, shift):
    date, group = key[:2]
    t, z = clicks[tag]
    lo, hi = m.cs.SPAN.get((date, group, tag), (m.LATE.get(tag, 0), np.inf))
    take = (t >= lo) & (t <= hi) & (t + shift >= m.cs.QUIET.get(date, -np.inf))
    w = m.cs.Whale(t[take], z[take])
    return t[take] + shift, [(i, w.start[i] + shift, w.end[i] + shift, i+1 < len(w.end))
                            for i in np.flatnonzero(w.hunt)]


def rebuild(m, clicks, dates, wins):
    matched = []
    for date, groups in dates.items():
        for number, g in enumerate(groups):
            for a, b in combinations(g, 2):
                key = (date, number, a, b)
                ta, da = tag_dive(m, clicks, key, a, g[a])
                tb, db = tag_dive(m, clicks, key, b, g[b])
                flagged = np.union1d(m.cs.shared(ta, tb), m.cs.shared(tb, ta))
                for (i, s, e, later), (j, t, f, after) in product(da, db):
                    lo, hi = math.ceil(max(s, t)), math.floor(min(e, f))
                    if hi-lo < 600:
                        continue
                    mid = np.arange(lo, hi) + .5
                    clear = np.ones(len(mid), bool)
                    hits = flagged[(flagged > lo-10) & (flagged < hi+10)]
                    for k in np.trunc(hits-lo).astype(int):
                        clear[max(0, k-10):min(len(mid), k+11)] = False
                    def gap(x):
                        p = np.searchsorted(x, mid)
                        assert p.min() >= 1 and p.max() < len(x)
                        return x[p] - x[p-1] >= 5.
                    gaps = np.stack([gap(ta), gap(tb)])
                    d, pair, ref, mask = wins[len(matched)]
                    assert (date, a+b[-1]) == (d, pair)
                    np.testing.assert_array_equal(gaps, ref)
                    np.testing.assert_array_equal(clear, mask)
                    matched.append(Stretch(key, (i,j), (s,t), (e,f), later and after,
                                           lo, hi, gaps, clear))
    assert len(matched) == len(wins)
    return matched


def compare(a, b):
    assert a.hi <= b.lo or b.hi <= a.lo
    out = []
    for band in [slice(-300, None), slice(-600, -300)]:
        good = a.mask[band] & b.mask[band]
        x, y = a.gap[:, band][:, good].astype(np.int64)
        u, v = b.gap[:, band][:, good].astype(np.int64)
        obs, swap = x@y + u@v, x@v + u@y
        assert obs-swap == (x-u)@(y-v)
        if not good.any():
            return None
        out.append([obs, swap, 2*len(x)])
    return np.array(out)


def contrasts(rate):
    last, prior = rate[:,0] - rate[:,1]
    return np.array([last, prior, last-prior])


def rate(total):
    return 100*total[:, :2]/total[:, 2:]


def report(label, stretches, finisher=False, observed=False, equal=False, detail=False):
    available = defaultdict(list)
    for i, w in enumerate(stretches):
        available[w.key].append(i)
    dates = sorted({key[0] for key in available})
    seen = set()
    matched = defaultdict(list)
    size = defaultdict(int)
    raw = np.zeros((2, 3), dtype=np.int64)
    for key, idx in available.items():
        incident = defaultdict(list)
        summands = []
        for i, j in combinations(idx, 2):
            a, b = stretches[i], stretches[j]
            if any(x == y for x, y in zip(a.dives, b.dives)):
                continue
            if finisher and (not a.earlier() or a.earlier() != b.earlier()):
                continue
            if observed and not (a.observed and b.observed):
                continue
            counts = compare(a, b)
            if counts is None:
                continue
            raw += counts
            summands.append(counts)
            for z in (i, j):
                incident[z].append(rate(counts))
                seen.add(z)
        if summands:
            if equal:
                r = np.mean([np.mean(v, axis=0) for v in incident.values()], axis=0)
            else:
                r = rate(np.sum(summands, axis=0))
            matched[key[0]].append(r)
            size[key[0]] += len(summands)
    print(label, 'dates pairs stretches used/available, swaps',
          '%d/%d %d/%d %d/%d %d' % (len(matched), len(dates),
           sum(map(len, matched.values())), len(available), len(seen),
           len(stretches), sum(size.values())))
    if not matched:
        print('no comparisons')
        return
    by = {d: np.mean(v, axis=0) for d, v in sorted(matched.items())}
    values = np.stack([contrasts(v) for v in by.values()])
    print('reused observed swapped positions', *raw.ravel())
    print('date mean % last O X prior O X', ' '.join('%.6f' % v for v in np.mean(list(by.values()), axis=0).ravel()))
    print('pp last prior difference', ' '.join('%.6f' % v for v in values.mean(axis=0)),
          'positive dates', *(values > 1e-12).sum(axis=0))
    omit = None
    if len(by) > 1:
        omit = (values.sum(axis=0)-values)/(len(by)-1)
        print('omission minima last and difference %.6f %.6f' % tuple(omit[:, [0,2]].min(axis=0)))
    if detail:
        for d in dates:
            if d not in by:
                print(d, 'unmatched')
                continue
            print(d, 'pairs stretches swaps', len(matched[d]), sum(stretches[i].key[0] == d for i in seen), size[d],
                  'pp %.6f %.6f %.6f' % tuple(contrasts(by[d])),
                  'omit %.6f %.6f %.6f' % tuple(omit[list(by).index(d)]) if omit is not None else '')
    if len(by) < 3:
        print('inconclusive support')
    else:
        print('sign criterion', bool((values.mean(axis=0)[[0,2]] > 1e-12).all() and
                                     (omit[:, [0,2]] > 1e-12).all()))


def main(root, file):
    if not __debug__:
        raise ValueError('assertions required')
    m = hp.source(root)
    clicks = m.cs.read(str(file))
    wins = m.windows(clicks, m.ht.NEAR)
    near = rebuild(m, clicks, m.ht.NEAR, wins)
    far = rebuild(m, clicks, m.ht.FAR, m.windows(clicks, m.ht.FAR))
    by = hp.build(m, wins)
    L, D = hp.scores(by, sorted(by))
    assert (len(wins), len({w.key for w in near}), len(by)) == (86, 14, 9)
    assert D[0] == 3711 and round(D[1]) == 3258 and round(math.exp(L[0]), 2) == 1.09
    assert round(D[2], 3) == 3574.921
    print('OS-01 reconstruction, gap lists and common masks verified')
    report('near', near, detail=True)
    report('same first', near, finisher=True)
    report('observed ends', near, observed=True)
    report('both restrictions', near, finisher=True, observed=True)
    report('buzz lists', [w for w in near if w.key[0] in m.BUZZES])
    report('other six', [w for w in near if w.key[0] not in m.BUZZES])
    report('equal stretches', near, equal=True)
    report('far', far, detail=True)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
