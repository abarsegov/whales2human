"""Solve exact feasible clock intervals for each directed issue, without fitting."""
from bisect import bisect_right
from collections import Counter, defaultdict
import hashlib
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headings as h


def mask(a, t, g, env):
    """One bit per boundary or open-cell representative, at half tenths.

    On the donor clock, selected minute a must be latest complete, age
    strictly under one minute. The prior three minutes must clear all
    environmental restrictions as one contiguous four-minute interval.
    """
    begin, stop, marks = env
    lo = max(-2*g, 2*(t-a-1200)+1, 2*(begin-a+1800))
    hi = min(2*g, 2*(t-a-600), 2*(stop-a-600))
    if hi < lo:
        return 0
    bits = ((1 << (hi-lo+1))-1) << (lo+2*g)
    for z in marks:
        # Open overlap interval. A block can touch a history at either end.
        left = max(lo, 2*(z-a-600)+1)
        right = min(hi, 2*(z+36600-a+1800)-1)
        if left <= right:
            bits &= ~(((1 << (right-left+1))-1) << (left+2*g))
    return bits


def panel(rows, group):
    _, tags, _, _, g = group
    angles, env = h.layout(rows, group)
    full = (1 << (4*g+1))-1
    recipient, grid, valid, both = set(), set(), set(), set()
    possible, always, stable = {}, set(), {}
    nominal = h.score(rows, group)[0]
    by_shift = defaultdict(Counter)
    for A, B in permutations(tags, 2):
        donor, focal = angles[A], angles[B]
        times = sorted(rows[A])
        for t in rows[B]:
            if not h.chain(focal, t, 5) or not h.good(t-2400, t+600, env):
                continue
            k = A, B, t
            recipient.add(k)
            seen, support = 0, set()
            for a in times[bisect_right(times, t-1200-g):bisect_right(times, t-600+g)]:
                if not h.chain(rows[A], a, 4):
                    continue
                grid.add(k)
                if not h.chain(donor, a, 4):
                    continue
                valid.add(k)
                ok = mask(a, t, g, env)
                if not ok:
                    continue
                both.add(k)
                if not h.opposed(donor, focal, a, t):
                    continue
                assert (ok & seen) == 0
                seen |= ok
                support.add(a)
                if ok == full:
                    stable[k] = a
            if seen:
                possible[k] = support
                by_shift[A,B].update(i for i in range(4*g+1) if (seen >> i) & 1)
                if seen == full:
                    always.add(k)
    series = [sum(c[i] for c in by_shift.values()) for i in range(4*g+1)]
    for i in (0, 2*g, 4*g):
        assert series[i] == len(h.score(rows, group, i//2-g)[0])
    assert all(nominal.get(k) == v for k, v in stable.items())
    return (nominal, possible, always, stable, recipient, both), (grid, valid, series)


def distinct(keys):
    return len({(b, t) for a, b, t in keys})


def signature(result):
    lines = []
    for i, z in enumerate(result):
        for k in sorted(z):
            a = z[k] if isinstance(z, dict) else None
            lines.append(str((i, k, sorted(a) if isinstance(a, set) else a)))
    return hashlib.sha256(("\n".join(lines)+"\n").encode("ascii")).hexdigest()


def self_test():
    env = (-10**6, 10**6, [])
    # s in (-600,0] in tenths; -600 is excluded. End exactly on a mark is OK.
    assert mask(0, 600, 600, env) == ((1 << 1200)-1) << 1
    assert mask(0, 600, 130, (-1800, 600, [600])) == 1 << 260
    assert mask(0, 600, 130, (-1800, 600, [599])) == 0
    assert mask(0, 600, 130, (-1800, 600, [-38400])) == 1 << 260
    assert mask(0, 600, 130, (-1800, 600, [-38399])) == 0
    assert [h.vote(q, 3590) for q in (139, 140, 1490, 1491)] == [0, 1, 1, 0]


if __name__ == "__main__":
    self_test()
    rows = h.data()
    print("All counts directed, except column starting unique. 'fixed' uses one shift value applied to A in each direction.")
    print("date B grid quality both nominal union intersection same_anchor unique(nom/union/inter/same) fixed_min_max")
    for group in h.DATES:
        r, (grid, valid, series) = panel(rows, group)
        nom, possible, always, stable, recipient, both = r
        print(group[0], *(len(x) for x in (recipient, grid, valid, both, *r[:4])),
              "/".join(str(distinct(x)) for x in r[:4]), min(series), max(series))
        print("  signature", signature(r))
        if group[0] == "2019-09-12":
            for d in permutations(group[1], 2):
                print("  A B", *d, *(sum(k[:2] == d for k in x)
                      for x in (recipient, grid, valid, both, *r[:4])))
