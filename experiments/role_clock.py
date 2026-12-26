"""History replacement in the conditional two-role task of T02 / PR 3670."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.special import ndtr

SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TAGS = '061b 097a 100b 103a 115b 133a 134a'.split()
REF = TAGS[0]
NAMES = ['separate', 'shared', 'fixed', 'A+ref', 'ref+B', 'A', 'B']


@dataclass
class Trial:
    group: str
    block: tuple
    age: float
    a: float
    b: float
    y: int | None
    disjoint: bool


def history(seq, j, freq):
    """Recover the most recent eligible gaps for one role by walking backward."""
    t, _, role = seq[j]
    h = []
    for k in range(j-1, -1, -1):
        u, _, other = seq[k]
        if u < t-30 or len(h) == 5:
            break
        if other == role:
            if freq[t] != 1 or freq[u] != 1:
                break
            h.append(t-u)
            t = u
    return h


def opportunities(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    series = defaultdict(list)
    with path.open(encoding='utf-8') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r['Tag'][2:6]
            if tag in TAGS:
                series[tag, r['REC'], r['Bout']].append((Decimal(r['TsTo']), line, int(r['Whale'])))
    rows, flow = [], Counter()
    for key, seq in sorted(series.items()):
        seq.sort()
        freq = Counter(t for t, _, _ in seq)
        last, free = {}, 0
        group = 'May' if key[0] in ('133a', '134a') else key[0]
        for j, (t, _, b) in enumerate(seq):
            h = []
            if b in last:
                u, older = last[b]
                if t-u <= 30 and freq[t] == freq[u] == 1:
                    h = [t-u] + older[:4]
            last[b] = t, h
            assert h == history(seq, j, freq)
            if not j or not h:
                continue
            prev, _, a = seq[j-1]
            if a == b or t-prev > 10 or not last[a][1]:
                continue
            # Only timestamps through cutoff (and all ties there) enter these features.
            periods = float(median(last[a][1])), float(median(h))
            y, keep = None, False
            if j+1 == len(seq) or seq[j+1][0]-t > 10:
                status = 'unobserved'
            else:
                nxt, _, role = seq[j+1]
                if freq[nxt] > 1:
                    status = 'tie'
                elif role not in (a, b):
                    status = 'outside'
                else:
                    status = 'scored'
                    y = int(role == a)
                    if j-1 >= free:
                        keep, free = True, j+2
            tr = Trial(group, key+(a, b), float(t-prev), *periods, y, keep)
            if group == REF and y is None:
                continue
            if group != REF:
                flow[status] += 1
            rows.append(tr)
    ref = [(x.a+x.b)/2 for x in rows if x.group == REF]
    out = [x for x in rows if x.group != REF]
    fixed = median(ref)
    print('reference count / period s', len(ref), f'{fixed:.7f}')
    print('outside', len(out), sorted(flow.items()))
    print('A next / disjoint', sum(x.y or 0 for x in out), sum(x.disjoint for x in out))
    assert len(ref) == 498 and abs(fixed-4.2865875) < 1e-10
    assert flow == dict(scored=188, tie=1, outside=5, unobserved=12)
    assert sum(x.disjoint for x in out) == 83 and sum(x.y or 0 for x in out) == 136
    return out, fixed


MID = (np.arange(10000)+.5)/1000
X, W = np.polynomial.legendre.leggauss(160)
CHECK = (X+1)*5
ERROR = []


@lru_cache(None)
def race(age, u, v):
    def integral(t, w):
        z, h = np.log((age+t)/u)/.35, np.log(t/v)/.35
        first = np.sum(w*np.exp(-.5*z*z)/(age+t)*ndtr(-h))
        second = np.sum(w*np.exp(-.5*h*h)/t*ndtr(-z))
        return float(first/(first+second))
    p = integral(MID, 1.)
    err = abs(p - integral(CHECK, W))
    ERROR.append(err)
    assert 0 <= p <= 1 and err < 1e-5
    return p


def common(x, median_s):
    return race(x.age, median_s, median_s)


def scored(rows):
    return [x for x in rows if x.y is not None]


def by_group(rows):
    grouped = defaultdict(list)
    for x in rows:
        grouped[x.group].append(x)
    assert len(grouped) == 5
    return grouped


def baseline(rows, f):
    def scores(x):
        pred = race(x.age, x.a, x.b), common(x, (x.a+x.b)/2), common(x, f)
        return [(p-x.y)**2 for p in pred]
    for disjoint, expected in [(False, [.21159, .19295, .19449]),
                               (True, [.23964, .21157, .21743])]:
        data = by_group([x for x in scored(rows) if not disjoint or x.disjoint])
        loss = np.mean([np.mean([scores(x) for x in block], axis=0)
                        for block in data.values()], axis=0)
        print('parent', 'disjoint' if disjoint else 'all', *(f'{v:.5f}' for v in loss))
        assert all(abs(v-u) < .000005 for v, u in zip(loss, expected))


def predictions(x, f):
    return (race(x.age, x.a, x.b), common(x, (x.a+x.b)/2), common(x, f),
            common(x, (x.a+f)/2), common(x, (f+x.b)/2), common(x, x.a), common(x, x.b))


def gain(loss):
    return loss[3]-loss[1]


def panel(rows, f, pattern):
    data = by_group(rows)
    means = []
    print(pattern, 'n', *NAMES, 'A+ref minus shared')
    for g, block in sorted(data.items()):
        loss = np.mean([[(p-x.y)**2 for p in predictions(x, f)] for x in block], axis=0)
        means.append(loss)
        print(g, len(block), *(f'{v:.7f}' for v in loss), f'{gain(loss):+.7f}')
    avg = np.mean(means, axis=0)
    print('equal groups', len(rows), *(f'{v:.7f}' for v in avg), f'{gain(avg):+.7f}')
    return avg, np.array(means)


def rotated(rows):
    # Every b in an ordered-pair block visits a given position once
    # over the complete set of offsets. Include the zero shift.
    blocks = defaultdict(list)
    for x in rows:
        blocks[x.block].append(x)
    changeable = 0
    loss = defaultdict(list)
    for block in blocks.values():
        if len({x.b for x in block}) > 1:
            changeable += len(block)
        for x in block:
            loss[x.group].append(mean((common(x, (x.a+z.b)/2)-x.y)**2 for z in block))
    return changeable, mean(map(mean, loss.values()))


def complete(trials, f):
    low, high = [], []
    for block in by_group(trials).values():
        bounds = []
        for x in block:
            comparator = common(x, (x.a+f)/2)
            shared = common(x, (x.a+x.b)/2)
            values = [(comparator-y)**2-(shared-y)**2
                      for y in ([0, 1] if x.y is None else [x.y])]
            bounds.append((min(values), max(values)))
        low.append(mean(v[0] for v in bounds))
        high.append(mean(v[1] for v in bounds))
    return mean(low), mean(high)


def challenge(trials, f, avg, groups):
    omitted = [gain(np.delete(groups, i, axis=0).mean(axis=0)) for i in range(len(groups))]
    print('all, omit group in display order', *(f'{v:+.7f}' for v in omitted))
    disjoint, _ = panel([x for x in trials if x.disjoint], f, 'disjoint')
    n, rival = rotated(scored(trials))
    print('rotated B within ordered role pair: movable / loss / gain vs rotation',
          n, f'{rival:.7f}', f'{rival-avg[1]:+.7f}')
    print('all binary completions: min max gain', *(f'{v:+.7f}' for v in complete(trials, f)))
    print('checks: gain >= .01 / every omission positive / disjoint positive / beats rotation',
          bool(gain(avg) >= .01), bool(min(omitted) > 0), bool(gain(disjoint) > 0), bool(avg[1] < rival))
    print('quadrature comparisons and max absolute difference', len(ERROR), f'{max(ERROR):.3g}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    trials, f = opportunities(Path(sys.argv[1]))
    baseline(trials, f)
    avg, groups = panel(scored(trials), f, 'all')
    challenge(trials, f, avg, groups)
