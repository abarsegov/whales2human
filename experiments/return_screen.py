"""RS. Outcome screening with the original cross-night forecasts held fixed."""
import csv
from fractions import Fraction
import hashlib
from itertools import product
from math import fsum, inf
from pathlib import Path
import runpy
from statistics import fmean
import sys
from typing import NamedTuple


PARENT = '24eefc2e1c067d40fa493fb3d243076550a31cfaa8f4a073bc0d8978a7b8db3d'
DAYS = ('182', '186')


class Row(NamedTuple):
    day: str
    tag: str
    key: int
    count: int
    rate: Fraction
    strong: bool
    wait: float
    gain: float
    own: float


def baseline(script, source):
    assert hashlib.sha256(script.read_text(encoding='utf-8').strip().encode()).hexdigest() == PARENT
    p = runpy.run_path(str(script))
    tags = p['read'](source)
    cases = {d: p['select'](tags, d, 0) for d in DAYS}
    expected = {'182': ((124, 59, 65, 0), (23.6980, 22.2853, 22.0395)),
                '186': ((276, 168, 104, 4), (17.0019, 16.6722, 17.3941))}
    result = []
    for day, other in [DAYS, DAYS[::-1]]:
        train = [c for c in cases[other] if c.y is not None]
        fc = [p['Forecast'](c, p['predict'](c.x, train, False),
                            p['predict'](c.x, train, True)) for c in cases[day]]
        result += fc
        kept = [x for x in fc if x.case.y is not None]
        assert all(x.case.target is not None and
                   x.case.target.end < 1000*p['WINDOW'][day][1] for x in fc)
        buzz = sum(x.case.target.buzz for x in fc)
        totals = len(fc), len(kept), len(fc)-len(kept)-buzz, buzz
        scores = [fmean((x.case.y-f(x))**2 for x in kept) for f in (
            lambda x: x.own, lambda x: x.context,
            lambda x: p['shift'](x.context, x.case.x.sign))]
        print('RS-01', day, totals, 'own/context/adjusted', *(round(v, 7) for v in scores))
        assert totals == expected[day][0]
        assert max(abs(a-b) for a, b in zip(scores, expected[day][1])) < .0001
    assert len({x.case.x.b.key for x in result}) == len({x.case.target.key for x in result}) == 400
    return result

def rows_at_issue(source, issued):
    with source.open(encoding='utf-8', newline='') as f:
        counts = {int(r['']): r['ClickN'] for r in csv.DictReader(f) if r['label'] == 'RC'}
    rows, buzz = [], []
    for f in issued:
        c = f.case
        m = c.target
        if m.buzz:
            buzz.append(f)
            continue
        n = Fraction(counts[m.key])
        assert n.denominator == 1 and n >= 0
        rate = n*1000/(m.end-m.start)
        strong = n >= 5 and rate <= 5
        assert strong == (c.y is not None)
        y = min(15., (m.start-c.x.b.end)/1000)
        assert y >= 0 and (not strong or y == c.y)
        gain = f.saving(y)
        rows.append(Row(c.tag[:3], c.tag, m.key, int(n), rate, strong, y, gain,
                        (y-f.own)**2-(y-f.context)**2+gain))
    return rows, buzz


def stats(rows):
    return (len(rows), sum(r.wait == 0 for r in rows), sum(r.wait == 15 for r in rows),
            round(fmean(r.gain for r in rows), 7), round(fmean(r.own for r in rows), 7))


def grid(rows):
    print('RS-02 n, immediate, capped, savings vs context, vs own')
    for day in DAYS:
        sub = [r for r in rows if r.day == day]
        print(day, 'strong', stats([r for r in sub if r.strong]),
              'weak', stats([r for r in sub if not r.strong]), 'all', stats(sub))
    # A relaxed gate admits the intersection of two nested sets.
    high_counts = {frozenset(r.key for r in rows if r.count >= n)
                   for n in {min(5, x.count) for x in rows}}
    low_rates = {frozenset(r.key for r in rows if r.rate <= rate)
                 for rate in {max(5, x.rate) for x in rows}}
    sets = {a & b for a in high_counts for b in low_rates}
    assert frozenset(r.key for r in rows if r.strong) in sets
    assert frozenset(r.key for r in rows) in sets
    frontier = {keys: tuple(fmean(r.gain for r in rows if r.day == d and r.key in keys)
                            for d in DAYS) for keys in sets}
    own = [tuple(fmean(r.own for r in rows if r.day == d and r.key in keys)
                 for d in DAYS) for keys in frontier]
    scores = list(frontier.values())
    print('distinct sets', len(sets), 'positive on both vs context', sum(min(a) > 0 for a in scores),
          'best worse date %.7f' % max(map(min, scores)))
    print('positive vs both baselines on both dates',
          sum(min(a+b) > 0 for a, b in zip(scores, own)))
    for j, d in enumerate(DAYS):
        for name, values in [('context', scores), ('own', own)]:
            v = [a[j] for a in values]
            print(d, name, 'min %.7f max %.7f positive %d' % (min(v), max(v), sum(x > 0 for x in v)))
    return frontier

def monotone(items):
    """Maximum total under any upward-closed choice in (count, -rate)."""
    levels = sorted({-1, 5} | {q for n, q, g in items})
    best = [0.]*len(levels)
    for k in sorted({n for n, q, g in items}):
        prefix, new = -inf, []
        for rate, old in zip(levels, best):
            prefix = max(prefix, old)
            # Larger count may not lower the maximum rate accepted.
            extra = fsum(g for n, q, g in items if n == k and q <= rate)
            new.append(prefix+extra if k < 5 or rate >= 5 else -inf)
        best = new
    return max(best)


def bounds(rows, buzz):
    print('RS-03 best mean (n), best totals under monotone, arbitrary, arbitrary + buzz')
    for d in DAYS:
        sub = [r for r in rows if r.day == d]
        gains = sorted((r.gain for r in sub if not r.strong), reverse=True)
        fixed = [r.gain for r in sub if r.strong]
        best = max((fmean(fixed+gains[:k]), len(fixed)+k) for k in range(len(gains)+1))
        total = fsum(fixed+[g for g in gains if g > 0])
        assert (best[0] > 0) == (total > 0)
        upper = monotone([(r.count, r.rate, r.gain) for r in sub])
        assert fsum(fixed)-1e-9 <= upper <= total+1e-9
        free = fsum(max(f.saving(0), f.saving(15)) for f in buzz if f.case.tag[:3] == d)
        print('%s %.7f (%d) %.7f %.7f %.7f' % (d, *best, upper, total, total+free))

def flow(items):
    """Positive weak gains can force negative ones. Bound that cost by a cut."""
    fixed, weak = [], []
    for n, q, g in items:
        if n >= 5 and q <= 5:
            fixed.append(g)
        else:
            weak.append((n, q, g))
    start, end = len(weak), len(weak)+1
    cap = [dict() for _ in range(end+1)]
    for i, (n, q, g) in enumerate(weak):
        if g <= 0:
            cap[i][end] = -g
        else:
            cap[start][i] = g
            for j, (m, r, h) in enumerate(weak):
                if h < 0 and m >= n and r <= q:
                    cap[i][j] = inf
    while True:
        queue = [start]
        parent = {start: None}
        for x in queue:
            for y, w in cap[x].items():
                if w > 1e-12 and y not in parent:
                    parent[y] = x
                    queue.append(y)
            if end in parent:
                break
        if end not in parent:
            break
        edges, node = [], end
        while node != start:
            edges.append((parent[node], node))
            node = parent[node]
        amount = min(cap[x][y] for x, y in edges)
        for x, y in edges:
            cap[x][y] -= amount
            cap[y][x] = cap[y].get(x, 0.)+amount
    return fsum(fixed)+fsum(cap[start].values())


def fixture():
    fixtures = [[(2, 6, 3), (2, 6, -4), (3, 5, -1), (5, 3, 1)],
                [(3, 7, 6), (2, 9, -2), (4, 6, 5), (4, 8, -7), (5, 4, -3)],
                [(2, 3, -3), (4, 2, -4), (6, 5, -6)]]
    for items in fixtures:
        feasible = []
        for take in product([0, 1], repeat=len(items)):
            if any(not a and n >= 5 and q <= 5 for a, (n, q, g) in zip(take, items)):
                continue
            if any(a and not b and m >= n and r <= q for a, (n, q, _) in zip(take, items)
                   for b, (m, r, _) in zip(take, items)):
                continue
            feasible.append(sum(a*g for a, (_, _, g) in zip(take, items)))
        assert max(feasible) == monotone(items) == flow(items)
    assert monotone(fixtures[1]) == 8 and monotone(fixtures[2]) == -6


def crosscheck(source, rows, grid_scores):
    import return_screen_check
    fixture()
    check = return_screen_check.check(source, [(r.day, r.key, r.gain, r.strong) for r in rows])
    assert check.keys() == grid_scores.keys()
    assert max(abs(a-b) for k in check for a, b in zip(check[k], grid_scores[k])) < 1e-10
    print('RS-04 direct comparison agrees on all sets and savings. Exhaustive fixtures passed.')
    for d in DAYS:
        part = [r for r in rows if r.day == d]
        items = [(r.count, r.rate, r.gain) for r in part]
        assert abs(flow(items)-monotone(items)) < 1e-7
        print('flow bound', d, round(flow(items), 7))
        for group in ['a', 'b', 'positive wait']:
            subset = [r for r in part if (r.wait > 0 if len(group)>1 else r.tag[-1] == group)]
            print(d, group, 'strong', stats([r for r in subset if r.strong]), 'all', stats(subset))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    script, source = map(Path, sys.argv[1:])
    rows, buzz = rows_at_issue(source, baseline(script, source))
    scores = grid(rows)
    bounds(rows, buzz)
    crosscheck(source, rows, scores)
