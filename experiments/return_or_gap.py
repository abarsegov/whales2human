"""Score whether a B return is listed and, if so, when. T-3432 extension."""
from collections import defaultdict
from hashlib import sha256
import math
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

import numpy as np

REV = '18f3e0b9ec529dee0f482f867d4d80523f8b2943'
PINS = {'inputs.tsv': '170b4351b10304ada3a259505e4f1d951256217dba860e99592b8a73b8705c82',
        'duet.py': 'ba32fde235c26c09b9a50076a8106181f8706fb47341d352945a5baa692759fe'}
GRID = '37cc1e5550dea1f12bf53e7ecaa4c739bfdba6ca1a4f267815c1d9691fe7bbf8'
EXPECTED = {
    'fit': (799, 647, [3.922938, 4.003127, 4.028506, 4.035796]),
    'later': (164, 134, [4.088534, 4.221561, 4.198187, 4.181504]),
    'may': (54, 40, [4.142851, 4.321863, 4.335001, 4.376338]),
}


def load(repo, s01, retag, may, grid):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for sub in ('duet', 'grid-or-reset', 'data/may'):
            (root / sub).mkdir(parents=True)
        for name, pin in PINS.items():
            content = subprocess.check_output(
                ['git', '-C', str(repo), 'cat-file', 'blob', REV + ':experiments/duet/' + name])
            if sha256(content).hexdigest() != pin:
                raise ValueError('parent digest')
            (root / 'duet' / name).write_bytes(content)
        code = grid.read_bytes()
        if sha256(code).hexdigest() != GRID:
            raise ValueError('grid digest')
        script = root / 'grid-or-reset/grid.py'
        script.write_bytes(code)
        for line in (root / 'duet/inputs.tsv').read_text().splitlines():
            pin, name, _ = line.split('\t')
            src = {'dialogues.csv': s01, 'retag.csv': retag}.get(name, may / Path(name).name)
            data = src.read_bytes()
            if sha256(data).hexdigest() != pin:
                raise ValueError('wrong data release ' + name)
            (root / 'data' / name).write_bytes(data)
        api = runpy.run_path(str(script))
        clips = api['api']['data'](root / 'data')
    return api, {k: clips[k] for k in EXPECTED}


def folds(train, rows, development):
    for day in sorted({r.c.day for r in rows}):
        fit = [r for r in train if not development or r.c.day != day]
        test = [r for r in rows if r.c.day == day]
        assert day not in {r.c.day for r in fit}
        yield day, fit, test


def timing(api, train, test):
    return api['predict'](api['complete'](train), test)[:, [0, 2, 3, 4], :]


def fmt(v):
    return ' '.join('%.7f' % x for x in v)


def reproduce(api, panels, show):
    for key, rows in panels.items():
        n, nr, expected = EXPECTED[key]
        assert (len(rows), len(api['complete'](rows))) == (n, nr)
        dayloss = []
        for _, fit, test in folds(panels['fit'], rows, key == 'fit'):
            observed = api['complete'](test)
            probs = timing(api, fit, observed)
            losses = [-np.log2(p[:, r.bin]) for p, r in zip(probs, observed, strict=True)]
            dayloss.append(np.mean(losses, axis=0))
        loss = np.mean(dayloss, axis=0)
        if show:
            print(key, 'dates/issued/returned', len(dayloss), n, nr, 'Own Context Old Restart', fmt(loss))
        np.testing.assert_array_equal(np.round(loss, 6), expected)


def presence(train, test, columns):
    x = np.array([r.c.x for r in train], float)[:, columns]
    y = np.array([r.wait is not None for r in train], int)
    sd = np.where(np.ptp(x, axis=0) == 0, 1., x.std(axis=0))
    predictions = []
    for r in test:
        sq = np.sum(((x - np.array(r.c.x)[columns]) / sd)**2, axis=1)
        nearest = np.argsort(sq, kind='stable')[:40]
        assert len(nearest) == 40
        predictions.append((y[nearest].sum()+1)/42)
    return np.asarray(predictions)


OWN = list(range(6))
CTX = list(range(11))
ACT = OWN + [10]


def score_fold(api, fit, test, stage):
    p = np.column_stack([presence(fit, test, OWN), presence(fit, test, CTX),
                         np.full(len(test), (len(api['complete'](fit))+1)/(len(fit)+2))])
    if stage in ('3', '4'):
        p = np.column_stack([p, presence(fit, test, ACT)])
    timing_law = timing(api, fit, test)
    returned = np.array([r.wait is not None for r in test])
    binary = -np.log2(np.where(returned[:, None], p, 1-p))
    times = np.array([-np.log2(q[:, r.bin]) if r.wait is not None else np.zeros(4)
                      for q, r in zip(timing_law, test, strict=True)])
    joint = binary[:, [0, 1, 1, 1]] + times
    if stage == '4':
        audit_models(fit, test, p, timing_law, joint)
    return binary, times, joint


def daily(items):
    days = defaultdict(list)
    for r, *rest in items:
        days[r.c.day].append(np.concatenate(rest))
    return np.array([np.mean(v, axis=0) for v in days.values()])


def gains(items):
    # Paired Own loss minus Context loss for presence, timing per issue and joint.
    return [(r, np.array([b[0]-b[1], t[0]-t[1], j[0]-j[1]])) for r, b, t, j in items]


def summary(items):
    d = daily(items)
    gain = daily(gains(items))
    n = len(gain)
    print('binary Own Context constant', fmt(d.mean(0)[:3]))
    print('joint Own Context Old Restart', fmt(d.mean(0)[-4:]))
    print('Own minus Context, binary / timing per issue / joint', fmt(gain.mean(0)))
    left = (gain.sum(0) - gain)/(n-1)
    print('omit min', fmt(left.min(0)), 'max', fmt(left.max(0)), 'positive dates', *(gain > 0).sum(0))


def run(api, clips, panels, stage):
    assert stage in ('2', '3', '4')
    for name, rows in panels.items():
        items = []
        for day, fit, test in folds(panels['fit'], rows, name == 'fit'):
            items.extend(zip(test, *score_fold(api, fit, test, stage), strict=True))
        print(name, len(items), 'issued')
        if stage == '2':
            summary(items)
        else:
            witness = witnesses(clips[name], rows)
            if stage == '3':
                coverage(api, clips[name], items, witness)
            else:
                checks = runpy.run_path(str(Path(__file__).with_name('return_checks.py')))
                print(checks['verify_panel'](api, clips[name], rows, [witness[r.c.key] for r in rows]))
                print('neighbours and joint probabilities verified')


def witnesses(clips, rows):
    last = {seq[0].rec: max(v.t for v in seq) for seq in clips if seq}
    onset = {(v.rec, v.i): v.t for seq in clips for v in seq}
    return {r.c.key: last[r.c.key[0]] - onset[r.c.key[:2]] > 8250000 for r in rows}


def coverage(api, clips, items, witness):
    disjoint = {r.c.key for r in api['build'](clips, space=True)[0]}
    activity = daily([(r, np.array([b[3], b[0]-b[3], b[3]-b[1]])) for r, b, _, _ in items])
    print('binary activity loss / Own-activity / activity-Context', fmt(activity.mean(0)))
    full = gains(items)
    total = np.zeros(3)
    for label, cond in [('extended', lambda k: witness[k]), ('no witness', lambda k: not witness[k]),
                        ('disjoint', lambda k: k in disjoint)]:
        subset = [item for item in items if cond(item[0].c.key)]
        n = len(subset)
        number_missing = sum(r.wait is None for r, *_ in subset)
        print(label, 'issued, absent, dates', n, number_missing, len(daily(subset)))
        if n:
            within = daily(gains(subset)).mean(0)
            loss = daily(subset).mean(0)
            print('subset binary Own Context, joint Own Context Old Restart', fmt(loss[:2]), fmt(loss[-4:]))
            print('subset binary/timing/joint gains', fmt(within))
        if label != 'disjoint':
            contrib = daily([(r, g if cond(r.c.key) else np.zeros(3)) for r, g in full]).mean(0)
            print('contribution at all-issue weights', fmt(contrib))
            total += contrib
    np.testing.assert_allclose(total, daily(full).mean(0), atol=1e-13)


def audit_models(fit, test, p, timing_law, joint):
    # Alternate top-k calculation: column-wise squared terms and Python tuple ordering.
    train = np.asarray([r.c.x for r in fit], float)
    test_x = np.asarray([r.c.x for r in test], float)
    scale = train.std(axis=0)
    scale[np.ptp(train, axis=0)==0] = 1.
    has = [int(r.wait is not None) for r in fit]
    for i, row in enumerate(test):
        terms = ((train-test_x[i])/scale)**2
        for j, columns in [(0, OWN), (1, CTX), (3, ACT)]:
            dist = sum(terms[:, k] for k in columns)
            ids = sorted(range(len(fit)), key=lambda k: (float(dist[k]), k))[:40]
            assert p[i, j] == (1+sum(has[k] for k in ids))/42
        assert p[i, 2] == (1+sum(has))/(2+len(fit))
        for j, q in enumerate(timing_law[i]):
            prob = p[i, int(j != 0)]
            joint_p = [prob*float(v) for v in q] + [1-prob]
            assert len(joint_p) == 33 and min(joint_p) > 0 and abs(math.fsum(joint_p)-1) < 1e-13
            index = row.bin if row.wait is not None else 32
            assert abs(math.log2(joint_p[index]) + joint[i, j]) < 1e-12


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    which, *inputs = sys.argv[1:]
    api, clips = load(*map(Path, inputs))
    panels = {k: api['build'](v)[0] for k, v in clips.items()}
    reproduce(api, panels, which == '1')
    if which != '1':
        run(api, clips, panels, which)
