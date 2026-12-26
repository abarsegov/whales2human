"""Do the additional timing coordinates help B-return matching? See partner-placebo-plan.md."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

import numpy as np

RG = '1997e128c756d3efee46bc41cd3c4dd37f686ff6:experiments/return_or_gap.py'
PIN = '88eff2c5d9ffc80030997b7eff93eb2f512256c7b9e2dbbdfffa9124f1152da4'
COLS = {6: list(range(6)), 8: [0, 1, 2, 3, 4, 5, 9, 10], 11: list(range(11))}
M = 399


def panels(repo, *paths):
    program = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob', RG])
    assert sha256(program).hexdigest() == PIN
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / 'reader.py'
        src.write_bytes(program)
        loader = runpy.run_path(str(src))
        api, clips = loader['load'](repo, *paths)
    data = {k: api['complete'](api['build'](v)[0]) for k, v in clips.items()}
    assert [len(data[k]) for k in ('fit', 'later', 'may')] == [647, 134, 40]
    all_dates = [set(r.c.day for r in group) for group in data.values()]
    assert sum(map(len, all_dates)) == len(set.union(*all_dates))
    return api, data['fit'], data['later'] + data['may']


def group_ids(train, mode):
    groups = {}
    for j, r in enumerate(train):
        k = r.c.block if mode == 'roll' else (r.c.day, *[r.c.x[i] for i in (9, 4)])
        groups.setdefault(k, []).append(j)
    return [np.asarray(g) for g in groups.values()]


def maps(train, mode):
    rng = np.random.default_rng(343202 if mode == 'roll' else 343203)
    groups = group_ids(train, mode)
    ids = np.arange(len(train))
    # Each row takes its donor from the same group, including singleton groups.
    for _ in range(M):
        perm = ids.copy()
        for g in groups:
            if mode == 'roll':
                perm[g] = np.roll(g, rng.integers(len(g)))
            else:
                perm[g] = rng.permutation(g)
        assert np.array_equal(np.sort(perm), ids)
        yield perm


class Model:
    def __init__(self, train, tests, planted):
        self.x, self.z = (np.asarray([r.c.x for r in part]) for part in (train, tests))
        sd = np.where(np.ptp(self.x, axis=0) == 0, 1., self.x.std(axis=0))
        self.parts = ((self.x[None, :, :] - self.z[:, None, :]) / sd) ** 2
        self.scaffold = self.parts[:, :, COLS[8]].sum(axis=2)
        # Cache the three potentially shifted terms as one distance per donor.
        self.partner = self.parts[:, :, 6:9].sum(axis=2)
        self.identity = np.arange(len(train))
        self.row = np.arange(len(tests))
        if planted:
            cut = np.median(self.x[:, 6])
            self.y, self.target = [np.where(v[:, 6] <= cut, 5, 25) for v in (self.x, self.z)]
        else:
            self.y, self.target = (np.array([r.bin for r in part]) for part in (train, tests))
        grid = np.arange(32)
        k = np.exp(-0.5 * (grid[:, None] - grid[None, :]) ** 2)
        self.kernel = k / k.sum(axis=1, keepdims=True)
        age, period = (np.array([getattr(r.c, key) for r in tests])[:, None] for key in ('b', 'pb'))
        phase = ((grid + 1.5) * 250000 + age) / period
        self.tilt = np.exp2(0.5 * np.cos(2 * np.pi * phase))
        self.base = self.nearest(8, self.identity)
        self.mask = np.zeros(self.scaffold.shape, dtype=bool)
        self.mask[self.row[:, None], self.base] = True

    def nearest(self, width, perm):
        if width == 11:
            d = self.scaffold + self.partner[:, perm]
        elif width == 8:
            d = self.scaffold
        else:
            assert width == 6
            d = self.parts[:, :, :6].sum(axis=2)
        return np.argsort(d, axis=1, kind='stable')[:, :40].copy()

    def evaluate(self, width, perm):
        near = self.base if width == 8 else self.nearest(width, perm)
        q = (self.kernel[self.y[near]].sum(axis=1) + 0.1) * self.tilt
        prob = q / q.sum(axis=1, keepdims=True)
        assert np.allclose(prob.sum(axis=1), 1, rtol=0, atol=1e-14)
        loss = -np.log2(prob[self.row, self.target])
        ix = (self.row[:, None], near)
        return near, prob, np.array([loss, self.mask[ix].sum(axis=1), self.scaffold[ix].mean(axis=1)])


def weights(tests, subset, unique=False):
    days = sorted(set(tests[i].c.day for i in subset))
    w = np.zeros((len(days), len(tests)))
    for j, day in enumerate(days):
        ix = [i for i in subset if tests[i].c.day == day]
        keys = [(tests[i].c.key[0], tests[i].line) for i in ix]
        c = Counter(keys)
        w[j, ix] = [1. / c[k] if unique else 1. for k in keys]
        w[j] /= w[j].sum()
    return w


def split():
    return [('later', range(134)), ('may', range(134, 174))]


def fmt(values):
    return ' '.join(f'{x:.7f}' for x in values)


def audit(api, model, train, tests, actual):
    reference = runpy.run_path(str(Path(__file__).with_name('pp_scalar.py')))['reference']
    old = api['predict'](train, tests)
    first = next(maps(train, 'roll'))
    for width, perm in [(6, model.identity), (8, model.identity), (11, model.identity), (11, first)]:
        near, p, _ = model.evaluate(width, perm)
        idx, prob = reference(train, tests, perm, width)
        # Distinct float summation paths can swap exact ties inside the selected set.
        assert np.array_equal(np.sort(near, axis=1), np.sort(idx, axis=1))
        np.testing.assert_allclose(p, prob, rtol=0, atol=1e-12)
        if perm is model.identity and width in (6, 11):
            np.testing.assert_allclose(p, old[:, 0 if width == 6 else 2], rtol=0, atol=1e-12)
    print('matched parent laws for 174 returns and scalar check for 4 x 174 neighbourhoods')
    for mode in ('roll', 'shuffle'):
        groups = group_ids(train, mode)
        movable = sum(len(g) for g in groups if len(g) > 1)
        print(mode, 'training groups/movable', len(groups), movable)
    for (name, ix), expected in zip(split(), [(4.088534, 4.221561), (4.142851, 4.321863)], strict=True):
        w = weights(tests, ix)
        counts = len(set((tests[i].c.key[0], tests[i].line) for i in ix))
        v = actual @ w.mean(axis=0)
        np.testing.assert_allclose(v[[0, 2], 0], expected, rtol=0, atol=1e-6)
        print(name, 'dates/returns/targets', len(w), len(ix), counts)
        for label, agg in zip(('O', 'S', 'X'), v, strict=True):
            print(label, 'loss/retained/S-distance', fmt(agg))
        print('S-O X-S X-O', fmt([*np.diff(v[:, 0]), v[2, 0] - v[0, 0]]))


def compare(model, train, mode):
    # The fixed test vectors, outcomes and all scaffold terms are never permuted.
    v = []
    donor_count = []
    groups = group_ids(train, mode)
    kept = model.x[:, 6:9]
    for perm in maps(train, mode):
        for g in groups:
            assert np.array_equal(np.sort(perm[g]), g)
        donor_count.append(np.any(kept[perm] != kept, axis=1).sum())
        v.append(model.evaluate(11, perm)[2])
    print(mode, 'A triples changed per draw min/mean/max', fmt([
        min(donor_count), np.mean(donor_count), max(donor_count)]))
    return np.array(v)


def describe(name, w, actual, ref):
    o, s, x = (actual[:, 0] @ w.mean(axis=0))
    draws = ref[:, 0] @ w.mean(axis=0)
    p = draws.mean()
    dates = w @ (ref[:, 0].mean(axis=0) - actual[2, 0])
    leave = (dates.sum() - dates) / (len(dates) - 1)
    assert abs(dates.mean() - (p - x)) < 1e-12
    assert abs((s - o) + (p - s) - (p - x) - (x - o)) < 1e-12
    print(name, 'O S X P', fmt([o, s, x, p]))
    print('P-X P-S X-S', fmt([p - x, p - s, x - s]), 'draws worse/equal/better than X',
          (draws > x).sum(), (draws == x).sum(), (draws < x).sum())
    print('P05 P95 retained S-distance', fmt([*np.quantile(draws, [.05, .95]),
                                             *(ref.mean(axis=0)[1:] @ w.mean(axis=0))]))
    print('D by date', fmt(dates), 'delete-one min/max', fmt([min(leave), max(leave)]))
    return p - x


def challenge(model, train, tests, actual, stage):
    if stage == 4:
        print('synthetic targets only, threshold at training median')
        backup = model.partner
        model.partner = np.zeros_like(backup)
        for mode in ('roll', 'shuffle'):
            perm = next(maps(train, mode))
            assert np.array_equal(model.evaluate(11, perm)[2], actual[1])
        model.partner = backup
        print('constant partner controls match S exactly')
    for mode in (['shuffle', 'roll'] if stage == 3 else ['roll']):
        ref = compare(model, train, mode)
        unique = stage == 3 and mode == 'roll'
        for name, ix in split():
            w = weights(tests, ix, unique)
            d = describe(name + (' target-weighted' if unique else ''), w, actual, ref)
            if stage == 4:
                print('planted D > .03', bool(d > .03))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    stage = int(sys.argv[1])
    assert 1 <= stage <= 4
    api, train, tests = panels(*map(Path, sys.argv[2:]))
    model = Model(train, tests, stage == 4)
    actual = np.array([model.evaluate(width, model.identity)[2] for width in (6, 8, 11)])
    if stage == 1:
        audit(api, model, train, tests, actual)
    else:
        challenge(model, train, tests, actual, stage)
