"""Between the clocks of T-3329 and #3706. Print only aggregate counts."""
import contextlib
import gzip
import hashlib
import io
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from itertools import groupby, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat


def parents(root):
    for name, pin in [
        ('pair_range.py', 'cf2b916230448d7e8c51bdfd8c66d87c021cd72fee975cc92fc52c10818318ef'),
        ('pair-range.sha256', '870bccbbb479e867079fd97e92b4636f0d49d4f8141b168ca2c235f11f540c3a'),
        ('reversal_transfer.py', '606996369018b1d79fa0667f0bd281fbe1a73dc15af2900746ba099685a88395')]:
        assert hashlib.sha256((root/name).read_bytes()).hexdigest() == pin
    sys.path.insert(0, str(root.resolve()))
    import pair_range as pr
    import reversal_transfer as rt
    return pr, rt


pr, rt = parents(Path(sys.argv[1]))
S = 10**9
G = np.arange(-200, 201, dtype=np.int64)
DAYS = tuple(rt.OFFSET)


def inputs(path, folder):
    # Local stream cache as in reversal-confirmation. Full table is the public replay path.
    rows = defaultdict(list)
    labels = {('"' + name + '"').encode(): tag for tag, name in pr.S06.items()}
    cached = path.suffix == '.gz'
    pin = '67c53d850e775ef1b0c1bff77d2eb1320693550059e60744b0c4e3e79a385526' if cached else rt.SHA
    digest = hashlib.sha256()
    with (gzip.open if cached else open)(path, 'rb') as f:
        if not cached:
            digest.update(next(f))
        for line in f:
            digest.update(line)
            _, t, name, _ = line.split()
            if name in labels:
                rows[labels[name]].append(round(Decimal(t.decode())*S))
    assert digest.hexdigest() == pin
    depths = {}
    for tag, stem in pr.S06.items():
        f = folder/(stem+'prh10.mat')
        assert hashlib.sha256(f.read_bytes()).hexdigest() == pr.HASHES['S06/'+f.name]
        m = loadmat(f, variable_names=['p', 'fs'], squeeze_me=True)
        assert m['fs'] == 10
        p = m['p'].astype(float)
        depths[tag] = p[:pr.STOP[tag]*10] if tag in pr.STOP else p
    marks = {t: np.unique(v) for t, v in rows.items()}
    assert sum(map(len, marks.values())) == 225059
    return marks, depths


def active(times, now):
    ix = np.searchsorted(times, now, side='right')
    seq = times[np.maximum(ix[:, None], 11) + np.arange(-11, 0)]
    d = np.diff(seq, axis=1)
    age = now-seq[:, -1]
    valid = (ix >= 11) & (age <= 2*S) & (d.min(axis=1) >= S//10) & (d.max(axis=1) <= 2*S)
    cue = 10*np.sort(d[:, 5:], axis=1)[:, 2] <= 9*np.sort(d[:, :5], axis=1)[:, 2]
    return valid, cue, age, seq-now[:, None]


def copies(own, others):
    # Each row is one shift. Sorted lags use the same closed limits as parent.shared.
    lag = np.sort((own[None, :, None]-others[:, None, :]).reshape(len(others), -1), axis=1)
    return ((lag[:, :-3] >= -3*S) & (lag[:, 3:] <= 3*S) &
            (lag[:, 3:]-lag[:, :-3] <= S//250)).any(axis=1)


def rebuild(marks, depths):
    panels = {}
    for b in sorted(marks):
        day = b[:3]
        a, = [u for u in marks if u[:3] == day and u != b]
        p = depths[b]
        delta = (rt.OFFSET[day]+G)*(1 if b > a else -1)
        for t in range(30, int(marks[b][-1]//S)+1, 30):
            tick = rt.sensor(b, t*100, True)
            if tick is None:
                continue
            k = tick//10
            z = p[[k-600, k-300, k, k-50, k+300]]
            if not np.isfinite(z).all() or min(z[:3]) < 100:
                continue
            u, v = np.diff(z[:3])
            if min(abs(u), abs(v)) < 3 or u*v <= 0:
                continue
            own = rt.rhythm(marks[b], t*S)
            if own is None:
                continue
            base = 25 if own[0] or 2*abs(v) <= abs(u) else 10
            y = int(np.sign(v)*(z[4]-z[2]) <= -3)
            at = t*100+delta
            now = at*(S//100)
            current, cue, age, rel = active(marks[a], now)
            stale, old, _, _ = active(marks[a], now-120*S)
            valid = current & stale
            if not valid.any():
                continue
            valid &= np.array([rt.sensor(a, int(q), False) is not None for q in at])
            if valid.any():
                valid[valid] = ~copies(own[1], rel[valid])
            i = np.flatnonzero(valid)
            if not len(i):
                continue
            j = (k*(S//10)-age[i]-1)//(S//10)
            assert np.isfinite(p[j.min()-60:max(k, j.max()+5)+1]).all()
            allow = np.zeros(len(G), dtype=bool)
            allow[i] = np.sign(u)*(p[j]-p[j-10]) >= 0
            panels[b, t] = valid, base, y, cue, old, allow
    return panels


def scalar(panels, marks, depth, cs):
    start = rt.OFFSET
    try:
        rt.OFFSET = {d: o+cs for d, o in start.items()}
        with contextlib.redirect_stdout(io.StringIO()):
            rows = rt.sample(marks, depth, 0, False)
    finally:
        rt.OFFSET = start
    i = cs+200
    assert set(rows) == {key for key, v in panels.items() if v[0][i]}
    for (b, t), (base, cue, old, brake, moving, y) in rows.items():
        _, risk, result, fresh, stale, allow = panels[b, t]
        a, = [q for q in marks if q != b and q[:3] == b[:3]]
        instant = t*S+(rt.OFFSET[b[:3]]+cs)*(1 if b > a else -1)*(S//100)
        age = instant-int(marks[a][np.searchsorted(marks[a], instant, side='right')-1])
        k = rt.sensor(b, t*100, True)//10
        j = k-(age//(S//10)+1)
        p = depth[b]
        veto = (p[j]-p[j-10])*(p[k-300]-p[k-600]) < 0
        assert (round(base*100), y, cue, old, not veto) == (risk, result, fresh[i], stale[i], allow[i])
    print('scalar cs', cs, 'matched', len(rows))

def tally(panel):
    # columns n, events, cue, withheld, withheld hits, B, original A, checked, checked stale.
    daily = {d: np.zeros((len(G), 9), dtype=np.int64) for d in DAYS}
    for (b, t), (ok, base, y, current, stale, allow) in panel.items():
        withheld = current & ~allow
        bare = base-100*y
        daily[b[:3]] += np.column_stack((ok, ok*y, ok*current, ok*withheld, ok*withheld*y,
                                        ok*bare**2, ok*(bare+15*current)**2,
                                        ok*(bare+15*(current & allow))**2,
                                        ok*(bare+15*(stale & allow))**2))
    return [d.tolist() for d in daily.values()]


def anchors(stats):
    goals = {-200: (840, 137, 61, 5, 5, .131708, .132459, .134397, .135112),
              0: (836, 135, 60, 5, 4, .129746, .131322, .132191, .130928),
              200: (865, 139, 64, 8, 6, .128568, .127789, .129834, .130199)}
    for cs, goal in goals.items():
        part = [s[cs+200] for s in stats]
        total = tuple(map(sum, zip(*(r[:5] for r in part))))
        score = [sum(F(r[j], 40000*r[0]) for r in part) for j in range(5, 9)]
        assert goal[:5] == total
        assert all(abs(a-float(b)) < .00000051 for a, b in zip(goal[5:], score))
        print('anchor', cs, *total, *[f'{float(x):.6f}' for x in score])


def gain(r):
    n, y, cue = r[:3]
    if min(cue, n-cue) < 5:
        return None
    # These field panels have both classes per supported day, ensuring
    # that pruning and substitution cannot change overall class support.
    assert 0 < y < n
    return F(r[5]-r[7], 10000*n), F(r[8]-r[7], 10000*n)


def worst(chosen):
    return min((sum(c)-max(c))/(len(c)-1) for c in zip(*chosen))


def nondominated(options):
    frontier = []
    high = None
    for v in sorted(set(options), reverse=True):
        if high is None or v[1] > high:
            frontier.append(v)
            high = v[1]
    return frontier


def solve(options):
    useful = [nondominated(day) for day in options]
    sizes = [len(v) for v in useful]
    if not all(sizes):
        return sizes, None, None
    best, witness = max((worst(tuple(z)), z) for z in product(*useful))
    return sizes, best, witness


def toy():
    import random
    rng = random.Random(3706)
    for _ in range(50):
        cases = [[tuple(F(rng.randint(-6, 6), rng.randint(1, 7)) for k in range(2))
                  for j in range(4)] for i in range(4)]
        brute = max(min(sum(col)/len(col)
                        for omit in range(-1, 4)
                        for col in zip(*(v for i, v in enumerate(z) if i != omit)))
                    for z in product(*cases))
        assert solve(cases)[1] == brute
    print('50 four-date pruning / all-omissions fixtures matched')


def spans(values):
    parts = []
    for _, group in groupby(enumerate(values), lambda iv: iv[1]-iv[0]):
        v = [a[1] for a in group]
        parts.append(str(v[0]) if v[0] == v[-1] else f'{v[0]}..{v[-1]}')
    return ','.join(parts) or 'none'


def report(stats, name):
    vectors = [[gain(r) for r in date] for date in stats]
    options = [[q for q in day if q is not None] for day in vectors]
    winners, mins, both, beat, raw, rows = [], [], 0, 0, 0, []
    for j, col in enumerate(zip(*vectors)):
        if None in col:
            continue
        rows.append(sum(d[j][0] for d in stats))
        raw += int(sum(F(d[j][5]-d[j][6], d[j][0]) for d in stats) > 0)
        full = [sum(v) for v in zip(*col)]
        beat += int(full[0] > 0)
        both += int(min(full) > 0)
        mins.append(worst(col))
        if mins[-1] > 0:
            winners.append(j-200)
    print(name, 'supported shifts by day', *map(len, options))
    print('supported common', len(rows), 'rows', min(rows, default=0), max(rows, default=0))
    print('unguarded beats B', raw, 'checked beats B', beat, 'checked beats both', both,
          'survives', len(winners))
    print('survivors in cs', spans(winners))
    if mins:
        print('common worst margins %.10f to %.10f' % (min(mins), max(mins)))
    sizes, val, witness = solve(options)
    print('retained daily points', *sizes)
    if val is None:
        print('per-date question unsupported')
    else:
        print('best per-date worst margin %.10f passes' % val, val > 0)
        # Give a witness only for a logical counterexample, with no predictive interpretation.
        if val > 0:
            indices = [v.index(q) for v, q in zip(vectors, witness)]
            assert worst([v[j] for v, j in zip(vectors, indices)]) == val
            print('adversarial witness cs', *[j-200 for j in indices], 'days', *DAYS)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions active')
    toy()
    marks, depths = inputs(*map(Path, sys.argv[2:]))
    panels = rebuild(marks, depths)
    for cs in (-200, 0, 200, 50):
        scalar(panels, marks, depths, cs)
    full = tally(panels)
    anchors(full)
    report(full, 'moving')
    core = {key: r for key, r in panels.items() if r[0].all()}
    constant = lambda v: int(v.all() or not v.any())
    print('union', len(panels), 'intersection', len(core), 'constant current cue',
          sum(constant(r[3]) for r in core.values()), 'constant checked decision',
          sum(constant(r[3] & r[5]) for r in core.values()), 'always update',
          sum(int((r[3] & r[5]).all()) for r in core.values()))
    report(tally(core), 'fixed')
