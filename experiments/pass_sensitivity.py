"""Deterministic response paths on the actual T01 pass design."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
import runpy
import sys

import numpy as np

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
HERE = Path(__file__).resolve().parent
path = HERE / 'recheck-norway-paired-pass-pressure/score.py'
assert sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
    'd2d5208020adcb8cebdfde656009931a23361a2b2114db51bc3a813fe9dad1a6')
ref = runpy.run_path(str(path))
verify = runpy.run_path(str(HERE / 'ps_verify.py'))
GROUPS = ['182', '186', '241', '244-245']
LIMIT = 40.


def panels(folder):
    data = ref['opportunities']((folder/'Manuscript_mtab_etab.Rd', folder/'Supplementary_data.Rdata'))
    nominal, early, late = [[r for r in data[key] if r['reason'] == 'ok']
                            for key in ('pair_0', 'pair_-200', 'pair_200')]
    assert len(data['pair_0']) == 293 and len(nominal) == 224
    assert [sum(r['mark'] for r in nominal if r['group'] == g) for g in GROUPS] == [3, 9, 27, 6]
    assert len({r['session'] for r in nominal}) == 10
    for g in GROUPS:
        rows = [r for r in nominal if r['group'] == g]
        assert len({r['session'] for r in rows}) >= 2
        for mark in (0, 1):
            assert sum(r['mark'] == mark for r in rows) >= 2
    common = set.intersection(*({r['key'] for r in sub} for sub in (nominal, early, late)))
    truth = {r['key']: r['y'] for r in nominal}
    assert len(common) == 220 and len(truth) == len(nominal)
    out = {'full': nominal, 'clean': [r for r in nominal if ref['marked_period_clean'](r)],
           'future': [r for r in nominal if r['future'] is not None]}
    assert len(out['clean']) == 224 and len(out['future']) == 212
    for key, rows in zip(('common', 'early', 'late'), (nominal, early, late)):
        out[key] = [r for r in rows if r['key'] in common]
        assert len(out[key]) == 220
        assert all(truth[r['key']] == r['y'] for r in out[key])
    return out


def fit_path(x, y, group):
    # Two right-hand sides: real outcome and planted increment per metre.
    ans = np.zeros_like(y)
    for g in GROUPS:
        test = group == g
        scale = x[~test].std(axis=0)
        z = (x-x[~test].mean(axis=0))/np.where(scale == 0, 1., scale)
        center = y[~test].mean(axis=0)
        gram = z[~test].T @ z[~test] + 20*np.eye(z.shape[1])
        beta = np.linalg.solve(gram, z[~test].T @ (y[~test]-center))
        ans[test] = center + z[test] @ beta
    return ans


class Panel:
    def __init__(self, name, rows, injected):
        self.rows = rows
        self.groups = np.array([r['group'] for r in rows])
        self.sessions = np.array([r['session'] for r in rows])
        self.y = np.array([[r['y'], injected[r['key']]] for r in rows], dtype=float)
        self.w = np.zeros((4, len(rows)))
        for j, g in enumerate(GROUPS):
            sessions = set(self.sessions[self.groups == g])
            for s in sessions:
                mask = (self.groups == g) & (self.sessions == s)
                self.w[j, mask] = 1. / (len(sessions)*mask.sum())
        assert max(abs(self.w.sum(axis=1)-1)) < 1e-12
        models = ['D', 'D+A'] + (['D+F'] if name == 'future' else [])
        self.x = {m: np.asarray([ref['engineered'](r, m) for r in rows], dtype=float) for m in models}
        self.pred = {m: fit_path(x, self.y, self.groups) for m, x in self.x.items()}

    def score(self, levels):
        axis = np.stack([np.ones(len(levels)), levels])
        outcomes = self.y @ axis
        return {m: self.w @ np.abs(outcomes - np.maximum(0., line @ axis))
                for m, line in self.pred.items()}

    def check(self, level):
        y = self.y @ [1., level]
        rows = [dict(r, y=float(a)) for r, a in zip(self.rows, y)]
        original = ref['losses'](rows, list(self.x))
        actual = self.score([level])
        for m, x in self.x.items():
            p = verify['predict'](x, y, self.groups)
            error = np.abs(y-p)
            assert max(abs(p - np.maximum(0., self.pred[m] @ [1., level]))) < 1e-7
            assert max(abs(error - original['case_losses'][m])) < 1e-7
            separate = verify['aggregate'](error, self.groups, self.sessions)
            for g, value in zip(GROUPS, actual[m][:, 0]):
                assert abs(separate[g] - value) < 1e-7
                assert abs(value - original['models'][m]['groups'][g]) < 1e-7


def build(rows, injection):
    return {k: Panel(k, v, injection) for k, v in rows.items()}


def fmt(values):
    return ' '.join(f'{float(x):+.7f}' for x in values)


def audit(rows, injection):
    wanted = dict(full=-.054183, clean=-.054183, common=-.030002,
                  early=.021457, late=.062700, future=-.088727)
    print('group order', *GROUPS)
    print('nominal opportunities 293, scored 224, passes 10, donor marks 45 (3 9 27 6)')
    print('panel n D D+A mean gain | group gains')
    for k, panel in build(rows, injection).items():
        panel.check(0.)
        a = panel.score([0.])
        delta = (a['D']-a['D+A']).ravel()
        assert abs(delta.mean() - wanted[k]) < 2e-6
        if k == 'full':
            assert abs(a['D'].mean()-17.327882) < 2e-6 and abs(a['D+A'].mean()-17.382065) < 2e-6
        print(k, len(rows[k]), fmt([a['D'].mean(), a['D+A'].mean(), delta.mean()]), '|', fmt(delta))
        if k == 'future':
            future = (a['D']-a['D+F']).mean()
            assert abs(future + .353194) < 2e-6
            print('future control gain', fmt([future]))


def margins(tables, levels):
    scores = {k: t.score(levels) for k, t in tables.items()}
    values = {k: s['D'] - s['D+A'] for k, s in scores.items()}
    g = values['full']
    loo = (g.sum(axis=0)-g)/3
    comparisons = [(scores['future']['D+F']-scores['future']['D+A']).mean(axis=0)]
    gate = np.vstack([g.mean(axis=0)-1., g, loo,
                      *(values[k].mean(axis=0) for k in ('early', 'late', 'clean', 'future')),
                      *comparisons])
    return gate, values['common'].mean(axis=0)


def grid(tables):
    cuts = {0., LIMIT}
    for panel in tables.values():
        for line in panel.pred.values():
            for term in (line, line-panel.y):
                a, b = term[term[:, 1] != 0].T
                roots = -a/b
                cuts.update(roots[(roots > 0) & (roots < LIMIT)])
    # On these segments the clipped predictions and all absolute losses
    # are affine. Insert every interior zero of every decision margin.
    x = np.array(sorted(cuts))
    m = margins(tables, x)[0]
    for row in m:
        for j in np.flatnonzero(row[:-1]*row[1:] < 0):
            f = -row[j]/(row[j+1]-row[j])
            cuts.add(x[j]+f*(x[j+1]-x[j]))
    z = np.array(sorted(cuts))
    values = margins(tables, z)[0]
    mid = margins(tables, (z[1:]+z[:-1])/2)[0]
    assert np.max(abs(mid-(values[:, 1:]+values[:, :-1])/2)) < 1e-9
    return z, values, mid


def regions(x, endpoints, inside):
    # Boolean flags at knots and on intervening open intervals.
    state = np.zeros(2*len(x)-1, dtype=bool)
    state[::2], state[1::2] = endpoints, inside
    edges = np.diff(np.r_[0, state.astype(int), 0])
    labels, borders = [], set()
    for first, last in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)-1):
        low, high = x[first//2], x[(last+1)//2]
        borders.update([low, high])
        labels.append(('[' if first % 2 == 0 else '(') + f'{low:.7f}, {high:.7f}'
                      + (']' if last % 2 == 0 else ')'))
    return ' '.join(labels) or 'none', borders


def assess(rows, injection, label, detail=False):
    tables = build(rows, injection)
    x, m, interior = grid(tables)
    # Permit rounding at equality for the inclusive 1 m criterion only.
    ge = m[0] >= -1e-10
    strict = np.all(m[1:] > 1e-10, axis=0)
    inside = interior[0] >= 0
    average, edges1 = regions(x, ge, inside)
    joint, edges2 = regions(x, ge & strict, inside & np.all(interior[1:] > 0, axis=0))
    print(label, 'injected', int(sum(injection.values())), 'mean >= 1', average, 'joint', joint)
    if detail:
        print('d, mean, four groups, min LOO, common, early, late, clean, future, D+F minus D+A')
        levels = np.array([0., 5., 10., 15., 20., 30., 40.])
        ms, common = margins(tables, levels)
        for d, r, c in zip(levels, ms.T, common):
            print(int(d), fmt([r[0]+1., *r[1:5], min(r[5:9]), c, *r[9:]]))
        for g, v, vm in zip(GROUPS, m[1:5], interior[1:5]):
            print(g, 'positive', regions(x, v > 1e-10, vm > 0)[0])
    checks = {0., 3.17, 10., 17.83, 33.97, LIMIT}
    for r in edges1 | edges2:
        checks.update(d for d in (r-1e-4, r, r+1e-4) if 0 <= d <= LIMIT)
    for d in sorted(checks):
        for panel in tables.values():
            panel.check(d)
    print('levels verified with direct parent and separate least squares', len(checks))


def challenge(rows, nominal):
    for g in GROUPS:
        include = {r['key']: r['mark'] * (r['group'] != g) for r in rows['full']}
        assess(rows, include, 'no injection in '+g)
    by_series = defaultdict(list)
    for r in rows['full']:
        by_series[r['session'], r['key'].split(':')[1]].append(r)
    for delta in (-1, 1):
        moved = {}
        for records in by_series.values():
            series = sorted(records, key=lambda r: r['t'])
            marks = [r['mark'] for r in series]
            for r, v in zip(series, np.roll(marks, delta)):
                moved[r['key']] = v
        assert moved.keys() == nominal.keys() and sum(moved.values()) == sum(nominal.values())
        flips = sum(int(moved[k] != nominal[k]) for k in nominal)
        print('shift', delta, 'changed injection flags', flips, 'out of', len(moved))
        assess(rows, moved, f'rotate {delta:+}')


if __name__ == '__main__':
    folder, mode = sys.argv[1:]
    data = panels(Path(folder))
    observed = {r['key']: r['mark'] for r in data['full']}
    if mode == 'check':
        audit(data, observed)
    elif mode == 'path':
        assess(data, observed, 'nominal', True)
    elif mode == 'stress':
        challenge(data, observed)
    else:
        raise ValueError(mode)
