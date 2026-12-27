"""RD. Individual separation bounds from two possible source locations."""
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
from math import hypot, inf, isfinite, sqrt
from pathlib import Path
import runpy
import sys

import numpy as np

FILES = [
    'experiments/inward-heading/score.py', 'experiments/inward-heading/check.py',
    'experiments/recheck-reciprocal-range/score.py', 'experiments/nose-axis/frame.py',
    'experiments/nose-axis/stays.csv', 'experiments/inputs.sha256', 'tools/coda-pairs.csv',
    'experiments/nose-axis/axis.py', 'experiments/nose-axis/slide.py',
    'experiments/compass-repair/repair.py', 'experiments/pressure-faults/faults.py']
PIN = '2cff02446820d90553e18e3a88d23abc5298a97b35b26dea5a1b70c732bd1c54'

TARGETS = (2665, 2673)
TOL = 1e-8


class Sources:
    def __init__(self, csv, mats):
        self.csv, self.mats = csv, mats

    def __truediv__(self, rel):
        return self.csv if rel == 'codas.csv' else self.mats/rel


def extract(root, table, mats):
    check = b''.join(hashlib.sha256((root/f).read_bytes()).digest() for f in sorted(FILES))
    assert hashlib.sha256(check).hexdigest() == PIN
    p = runpy.run_path(str((root/FILES[0]).resolve()))
    links = p['links']
    streams, counts, inc = links.load(table)
    candidates, _, _, paired = links.matches(streams)
    _, _, _, good, _ = links.attribution(streams, candidates, paired)
    blocks = list(links.block_links(paired))
    assert (len(paired), len(good), len(blocks)) == (60, 33, 7)
    partners = defaultdict(list)
    with (root/'tools/coda-pairs.csv').open() as f:
        for row in csv.DictReader(f):
            if row['table'] == 'S19A':
                a, b = int(row['line']), int(row['other_line'])
                partners[a].append(b)
                partners[b].append(a)

    def valid(z):
        a, b = z.lines
        return (z.lines in good and partners[a] == [b] and partners[b] == [a]
                and all(m.end-m.start <= 2 and min(m.gaps) >= Decimal('.015')
                        for m in (z.a, z.b)))

    pool = [[z for z in block if valid(z)] for block in blocks]
    print('RD-01 marks, incomplete, candidates, links, supported, kept by block',
          sum(counts.values()), len(inc), len(candidates), len(paired), len(good),
          [len(g) for g in pool])
    marks = sorted(pool[5], key=lambda z: z.a.start)
    assert set(TARGETS+(2667,)) <= {m.lines[0] for m in marks}
    assert {m.direction for m in marks} == {-1, 1}
    assert all(b == a+70 for a, b in (m.lines for m in marks))
    src = Sources(table, mats)
    vals = {}
    for tag in 'ab':
        _, depth, stays = p['record'](src, tag)
        tick = [int(10*getattr(m, tag).start) for m in marks]
        assert all(b > a for a, b in zip(tick, tick[1:]))
        lo, hi = tick[0]-9, tick[-1]
        assert 0 <= lo <= hi < len(depth) and np.isfinite(depth[lo:hi+1]).all()
        assert any(a*10 <= lo and hi < b*10 for a, b, _ in stays)
        assert tag != 'a' or not lo <= 64320 <= hi
        vals[tag] = [(float(depth[k-9:k+1].mean()), float(depth[k])) for k in tick]
    result = []
    for mode in [0, 1]:
        data = []
        for k, m in enumerate(marks):
            tm = float(m.a.start-marks[0].a.start)
            lag = 1.5*float(m.lag-marks[0].lag)
            gap = abs(vals['b'][k][mode]-vals['a'][k][mode])
            data.append((m.lines[0], tm, lag, m.direction, gap))
        result.append(data)
    print('block 6 lines and credit', ' '.join(str(i)+('a' if s == 1 else 'b')
                                              for i, _, _, s, _ in result[0]))
    print('span %.4f s, local depth coverage intact' % result[0][-1][1])
    return result

def floor(z, r):
    # Minimum path over any R >= z. Reached at R = max(z,r).
    return max(z, r)-2*r


def limits(rows, r=1., e=1.5, d=.075):
    """Return minimum required uniform error and individual suprema, if feasible."""
    need = 0.
    cap = {}
    for i, t, lag, s, z in rows:
        best, who = inf, None
        for j, u, other, v, w in rows:
            if s == v:
                continue
            budget = s*(lag-other)+d*abs(t-u)-floor(w, r)
            need = max(need, (floor(z, r)-budget)/2)
            if budget < best:
                best, who = budget, j
        max_r = best + 2*(r+e)
        cap[i] = (sqrt(max(0., max_r**2-z**2)), who)
    return need, cap if need <= e+TOL else None


def fits(rows, fixed=None, r=1., e=1.5, d=.075):
    """Forward propagation in clock space, optionally fixing a single horizontal gap."""
    left, right, prev = -inf, inf, rows[0][1]
    for i, t, lag, s, z in rows:
        assert t >= prev
        lo, hi = floor(z, r), inf
        if fixed and fixed[0] == i:
            hi = hypot(z, fixed[1])
            lo = max(-hi, hi-2*r)
        a, b = sorted([lag-s*lo, lag-s*hi])
        left = max(a-e, left-d*(t-prev))
        right = min(b+e, right+d*(t-prev))
        if left > right+TOL:
            return False
        prev = t
    return True


def evaluate(rows, name, full=False, **kw):
    need, cap = limits(rows, **kw)
    assert (cap is not None) == fits(rows, **kw)
    print(name, 'min_ms=%.6f' % (need/1.5), end=' ')
    if cap is None:
        print('incompatible')
        return
    for i, (h, ref) in cap.items():
        if isfinite(h):
            assert fits(rows, (i, h), **kw)
            assert not fits(rows, (i, h+.00001), **kw)
    print(' '.join('%d=%.6f[%s]' % (i, cap[i][0], cap[i][1]) for i in TARGETS))
    if full:
        for i, _, _, _, z in rows:
            print('line %d dz=%.6f Hmax=%.6f opposing=%d' % (i, z, *cap[i]))
        for i in TARGETS:
            print(i, 'at 3/10/30m', *[int(fits(rows, (i, h), **kw)) for h in (3, 10, 30)])


def threshold(rows, fixed):
    lo, hi = 0., 1.
    if fits(rows, fixed, r=lo):
        return lo
    while not fits(rows, fixed, r=hi):
        hi *= 2
        assert hi < 1e6
    for _ in range(55):
        mid = (lo+hi)/2
        if fits(rows, fixed, r=mid):
            hi = mid
        else:
            lo = mid
    return hi

def perturbations(rows, inst):
    for r in [0., 3., 5.]:
        yield 'radius_%g' % r, rows, dict(r=r)
    yield 'lag_2ms', rows, dict(e=3.)
    yield 'drift_100ppm', rows, dict(d=.15)
    yield 'zero_depth', [(*z[:4], 0.) for z in rows], {}
    yield 'instant', inst, {}
    yield 'joint', rows, dict(r=5., e=3., d=.15)
    for i, *_ in rows:
        if i not in TARGETS:
            yield 'drop_%d' % i, [z for z in rows if z[0] != i], {}
        yield 'flip_%d' % i, [(j, t, y, -s if i == j else s, h)
                               for j, t, y, s, h in rows], {}
    # No credits: a single admissible assignment suffices for lack of an upper limit.
    yield 'allow_all_a', [(i, t, y, 1, h) for i, t, y, _, h in rows], {}


def challenges(rows, inst):
    print('RD-03 one change per row except joint, brackets give opposing a-line')
    for name, group, kw in perturbations(rows, inst):
        evaluate(group, name, **kw)
    for i in TARGETS:
        rad = threshold(rows, (i, 10.))
        print('10m line %d requires radius >= %.6f m' % (i, rad))
        for j in TARGETS:
            if j != i:
                subset = [row for row in rows if row[0] != j]
                _, cap = limits(subset)
                print('drop_%d remaining anchor %d Hmax=%.6f' % (j, i, cap[i][0]))

def crosscheck(rows, inst):
    import reciprocal_distance_lp as lp
    assert lp.selftest()
    nmax, nfixed = 0, 0
    for name, group, kw in [('nominal', rows, {})]+list(perturbations(rows, inst)):
        need, cap = limits(group, **kw)
        assert lp.solve(group, **dict(kw, e=need))[0] == 'ok'
        if need > .00001:
            assert lp.solve(group, **dict(kw, e=need-.00001))[0] == 'infeasible'
        for k, (i, t, lag, s, z) in enumerate(group):
            status, witness = lp.solve(group, maximum=i, **kw)
            if cap is None:
                assert status == 'infeasible'
            elif not isfinite(cap[i][0]):
                assert status == 'unbounded'
            else:
                assert status == 'ok'
                dist = witness[0][k]
                assert abs(sqrt(max(0., dist*dist-z*z))-cap[i][0]) < .00001
            nmax += 1
        for target in TARGETS:
            for h in (3, 10, 30):
                fixed = (target, h)
                status, witness = lp.solve(group, fixed=fixed, **kw)
                assert status == ('ok' if fits(group, fixed, **kw) else 'infeasible')
                nfixed += 1
    for target in TARGETS:
        fixed = (target, 10.)
        rad = threshold(rows, fixed)
        assert lp.solve(rows, fixed=fixed, r=rad+.00001)[0] == 'ok'
        assert lp.solve(rows, fixed=fixed, r=rad-.00001)[0] == 'infeasible'
    print('RD-04 LP checks passed, %d bounds, %d fixed gaps, radius thresholds, synthetic fixtures'
          % (nmax, nfixed))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    rows, inst = extract(*map(Path, sys.argv[1:]))
    evaluate(rows, 'RD-02', True)
    challenges(rows, inst)
    crosscheck(rows, inst)
