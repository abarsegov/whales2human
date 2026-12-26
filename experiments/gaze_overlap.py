"""Exact mean of a sign contrast over all disjoint maximum event selections."""
import csv
import hashlib
import sys
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path

DIGEST = '9242b2b14c49c22404dc3a0f847722c1d735d9f4bf6fc5eecd0516e5dff70b56'
SCALE = 10000


def read(path):
    text = path.read_text(encoding='utf-8-sig').strip()
    assert hashlib.sha256(text.encode()).hexdigest() == DIGEST
    groups = defaultdict(list)
    for i, r in enumerate(csv.DictReader(text.splitlines())):
        ms = Decimal(r['t_arr']) * 1000
        y = Decimal(r['d_slhf']) * SCALE
        g = Decimal(r['g_head'])
        assert g and ms == int(ms) and y == int(y)
        assert r['listener_id'].startswith(r['file'] + ':')
        groups[r['night'], r['listener_id']].append((int(ms), i, int(g > 0), int(y)))
    assert len(groups) == len({k[1] for k in groups}) == 617
    return {k: sorted(v) for k, v in groups.items()}


def contrast(rows):
    p = [y for _, _, g, y in rows if g]
    m = [y for _, _, g, y in rows if not g]
    assert min(len(p), len(m)) >= 2
    return (sum(p)/len(p) - sum(m)/len(m))/SCALE


def greedy(rows, gap, reverse=False):
    out = []
    for item in sorted(rows, key=lambda r: (-r[0] if reverse else r[0], r[1])):
        if not out or abs(item[0]-out[-1][0]) >= gap:
            out.append(item)
    return out


def overview(groups):
    rows = sum(groups.values(), [])
    affected = set()
    edges = 0
    maximum = 0
    for block in groups.values():
        for a, b in combinations(block, 2):
            if b[0]-a[0] < 50000:
                affected.update([a[1], b[1]])
                edges += 1
        maximum += len(greedy(block, 50000))
    print('events / listeners / nights', len(rows), len(groups), len({k[0] for k in groups}))
    print('original dB', f'{contrast(rows):+.7f}')
    print('conflicting pairs / affected events / maximum retained', edges, len(affected), maximum)
    assert len(rows) == 2290 and round(contrast(rows), 4) == .2397


# For each positive count retain (number of schedules, sum of all positive
# outcomes, sum of all negative outcomes). All entries in one table describe
# the same total number of selected events.
UNIT = {0: (1, 0, 0)}


def add(a, k, n, p, m):
    z, u, v = a.get(k, (0, 0, 0))
    a[k] = z+n, u+p, v+m


def block_dp(rows, gap):
    times = [r[0] for r in rows]
    best = [(0, UNIT)]
    for i, (t, _, g, y) in enumerate(rows):
        j = bisect_right(times, t-gap, 0, i)
        before, prev = best[j]
        skip, without = best[i]
        take = before + 1
        table = without.copy() if skip >= take else {}
        if take >= skip:
            for k, (n, p, m) in prev.items():
                add(table, k+g, n, p+n*g*y, m+n*(1-g)*y)
        best.append((max(skip, take), table))
    return best[-1]


def combine(a, b):
    table = {}
    for i, (n, p, m) in a.items():
        for j, (v, q, w) in b.items():
            add(table, i+j, n*v, p*v+n*q, m*v+n*w)
    return table


def exact(groups, gap=50000):
    total, table = 0, UNIT
    early, late = [], []
    for rows in groups.values():
        size, part = block_dp(rows, gap)
        e, l = greedy(rows, gap), greedy(rows, gap, True)
        assert len(e) == len(l) == size
        early.extend(e)
        late.extend(l)
        total += size
        table = combine(table, part)
    ways = sum(a[0] for a in table.values())
    scored, sums = 0, Fraction()
    for k, (n, p, m) in table.items():
        if min(k, total-k) >= 2:
            scored += n
            sums += Fraction(p, k) - Fraction(m, total-k)
    assert scored
    return (total, ways, Fraction(ways-scored, ways), float(sums/(SCALE*scored)),
            contrast(early), contrast(late))


def self_test():
    # Exercise ties, near-touching, just-touching, multiple groups and both
    # possible signs without using any recordings.
    times = (0, 0, 2, 3, 4, 6, 8, 9)
    from itertools import product
    for gap in (2, 3):
        for signs in product((0, 1), repeat=len(times)):
            seq = [(t, i, signs[i], 3*i-7) for i, t in enumerate(times)]
            target, tab = block_dp(seq, gap)
            for size in range(len(seq), 0, -1):
                brute = {}
                for subset in combinations(seq, size):
                    if all(b[0]-a[0] >= gap for a, b in zip(subset, subset[1:])):
                        add(brute, sum(r[2] for r in subset), 1,
                            sum(r[3] for r in subset if r[2]),
                            sum(r[3] for r in subset if not r[2]))
                if brute:
                    assert (size, brute) == (target, tab)
                    break
    left, right = seq[:3], seq[3:]
    right = [(t+20, i, 1-g, y) for t, i, g, y in right]
    assert combine(block_dp(left, 3)[1], block_dp(right, 3)[1]) == block_dp(left+right, 3)[1]


def report(groups, challenge):
    n, ways, missed, score, early, late = exact(groups)
    original = contrast(sum(groups.values(), []))
    print('maximum / number of selections / unscorable fraction', n, ways, missed)
    print('uniform contrast / shift dB', f'{score:+.7f}', f'{score-original:+.7f}',
          'abs shift >= 0.20', abs(score-original) >= .20, 'sign reversal', score*original < 0)
    if not challenge:
        return
    print('earliest / latest dB', f'{early:+.7f}', f'{late:+.7f}')
    strict = exact(groups, 50001)
    print('strict >50s size / contrast / unscorable fraction', strict[0], f'{strict[3]:+.7f}', strict[2])
    nights = sorted({k[0] for k in groups})
    assert len(nights) == 5
    shifts = []
    for night in nights:
        rest = {k: v for k, v in groups.items() if k[0] != night}
        start = contrast(sum(rest.values(), []))
        n, _, missing, end, _, _ = exact(rest)
        shifts.append(end-start)
        print('drop a night, max / original / uniform / shift / unscorable fraction',
              n, f'{start:+.7f}', f'{end:+.7f}', f'{end-start:+.7f}', missing)
    print('paired shift range dB', f'{min(shifts):+.7f}', f'{max(shifts):+.7f}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    self_test()
    groups = read(Path(sys.argv[1]))
    overview(groups)
    report(groups, sys.argv[2:] != ['primary'])
