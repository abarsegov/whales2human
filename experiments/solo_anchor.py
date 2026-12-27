"""Individual forecasts that agree on the log duration ratio."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import log
from pathlib import Path
from statistics import mean, median
import runpy
import sys

import numpy as np

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
slh = runpy.run_path(str(HERE/'solo_history.py'))
check = runpy.run_path(str(HERE/'anc_verify.py'))
clock, joint = slh['clock'], slh['joint']
role = slh['role']
LABELS = ('P', 'L', 'R', 'C', 'U')


def span(row):
    return log(float((row.times[-1]-row.times[0])/1000))


@dataclass
class Pair:
    day: str
    lines: tuple
    actual: tuple
    last: tuple
    past: tuple
    m: float
    isolated: bool
    twice: bool

    def forecasts(self, m):
        out = []
        for i in (0, 1):
            own = self.last[i]
            out.append([.75*own+.25*self.last[1-i], own, .5*(own+m),
                        .75*own+.25*m, .75*own+.25*self.past[i]])
        expected = .5*(self.last[0]-self.last[1])
        for j in (0, 2):
            assert abs(out[0][j]-out[1][j]-expected) < 1e-10
        return np.array(out)


def panel(path, field):
    rows = clock.read(path, field)
    history, _ = slh['histories'](rows)
    iso, _ = clock.design(rows, isolated=True)
    by_block, solos = defaultdict(list), defaultdict(list)
    for row in rows.values():
        by_block[row.bout].append(row)
        if history[row.line][0]:
            solos[clock.DAYS[row.bout[0]]].append(span(row))
    centers = {date: median(v) for date, v in solos.items()}
    blocks = list(joint.blocks(rows))
    assert len(blocks) == 74 and sum(len(p) for _, p, _ in blocks) == 454
    pairs = []
    for bout, aligned, _ in blocks:
        d = clock.DAYS[bout[0]]
        m = median(v for date, v in centers.items() if date != d)
        group = by_block[bout]
        for lines in aligned:
            a, b = (rows[i] for i in lines)
            assert a.focal == 1 and b.focal == 0
            cutoff = min(a.times[0], b.times[0])
            prior = sorted((s for s in group if history[s.line][0] and s.times[-1] < cutoff),
                           key=lambda s: (s.times[-1], s.line))
            past = tuple(tuple(s.line for s in prior if role(s) == role(t)) for t in (a, b))
            assert past == check['histories'](group, (a, b))
            if not all(past):
                continue
            spans = [[span(rows[i]) for i in seq] for seq in past]
            q = Pair(d, lines, (span(a), span(b)), tuple(v[-1] for v in spans),
                     tuple(median(v) for v in spans), m, lines in iso, min(map(len, past)) >= 2)
            q.forecasts(m)
            q.forecasts(0.)
            pairs.append(q)
    assert len(pairs) == 283
    return pairs


def support(pairs):
    print('74 blocks, 454 overlaps, 283 with both histories, clipped-history checks passed')
    print('P and R give identical predicted ratios at both centers')
    print('condition pairs dates | A distinct A repeats | B distinct B repeats')
    for name, v in [('full', pairs), ('isolated', [p for p in pairs if p.isolated]),
                    ('two earlier each', [p for p in pairs if p.twice])]:
        n = [len({p.lines[i] for p in v}) for i in (0, 1)]
        print(name, len(v), len({p.day for p in v}), '|', n[0], len(v)-n[0], '|', n[1], len(v)-n[1])


def fmt(values):
    return ' '.join(f'{float(x):+.7f}' for x in values)


def weights(pairs, direction, equal_pairs=False):
    index = defaultdict(list)
    for i, pair in enumerate(pairs):
        index[pair.day, (i if equal_pairs else pair.lines[direction])].append(i)
    n = Counter(d for d, _ in index)
    mat = np.zeros((len(n), len(pairs)))
    which = {d: i for i, d in enumerate(sorted(n))}
    for (day, _), indices in index.items():
        mat[which[day], indices] = 1/(n[day]*len(indices))
    assert np.allclose(mat.sum(axis=1), 1., atol=1e-12, rtol=0.)
    return mat


def score(pairs, label, detail=False, equal_pairs=False, fixed=False):
    costs = np.array([abs(p.forecasts(0. if fixed else p.m)-np.array(p.actual)[:, None])
                      for p in pairs])
    sign = []
    for i, name in enumerate('AB'):
        n = len({p.lines[i] for p in pairs})
        daily = weights(pairs, i, equal_pairs) @ costs[:, i, :]
        ref = check['means']([(p.day, j if equal_pairs else p.lines[i], cost[i])
                              for j, (p, cost) in enumerate(zip(pairs, costs))])
        assert np.max(abs(daily.mean(axis=0)-ref)) < 1e-10
        nd = len(daily)
        diff = daily[:, 1:]-daily[:, 0:1]
        mu = diff.mean(axis=0)
        omit = (diff.sum(axis=0)-diff)/(nd-1)
        valid = n >= 20 and nd >= 3
        passed = np.all(mu >= log(1.01)) and np.all(omit > 0)
        sign.append(valid and mu[1] > 0 and mu[2] > 0)
        print(label, name, 'pairs', len(pairs), 'targets', n, 'dates', nd,
              'L R C U minus P', fmt(mu), 'gate', bool(passed) if valid else 'insufficient')
        if detail:
            draw = np.random.default_rng(40371227).integers(0, nd, (10000, nd))
            intervals = np.quantile(diff[draw].mean(axis=1), [.025, .975], axis=0)
            print('loss P L R C U', fmt(daily.mean(axis=0)))
            print('control: gain, date interval, omit-one range, positive dates')
            for j, rival in enumerate(LABELS[1:]):
                print(rival, fmt([mu[j], *intervals[:, j], min(omit[:, j]), max(omit[:, j])]),
                      int(sum(diff[:, j] > 0)))
    return sign


def optimum(pairs, direction):
    # This anchor sees the test durations. Its loss is a diagnostic only.
    w = weights(pairs, direction).mean(axis=0)
    own = np.array([p.last[direction] for p in pairs])
    actual = np.array([p.actual[direction] for p in pairs])
    pred = np.array([p.forecasts(p.m)[direction, 0] for p in pairs])
    partner = np.dot(w, abs(actual-pred))
    for control, f in [('R', .5), ('C', .25)]:
        knots = (actual - (1-f)*own)/f
        order = np.argsort(knots)
        i = np.searchsorted(np.cumsum(w[order]), .5)
        best = knots[order[i]]
        loss = np.dot(w, abs(actual-((1-f)*own+f*best)))
        brute = min(np.dot(w, abs(actual-((1-f)*own+f*s))) for s in knots)
        assert abs(brute-loss) < 1e-10
        print('outcome-informed', 'AB'[direction], control, 'anchor seconds, loss, control minus P',
              fmt([np.exp(best), loss, loss-partner]))


def stress(path, pairs):
    flags = [score([p for p in pairs if p.isolated], 'isolated'),
             score([p for p in pairs if p.twice], 'two-priors'),
             score(panel(path, slh['FIELDS'][1]), 'second-field'),
             score(pairs, 'equal-pairs', equal_pairs=True),
             score(pairs, 'one-second', fixed=True)]
    print('positive vs R and C throughout challenges: A B', *np.all(flags, axis=0))
    for i in (0, 1):
        optimum(pairs, i)


if __name__ == '__main__':
    path, mode = sys.argv[1:]
    pairs = panel(Path(path), slh['FIELDS'][0])
    if mode == 'support':
        support(pairs)
    elif mode == 'primary':
        score(pairs, 'main', detail=True)
    elif mode == 'stress':
        stress(Path(path), pairs)
    else:
        raise ValueError(mode)
