"""Past-only adaptive recipient forecast on T-1286 repaired windows."""
from contextlib import redirect_stdout
from dataclasses import replace
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
parent = HERE / 'buzz-recipient/score.py'
assert sha256(parent.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
    'a448c3b0db68beee67386b8cb017de642478e7ca4147ccdffc76b6f92459663e')
ref = runpy.run_path(str(parent))
side = ref['side']
audit = runpy.run_path(str(HERE / 'ar_verify.py'))['audit']
B = np.log(1.5)


def own_logits(train, tag):
    # Rebuild H on own features alone, regardless of the other tag.
    own = {}
    for j in range(6, len(tag.z)):
        row = side['history'](tag, j-1)
        if row is not None and row[0] >= 20:
            own[j] = (row,)
    logits = np.full(len(tag.z), np.nan)
    logits[list(own)] = side['parent']['fit'](train, own, 8, 2)
    return logits


def paired(train, tags, shift):
    panels = {}
    for pair, names in side['LATE'].items():
        records = side['windows'](tags, names, shift)
        (h, c, f, d), surprise = side['forecast'](train, names, records)
        _, rows, features, x, y, *_ = map(np.asarray, zip(*records))
        assert np.max(np.abs((d-h) - B*surprise)) < 1e-12
        assert np.array_equal(y, y.astype(bool))
        q = x[:, ::-1] - surprise
        assert np.all((q >= 0) & (q <= 1))
        series, early = [], []
        for i, name in enumerate(names):
            tag = tags[name]
            keys = {int(r): j for j, r in enumerate(tag.row)}
            assert len(keys) == len(tag.row)
            target = np.array([keys[k] for k in rows[:, i]])
            assert np.all(np.diff(target) > 0) and target.min() >= 6
            assert np.array_equal(tag.mark[target], y[:, i])
            assert np.array_equal(tag.mark[target-2], x[:, i])
            history = own_logits(train, tag)
            assert np.max(np.abs(history[target] - h[:, i])) < 1e-9
            older = np.array([tag.mark[k-6:k-2].mean() for k in target])
            assert np.array_equal(older * 4, features[:, 1-i, 13])
            early.append(older)
            series.append((tag, history, target))
        past = np.column_stack(early)[:, ::-1]
        panels[pair] = h, d, y.astype(float), B * (past-q), series
    return panels


def data(folder, events_file, full=False):
    with redirect_stdout(StringIO()):
        tags = side['parent']['source']['read'](folder, False)
        events = ref['clock']['read_starts'](events_file)
        train = side['design']([(names, side['windows'](tags, names))
                                for names in side['EARLY'].values()])
        assert len(train) == 2 * 729
        versions = ref['versions'](tags, events)
        if not full:
            versions = [next(versions)]
        return {label: paired(train, table, shift) for label, table, shift in versions}


def losses(z, y):
    return np.logaddexp(0., (1 - 2*y) * z)


def fmt(v):
    return ' '.join(f'{float(x):+.7f}' for x in v)


def check(panels, verbose=False):
    ns, costs = [], []
    for pair, (h, d, y, _, _) in panels.items():
        ns.append(len(h))
        costs.append([losses(h, y).mean(), losses(d, y).mean()])
        if verbose:
            print(pair, 'windows', len(h), 'H D', fmt(costs[-1]))
    assert ns == [503, 181, 259, 178]
    mu = np.mean(costs, axis=0)
    assert max(abs(mu - [.520585, .515731])) < 2e-6
    if verbose:
        print('729 historical windows, 1121 repaired windows, 2242 own predictions verified')
        print('equal pair H D H-D', fmt([*mu, mu[0]-mu[1]]))


def offset(tag, h, targets, precision, truncate):
    # At target k, the prediction boundary is the beginning of k-1.
    # Available targets end at k-2. A gap in eligible forecasts need
    # not interrupt an otherwise complete run of deep observations.
    z, base, mark = tag.z, tag.base, tag.mark
    assert np.all(np.isfinite(z[targets-1]) & (z[targets-1] >= 20))
    complete = base & (z >= 20) & np.isfinite(z) & np.isin(mark, [0, 1])
    h = np.where(np.r_[False, base[:-1]] & base, h, np.nan)
    last_stop = np.maximum.accumulate(np.where(complete, -1, np.arange(len(z))))
    index = np.arange(len(z))[None, :]
    visible = (index > last_stop[targets-2, None]) & (index <= targets[:, None]-2)
    use = visible & np.isfinite(h)[None, :]
    i, j = np.nonzero(use)
    assert (j <= targets[i]-2).all() and complete[j].all()
    if truncate:
        for t, k in enumerate(targets):
            prefix = complete[:k-1]
            start = len(prefix) - np.cumprod(prefix[::-1]).sum()
            keep = np.flatnonzero(np.isfinite(h[:k-1][start:])) + start
            assert np.array_equal(keep, np.flatnonzero(use[t]))
    counts = use.sum(axis=1)
    b = np.zeros(len(targets))
    for _ in range(60):
        p = 1 / (1 + np.exp(-(h[j] + b[i])))
        gradient = precision*b + np.bincount(i, weights=p-mark[j], minlength=len(b))
        if max(abs(gradient)) < 1e-11:
            break
        curvature = precision + np.bincount(i, weights=p*(1-p), minlength=len(b))
        b -= np.clip(gradient / curvature, -1, 1)
    else:
        raise ArithmeticError('intercepts failed to converge')
    independent, n = audit(z, base, mark, h, targets, precision)
    assert np.array_equal(counts, n) and max(abs(b - independent)) < 1e-8
    return b, counts


def adapted(panels, precision, detail=False):
    stats, sizes, by_tag = [], [], []
    if detail:
        print('pair: H A D P O losses | H-D A-P O-P H-P H-A gains')
    for pair, (h, d, y, other, series) in panels.items():
        offsets, counts = zip(*(offset(*s, precision, detail) for s in series))
        a = h + np.column_stack(offsets)
        p = a + (d-h)
        o = a + other
        n = np.column_stack(counts)
        l = losses(np.stack([h, a, d, p, o]), y)
        costs = l.mean(axis=(1, 2))
        gains = costs[[0, 1, 4, 0, 0]] - costs[[2, 3, 3, 3, 1]]
        stats.append(gains)
        sizes.append(len(h))
        tag_scores = (l[1]-l[3]).mean(axis=0)
        by_tag.extend(tag_scores)
        if detail:
            print(pair, fmt(costs), '|', fmt(gains))
            print(' A-P left right', fmt(tag_scores), 'n', len(h), 'per recipient')
            for label, use in [('0-4', n < 5), ('5+', n >= 5)]:
                print(' previous opportunities', label, int(use.sum()), 'A-P H-D H-A',
                      fmt([v[use].mean() for v in [l[1]-l[3], l[0]-l[2], l[0]-l[1]]])
                      if use.any() else 'empty')
    stats = np.array(stats)
    mu = stats.mean(axis=0)
    omitted = (stats.sum(axis=0) - stats)/3
    wins = int(sum(stats[:, 1] > 0))
    tags = int(sum(x > 0 for x in by_tag))
    ok = (mu[1] >= .005 and wins >= 3 and tags >= 6 and min(omitted[:, 1]) > 0
          and mu[2] > 0 and mu[3] > 0)
    print('windows', sum(sizes), 'H-D A-P O-P H-P H-A', fmt(mu),
          'A-P wins pairs/tags', wins, tags, 'joint', bool(ok))
    if detail:
        draws = list(product(range(4), repeat=4))
        boot = stats[np.array(draws)].mean(axis=1)
        for m, name in enumerate(('H-D', 'A-P', 'O-P', 'H-P', 'H-A')):
            print(name, 'omit each pair', fmt(omitted[:, m]), 'resampled 95%',
                  fmt(np.quantile(boot[:, m], [.025, .975])))
        print('D gain minus P gain against respective baselines', fmt([mu[0]-mu[1]]))
    return mu


def stress(variants):
    checks = []
    for label, v in variants.items():
        for precision in ((.25, 4.) if label == 'events +0 ms' else (1.,)):
            print(label, 'precision', precision)
            scores = adapted(v, precision)
            checks.append(scores[1] > 0 and scores[2] > 0)
    assert len(checks) == 8
    print('signs survive all challenges', all(checks))


def keyed(panel):
    h, d, y, other, series = panel
    a = h + np.column_stack([offset(*s, 1., False)[0] for s in series])
    x = np.column_stack([tag.mark[k-2] for tag, _, k in series])[:, ::-1]
    q = x - (d-h)/B
    p, o = a + (d-h), a + other
    gain = losses(a, y)-losses(p, y)
    control = losses(o, y)-losses(p, y)
    # Softplus cross-difference has no current outcome term.
    lse = lambda v: np.logaddexp(0., v)
    interaction = lse(p)-lse(a)-lse(d)+lse(h)
    assert np.max(abs((losses(h, y)-losses(d, y))-gain-interaction)) < 1e-12
    table = {}
    for i, (tag, _, target) in enumerate(series):
        for row, k in enumerate(target):
            own = side['history'](tag, k-1)
            table[i, int(tag.row[k])] = [y[row, i], h[row, i], a[row, i],
                                         x[row, i], q[row, i], gain[row, i],
                                         control[row, i], *own]
    assert len(table) == y.size
    return table, gain.mean(), control.mean()


def matched(variants):
    nominal = {k: keyed(v) for k, v in variants['events +0 ms'].items()}
    for shift in ('right -15 s', 'right +15 s'):
        print(shift)
        print('pair: full N0 N1 matched flips | full A-P before after | matched A-P before after',
              '| matched O-P before after | change due x q | full O-P before after')
        results, counts = [], []
        for pair, panel in variants[shift].items():
            left, g0, o0 = nominal[pair]
            right, g1, o1 = keyed(panel)
            keys = sorted(left.keys() & right.keys())
            t0, t1 = (np.array([t[k] for k in keys]).T for t in (left, right))
            assert np.array_equal(t0[7:], t1[7:])
            assert np.max(np.abs(t0[:3]-t1[:3])) < 1e-10
            y, h, a, x0, q0, v00, c0 = t0[:7]
            x1, q1, v11, c1 = t1[3:7]
            v10 = losses(a, y) - losses(a+B*(x1-q0), y)
            v01 = losses(a, y) - losses(a+B*(x0-q1), y)
            dx = .5*((v10-v00)+(v11-v01))
            dq = .5*((v01-v00)+(v11-v10))
            assert max(abs(dx+dq-(v11-v00))) < 1e-12
            n = [len(left), len(right), len(keys), int(sum(x0 != x1))]
            row = [g0, g1, v00.mean(), v11.mean(), c0.mean(), c1.mean(),
                   dx.mean(), dq.mean(), o0, o1]
            counts.append(n)
            results.append(row)
            print(pair, *n, '|', fmt(row))
        print('total/equal pairs', *np.sum(counts, axis=0), '|', fmt(np.mean(results, axis=0)))


if __name__ == '__main__':
    folder, events, mode = sys.argv[1:]
    panels = data(Path(folder), Path(events), mode in ('stress', 'match'))
    primary = panels['events +0 ms']
    check(primary, mode == 'check')
    if mode == 'primary':
        adapted(primary, 1., True)
    elif mode == 'stress':
        stress(panels)
    elif mode == 'match':
        matched(panels)
    elif mode != 'check':
        raise ValueError(mode)
