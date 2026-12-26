"""Score actual coda moments separately from scheduled controls on T-3382 folds."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

import numpy as np

REV = 'eca783053cce8613d0dac17fac15ec665eb41aca'
FILES = ['stroke-turnover/audit.py', 'stroke_pause.py', 'stroke-pause.sha256', 'nose-axis/stays.csv']
EXPECTED = {
    'original': (95, 12890, 15, 825, .0000687230),
    'revised': (97, 13035, 12, 821, -.0002027363),
    'both-original': (81, 12369, 12, 791, -.0000395634),
    'both-revised': (81, 12369, 12, 764, -.0002334423)
}


class Sources:
    def __init__(self, root, flat):
        self.root, self.flat = root, flat

    def __truediv__(self, name):
        src = self.root / name
        if not src.exists() and str(name).startswith('S06/') and self.flat is not None:
            return self.flat / Path(name).name
        return src


def reader(repo, root, flat=None):
    log = StringIO()
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(log):
        for name in FILES:
            f = Path(tmp) / name
            f.parent.mkdir(exist_ok=True, parents=True)
            data = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob',
                                            REV + ':experiments/' + name])
            f.write_bytes(data)
        audit = runpy.run_path(str(Path(tmp) / FILES[0]))
        old, new, _ = audit['reconstruct'](Sources(root, flat), audit['calibration']())
        audit['replay'](old, new)
    pins = [line.split()[1][:8] for line in log.getvalue().splitlines() if line.startswith('labels ')]
    assert pins == ['67e39d8b', '533a8e05'], pins
    keys = sorted(old.keys() & new.keys())
    assert all((old[k]['t'], old[k]['date']) == (new[k]['t'], new[k]['date']) for k in keys)
    panels = dict(zip(EXPECTED, [list(old.values()), list(new.values()),
                                 [old[k] for k in keys], [new[k] for k in keys]], strict=True))
    return audit, panels, pins


def verified(audit, panels, pins, verbose):
    if verbose:
        print('case label digests', *pins)
    for name, rows in panels.items():
        count = [sum(r['cue'] == arm for r in rows) for arm in (1, 0)]
        count.extend(sum(int(r['Y']) for r in rows if r['cue'] == arm) for arm in (1, 0))
        assert tuple(count) == EXPECTED[name][:4], count
        folds = audit['parent'].lodo(rows, audit['DATES'])
        assert set(folds) == set(audit['DATES']) - {'2015-03-19'}
        v = np.mean([item['gain'] for item in folds.values()])
        assert abs(v - EXPECTED[name][-1]) < 1e-8
        if verbose:
            print(name, 'cue grid late-cue late-grid', *count, 'gain', f'{v:+.10f}')


def fmt(v):
    return ' '.join(f'{x:+.10f}' if abs(x) >= 5e-11 else '+0.0000000000' for x in v)


def evaluate(parent, rows, dates, independent=None):
    x = parent.matrix(rows, True)
    assert np.array_equal(x[:, -1], [r['cue'] for r in rows])
    y = np.array([r['Y'] for r in rows], dtype=float)
    d = np.array([r['date'] for r in rows])
    values = {}
    for day in dates:
        test = d == day
        flag = x[test, -1] == 1
        if not flag.any():
            continue
        train = np.isin(d, [other for other in dates if other != day])
        assert not (train & test).any()
        forecasts = []
        for matrix in (x[:, :-1], x):
            a, b = parent.standardize(matrix[train], matrix[test])
            w = parent.ridge_logistic(a, y[train])
            p = parent.predict(w, b)
            forecasts.append(p)
            if independent is not None:
                alt = independent(matrix[train], y[train], matrix[test])
                np.testing.assert_allclose(p, alt, atol=1e-8, rtol=0)
        base, full = forecasts
        label = y[test]
        diff = (base - label) ** 2 - (full - label) ** 2
        assert (~flag).any()
        late = label[flag] == 1
        cue = diff[flag]
        arm = [diff.mean(), cue.sum() / len(diff), diff[~flag].sum() / len(diff),
               cue.mean(), diff[~flag].mean(), cue[late].sum() / len(cue), cue[~late].sum() / len(cue)]
        assert abs(arm[0] - arm[1] - arm[2]) < 1e-12
        assert abs(arm[3] - arm[5] - arm[6]) < 1e-12
        if independent is not None:
            # Same learned model. The modified test input is raw 0, not standardized 0.
            off = x[test].copy()
            off[:, -1] = 0.
            _, z = parent.standardize(x[train], off)
            disabled = parent.predict(w, z)
            effect = w[-1] / x[train, -1].std()
            minus = 1 / (1 + np.exp(-(w[0] + b @ w[1:] - effect * flag)))
            np.testing.assert_allclose(disabled, minus, rtol=0, atol=1e-12)
            np.testing.assert_allclose(disabled[~flag], full[~flag], rtol=0, atol=1e-12)
            before = (base - label) ** 2 - (disabled - label) ** 2
            after = (disabled - label) ** 2 - (full - label) ** 2
            terms = [before[flag].mean(), after[flag].mean()]
            assert abs(arm[3] - sum(terms)) < 1e-12
            arm.extend(terms)
        values[day] = np.array(arm)
    return values


def report(audit, name, rows, check=None):
    v = evaluate(audit['parent'], rows, audit['DATES'], check)
    a = np.array(list(v.values()))
    assert len(v) == 6 and abs(a[:, 0].mean() - EXPECTED[name][-1]) < 1e-8
    if name.startswith('both'):
        for day, val in v.items():
            print(name, day, fmt(val if check is None else val[[3, 7, 8]]))
    if check is None:
        omit = (a[:, 3].sum() - a[:, 3]) / 5
        print(name, 'mean', fmt(a.mean(axis=0)))
        print(name, 'cue wins', int((a[:, 3] > 0).sum()), 'omit scores', fmt([min(omit), max(omit)]))
    else:
        print(name, 'cue refit switch', fmt(a.mean(axis=0)[[3, 7, 8]]))


def challenge(audit, name, rows):
    parent, dates = audit['parent'], audit['DATES']
    original = evaluate(parent, rows, dates)
    reversed_rows = evaluate(parent, rows[::-1], dates)
    for day in original:
        np.testing.assert_allclose(original[day], reversed_rows[day], rtol=0, atol=1e-8)
    displaced = list(audit['displaced'](rows))
    assert sum(r['cue'] for r in displaced) == sum(r['cue'] for r in rows)
    fake = evaluate(parent, displaced, dates)
    print(name, 'half shift scored dates', *fake.keys())
    for label, table, vals in [('actual', rows, original), ('shifted', displaced, fake)]:
        counts = [sum(r['date'] == d and r['cue'] == 1 for r in table) for d in vals]
        means = np.mean(list(vals.values()), axis=0)
        print(label, 'cues by date', *counts, 'pooled cue', fmt(means[[0, 3]]))
    gains = []
    for drop in dates:
        rest = [d for d in dates if d != drop]
        v = evaluate(parent, rows, rest)
        assert drop not in v
        means = np.mean(list(v.values()), axis=0)
        gains.append(means[3])
        print(name, 'omit', drop, 'scored', len(v), 'pooled cue', fmt(means[[0, 3]]))
    print(name, 'refit cue range', fmt([min(gains), max(gains)]))


def run(audit, panels, stage):
    check = None
    if stage == 2:
        print('pooled cue-part grid-part within-cue within-grid late-part timely-part')
    elif stage == 3:
        check = runpy.run_path(str(Path(__file__).with_name('cg_reference.py')))['probabilities']
        print('within-cue refit switch')
    for name, rows in panels.items():
        if stage in (2, 3):
            report(audit, name, rows, check)
        elif name.startswith('both'):
            challenge(audit, name, rows)
    if stage == 3:
        print('verified independent probabilities for both models in 24 folds')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    stage = int(sys.argv[1])
    assert stage in (0, 1, 2, 3, 4)
    audit, panels, pins = reader(*map(Path, sys.argv[2:]))
    for j in (range(1, 5) if stage == 0 else (stage,)):
        if not stage:
            if j > 1:
                print()
            print(f'CG-0{j}')
        if j == 1 or stage:
            verified(audit, panels, pins, j == 1)
        if j != 1:
            run(audit, panels, j)
