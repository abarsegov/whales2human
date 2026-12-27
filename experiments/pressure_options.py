"""PRM-04 to 06. Enumerate admissible controls for the fixed observed candidates."""
from bisect import bisect_right
from collections import defaultdict
from itertools import combinations
from math import inf
from pathlib import Path
import sys

import pressure_rematch as pr


def add(table, key, n, cost):
    last, best = table.get(key, (0, inf))
    table[key] = (last+n, min(best, cost))


def combine(a, b):
    result = {}
    for ka, (na, ca) in a.items():
        for kb, (nb, cb) in b.items():
            add(result, ka+kb, na*nb, ca+cb)
    return result


def options(b, targets, compress=False):
    result = []
    assert all(abs(u-t) >= 330 for u, t in combinations(targets, 2))
    for t in targets:
        seen, choices = set(), {}
        for w in b.choices[t]:  # cost then time
            if any(abs(w-z) < 330 for z in targets):
                continue
            ascent = w-b.ages[w]
            if compress and ascent in seen:
                continue
            seen.add(ascent)
            age = abs(b.ages[t]-b.ages[w])/60
            depth = abs(b.p[t]-b.p[w])/5
            delta = abs((b.p[t]-b.p[t-30])-(b.p[w]-b.p[w-30]))/3
            choices[w] = float(age+depth+delta), float(depth), float(age)
        result.append(choices)
    return result


def sweep(opts, y):
    """DP on sorted controls, used candidate mask and total control dives."""
    edges = defaultdict(list)
    for j, row in enumerate(opts):
        for w, cost in row.items():
            edges[w].append((1 << j, cost[0]))
    ticks = sorted(edges)
    complete = (1 << len(opts))-1
    tables = [{(0, 0): (1, 0.)}]
    for w in ticks:
        after = tables[-1].copy()
        eligible = tables[bisect_right(ticks, w-330)]
        for bit, cost in edges[w]:
            for (mask, k), (count, prev) in eligible.items():
                if mask & bit == 0:
                    add(after, (mask | bit, k+y[w]), count, prev+cost)
        tables.append(after)
    return {k: pair for (mask, k), pair in tables[-1].items() if mask == complete}


def show(label, ans):
    print(label, 'by control positives: count, minimum cost',
          ' '.join('%d:%d,%.8f' % (k, n, cost) for k, (n, cost) in sorted(ans.items())) or 'none')


def read():
    q, rec, calls = pr.baseline(*map(Path, sys.argv[1:]))
    result = {}
    for d in pr.EXPECTED:
        rows = []
        for b in sorted(rec):
            if b[:3] != d:
                continue
            block = pr.Block(b, q, rec, calls)
            rows.append((block, [t for _, t, _ in block.base]))
        assert sum(len(v) for _, v in rows) == pr.EXPECTED[d][2]
        result[d] = rows
    return result


def main_test(sample):
    for d, blocks in sample.items():
        total = {0: (1, 0.)}
        observed = 0.
        for b, target in blocks:
            opts = options(b, target)
            assert all(not b.y[t] and not b.y[w] for _, t, w in b.base)
            observed += sum(row[w][0] for row, (_, _, w) in zip(opts, b.base))
            assert all(b.y[t] == 0 for t in target)
            total = combine(total, sweep(opts, b.y))
        assert 0 in total and total[0][1] <= observed+1e-9
        print('PRM-04', d, 'candidates', pr.EXPECTED[d][2], 'published cost %.8f' % observed)
        show('all', total)

def alternative(opts, y, col):
    used = []
    for row in opts:
        candidates = [(cost[0]+cost[col], w) for w, cost in row.items()
                      if all(abs(w-z) >= 330 for z in used)]
        if not candidates:
            return None
        used.append(min(candidates)[1])
    return sum(y[j] for j in used)


def sensitivity(sample):
    for d, blocks in sample.items():
        total = {0: (1, 0.)}
        for b, target in blocks:
            total = combine(total, sweep(options(b, target, True), b.y))
        show('PRM-05 '+d+' one per ascent', total)
        for j, label in [(1, 'depth'), (2, 'age')]:
            dives = [alternative(options(b, target), b.y, j) for b, target in blocks]
            print(d, label, 'double weight, control positives',
                  'abstain' if None in dives else sum(dives))

def verify(sample):
    import pressure_options_check as ref
    assert ref.selftest()
    fixture = [{w: (0.,) for w in (100, 101, 430, 760)} for _ in range(2)]
    assert sweep(fixture, {100: 1, 101: 0, 430: 0, 760: 0}) == {0: (4, 0.), 1: (4, 0.)}
    for d, blocks in sample.items():
        for b, target in blocks:
            for compress in [False, True]:
                direct = ref.solve(b.p, b.ages, b.pool, target, b.y, compress)
                scheduled = sweep(options(b, target, compress), b.y)
                assert direct.keys() == scheduled.keys()
                for k, (n, cost) in direct.items():
                    assert scheduled[k][0] == n and abs(scheduled[k][1]-cost) < 1.e-9
        print('PRM-06', d, 'all assignment counts and minima agree')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    sample = read()
    main_test(sample)
    sensitivity(sample)
    verify(sample)
