"""Finite sensitivity of #3636. Python 3.10+, NumPy, SciPy. See receiver-switch.md."""
import contextlib
import hashlib
import io
import itertools
import json
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


PINS = """8bad37a8550c3d3516df9ecf05f5209c45f8dab86a826e9af0aca0b0a8040526 experiments/paired_context.py
c2f4124e1e051f0c7866f5a283dceb7f3e42527831cc56fb216327dd0cde6246 experiments/paired_quiet.py
d148c4cb76109d30a19847409f78e7b9f3539c651a3ae762ea9ea67138023f26 experiments/paired_rowreset.py
f94d699e579600cd42e593bc060cf3ea8466818a574f9b2bc390f61d2319bcf5 experiments/paired_swing.py
7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139 tools/s06.py
dab192fd1443e1a41176ff4dabc7b92cec9c0d8bc9ca98e846005a1542174747 experiments/inputs.sha256
2f1ea3183e6a29eb35749841dbe4b6a85c52c405e36ef77b83efd2d5da542713 experiments/recipient-pace.sha256"""
DATES = ('078', '090', '091')
BOTH = range(2)    # 0 uses B gaps, 1 uses A gaps


def near(x, y, tol=1e-9):
    np.testing.assert_allclose(x, y, rtol=0, atol=tol)


class Inputs:
    def __init__(self, csv, mat):
        self.folders = {'.csv': csv, '.mat': mat}

    def __truediv__(self, name):
        return self.folders[Path(name).suffix]/name


def reconstruct(src, csv, mat):
    for pin in PINS.splitlines():
        digest, name = pin.split()
        assert hashlib.sha256((src/name).read_bytes()).hexdigest() == digest, name
    p = runpy.run_path(str(src/'experiments/paired_rowreset.py'))
    root = Inputs(csv, mat)
    c = p['ctx']
    calls = c['markers'](root)
    depths = {name: c['sensors'](root, name) for name in calls}
    runs = []
    for tag in ('B', 'A'):
        with contextlib.redirect_stdout(io.StringIO()) as audit:
            rows = p['cohort'](calls, depths, 'SW', clock=tag)
        cases = [r for r in map(json.loads, audit.getvalue().splitlines()) if 'reference_key' in r and 'x' in r]
        assert list(rows) == [r['key'] for r in cases]
        runs.append((p['inputs'](rows), cases))
    (b, cases), (a, other) = runs
    for k in (0, 1, 3, 4, 6, 8):
        np.testing.assert_array_equal(a[k], b[k])
    date, m, base, y = b[1], b[4][1]*b[3][:, 6], b[6][:, 8], b[8][:, 8]
    assert sorted(Counter(date).items()) == list(zip(DATES, (3, 41, 24)))
    edges = [(r['reference_key'], r['key']) for r in cases]
    assert edges == [(r['reference_key'], r['key']) for r in other]
    seen = {}
    for pair, d, vb, va in zip(edges, date, cases, other):
        for node, name in zip(pair, ('reference', 'current')):
            value = (d, vb[name][3], va[name][3])
            assert seen.setdefault(node, value) == value
    w, wa = (2**(-run[16]/5) for run in (b, a))
    # Axes: case, reference source, current source.
    current, prior = (np.column_stack([s[k][:, 3] for s in (b, a)]) for k in (9, 10))
    def choices(weight):
        return m[:, None, None]*(current[:, None, :]-weight[:, None, None]*prior[:, :, None])
    z, za = choices(w), choices(wa)
    near(z[:, 0, 0], b[2][:, 3]*m)
    near(za[:, 1, 1], a[2][:, 3]*m)
    # Reference vector fit, batch 2, target 9 of feature-motion combination 37.
    with contextlib.redirect_stdout(io.StringIO()) as audit:
        pred = p['fit'](date, b[4][1][:, None]*p['products'](b[2], b[3]),
                        b[6], b[8], label='reference')[0][:, 728]
    slopes = {r['held']: r['beta'][728] for r in map(json.loads, audit.getvalue().splitlines())}
    return date, base, y, z, za, edges, pred, slopes, seen, w, wa


class Forest:
    """A parent is the same earlier call for both choices of measurement."""
    def __init__(self, edges):
        self.edges = list(edges)
        self.nodes = sorted(set(itertools.chain.from_iterable(self.edges)))
        self.children = defaultdict(list)
        parent = set()
        for i, (u, v) in enumerate(self.edges):
            assert v not in parent and u != v
            parent.add(v)
            self.children[u].append((i, v))
        self.roots = sorted(set(self.nodes)-parent)
        self.order = self.roots.copy()
        for u in self.order:
            self.order.extend(v for _, v in self.children[u])
        assert sorted(self.order) == self.nodes, 'not a forest'

    def select(self, values, assignment):
        return np.array([values[i, assignment[u], assignment[v]]
                         for i, (u, v) in enumerate(self.edges)])

    def best(self, values, sign):
        # Maximize sign times score on the subtree under each state of u.
        total = {}
        back = {}
        for u in reversed(self.order):
            s = np.zeros(2)
            for i, v in self.children[u]:
                a = sign*values[i]+total[v][None, :]
                back[v] = np.argmax(a, axis=1)
                s += np.max(a, axis=1)
            total[u] = s
        bits = {r: int(np.argmax(total[r])) for r in self.roots}
        for u in self.order:
            for _, v in self.children[u]:
                bits[v] = int(back[v][bits[u]])
        value = self.select(values, bits).sum()
        near(value, sign*sum(total[r][bits[r]] for r in self.roots), 1e-8)
        return value, bits

    def ratio(self, num, den, sign):
        # At the extremum r of N/D, the same extremum of N-rD is zero.
        dmin = self.best(den, -1)[0]
        assert dmin > 1e-12
        r = 0.
        for _ in range(100):
            _, witness = self.best(num-r*den, sign)
            value = self.select(num, witness).sum()/self.select(den, witness).sum()
            if value == r:
                residual = self.best(num-r*den, sign)[0]
                assert abs(residual)/dmin < 1e-10
                return r, witness
            r = value
        raise RuntimeError('No convergence')


def gain(base, y, z, beta):
    return 1000*(abs(base-y)-abs(np.maximum(0., base+beta*z)-y))


def extrema(tree, z, base, y, rg):
    # A fixed assignment has linear gain between successive knots.
    a, b = rg
    assert b >= a
    knots = {a, b}
    for diff in (-base, y-base):
        candidates = np.divide(diff, z, out=np.zeros_like(z), where=z != 0)
        knots.update(candidates[(candidates > a) & (candidates < b)].tolist())
    ends = []
    for sign in (-1, 1):
        records = []
        for r in sorted(knots):
            value, bits = tree.best(gain(base, y, z, r)/len(z), sign)
            records.append((value, r, bits))
        ends.append(max(records, key=lambda t: sign*t[0]))
    return ends

def toys():
    # Independent edge choices would take both rewards, which is impossible.
    t = Forest([(0, 1), (0, 2)])
    scores = np.array([[[1., 1.], [0., 0.]], [[0., 0.], [1., 1.]]])
    near(t.best(scores, 1)[0], 1.)
    near(scores.max(axis=(1, 2)).sum(), 2.)
    rng = np.random.default_rng(3636)
    t = Forest([(0, 1), (0, 2), (2, 3), (4, 5)])
    for i in range(12):
        z = rng.normal(size=(4, 2, 2))
        if i == 0:
            z[:] = z[:, :1, :1].copy()
        b, y = rng.random((2, 4, 1, 1))
        num, den = .8*z*(y-b)/4, z*z/4
        v = np.array([t.select(z, dict(enumerate(x))) for x in itertools.product(BOTH, repeat=6)])
        ratios = .8*(v @ (y-b).ravel())/(v*v).sum(axis=1)
        for sign, fun in ((-1, min), (1, max)):
            near(t.ratio(num, den, sign)[0], fun(ratios))
            near(t.best(z, sign)[0], fun(v.sum(axis=1)))
        limits = min(ratios), max(ratios)
        span = [s[0] for s in extrema(t, z, b, y, limits)]
        rev = [s[0] for s in extrema(t, z[:, ::-1, ::-1], b, y, limits)]
        near(span, rev)
        # Separate enumeration of all assignments and each one's own knots.
        brute = []
        for col in v:
            knots = np.clip(np.r_[limits, (-b.ravel())/col, (y-b).ravel()/col], *limits)
            errors = abs(np.maximum(0., b.ravel()+np.outer(knots, col))-y.ravel())
            brute.extend(1000*(np.mean(abs(b-y))-errors.mean(axis=1)))
        near(span, [min(brute), max(brute)])
        if i == 0:
            near(*span)
    print('SW-01 12 toy forests x 64 assignments, reversal, equal inputs, shared constraint OK')


def numbers(row):
    return ' '.join(f'{x:.6f}' for x in row)


def analyze(data, reverse):
    date, base, y, z, za, edges, ref, slopes, seen, w, wa = data
    tree = Forest(edges)
    if reverse:
        z = z[:, ::-1, ::-1]
    counts = Counter(date)
    def fold(d):
        test = date == d
        h = np.array([0. if e == d else .5/counts[e] for e in date])
        return test, h

    def refit(v, check=False):
        out = []
        for d in DATES:
            test, h = fold(d)
            denom = h @ (v*v)
            assert denom > 1e-12
            beta = .8*(h @ (v*(y-base)))/denom
            if check:
                near(beta, slopes[d])
                near(np.maximum(0., base[test]+v[test]*beta), ref[test])
            out.append(gain(base[test], y[test], v[test], beta).mean())
        return np.array(out)

    def show(label, result):
        print(label, numbers([*result, np.mean(result), np.mean(result[1:])]))

    if not reverse:
        original = refit(z[:, 0, 0], True)
        near(np.r_[original, original.mean()], [73.97, -.12, -6.99, 22.29], .01)
        baseline = np.array([1000*abs(base[date == d]-y[date == d]).mean() for d in DATES])
        near(baseline.mean(), 80.73, .01)
        print('SW-02 rules matched, cases 3/41/24, distinct calls', len(seen),
              'components', len(tree.roots), 'reused', sum(v > 1 for v in Counter(itertools.chain(*edges)).values()))
        print('contrasts differing >1e-12', sum(abs(v[1]-v[2]) > 1e-12 for v in seen.values()),
              'context weights differing >1e-12', sum(abs(w-wa) > 1e-12))
        print('mm 078 090 091 equal_dates last_two')
        show('speed_MAE', baseline)
        show('BB_gain', original)
        show('AB_gapsA', refit(z[:, 1, 1]))
        show('BA_contextA', refit(za[:, 0, 0]))
        show('AA_bothA', refit(za[:, 1, 1]))
        print('SW-03 fold, slope B, min/max refit slopes, frozen min/max mm, relaxed min/max mm')
    fixed, outer, witnesses = [], [], []
    fixed_choices = [{}, {}]
    for d in DATES:
        test, weights = fold(d)
        def sub(mask):
            return Forest([edge for edge, keep in zip(edges, mask) if keep])
        train, held = sub(~test), sub(test)
        assert set(train.nodes).isdisjoint(held.nodes)
        num = (.8*weights*(y-base))[:, None, None]*z
        den = weights[:, None, None]*z*z
        fit_ext = [train.ratio(num[~test], den[~test], s) for s in (-1, 1)]
        rg = tuple(t[0] for t in fit_ext)
        assert rg[0]-1e-10 <= slopes[d] <= rg[1]+1e-10
        xs = z[test], base[test, None, None], y[test, None, None]
        frozen = extrema(held, *xs, (slopes[d],)*2)
        relaxed = extrema(held, *xs, rg)
        for k, (_, _, bits) in enumerate(frozen):
            fixed_choices[k].update(bits)
        for value, r, bits in relaxed:
            for rt, train_bits in fit_ext:
                whole = {**bits, **train_bits}
                result = refit(tree.select(z, whole))
                witnesses.append(result)
                if rt == r:
                    near(result[DATES.index(d)], value, 1e-7)
        fixed.append([x[0] for x in frozen])
        outer.append([x[0] for x in relaxed])
        if not reverse:
            print(d, numbers([slopes[d], *rg, *fixed[-1], *outer[-1]]))
    fixed, outer = map(np.asarray, (fixed, outer))
    for k, bits in enumerate(fixed_choices):
        v = tree.select(z, bits)
        for j, d in enumerate(DATES):
            t = date == d
            near(gain(base[t], y[t], v[t], slopes[d]).mean(), fixed[j, k])
        witnesses.append(refit(v))
    witnesses += [refit(z[:, i, i]) for i in BOTH]
    assert np.all(witnesses >= outer[:, 0]-1e-7) and np.all(witnesses <= outer[:, 1]+1e-7)
    if not reverse:
        for group, start in (('all', 0), ('last_two', 1)):
            feasible = np.array(witnesses)[:, start:].mean(axis=1)
            print(group, 'frozen_exact', numbers(fixed[start:].mean(axis=0)),
                  'refit_outer', numbers(outer[start:].mean(axis=0)),
                  'refit_witnesses', numbers([min(feasible), max(feasible)]))
        print('Witness range is an inner bound. The relaxed outer limits need not be attainable together.')
    return np.column_stack((fixed, outer))


if __name__ == '__main__':
    toys()
    inputs = reconstruct(*map(Path, sys.argv[1:]))
    near(analyze(inputs, False), analyze(inputs, True), 1e-7)
    print('SW-04 reversing the two labels leaves all date bounds invariant OK')
