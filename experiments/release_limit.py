"""RB-02 to RB-04. Exact scheduling bound on the archived timings."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import sys

from pathlib import Path
from release_rows import block, data, inputs, total
from release_dp import optimum


REQUIRED = 614


def intervals(groups, restart=False):
    return {k: sorted([(x.cue.start if restart else x.t, x.target, x.finish)
                       for x in g if x.target is not None], key=lambda z: z[2])
            for k, g in groups.items()}


def best(rows, lag):
    seen = set()
    free = None
    for left, target, right in rows:
        if free is None or left >= free:
            assert target not in seen
            seen.add(target)
            free = right + lag
    assert len(seen) == optimum(rows, lag)
    return len(seen)


def counts(table, lag):
    by = Counter()
    for k, rows in table.items():
        by[block(k)] += best(rows, lag)
    return by


def cap(table, lag):
    return sum(counts(table, lag).values())


def edge(table):
    # Increasing the hold can only delete feasible selections.
    if cap(table, F(0)) < REQUIRED:
        return None
    lo, hi = 0, 1000
    while cap(table, F(hi, 1000)) >= REQUIRED:
        hi *= 2
    while hi - lo > 1:
        mid = (hi + lo) // 2
        if cap(table, F(mid, 1000)) >= REQUIRED:
            lo = mid
        else:
            hi = mid
    low, high = F(lo, 1000), F(hi, 1000)
    # Two feasible sets can differ only across a release/issue equality.
    edges = set()
    for rows in table.values():
        for left, _, _ in rows:
            for _, _, right in rows:
                if right > left - low:
                    break
                if low <= left - right < high:
                    edges.add(left - right)
    for b in sorted(edges, reverse=True):
        if cap(table, b) >= REQUIRED:
            later = min([v for v in edges if v > b] + [high])
            after = (b + later) / 2
            assert cap(table, after) < REQUIRED
            return b, after, low, high
    raise AssertionError('missing boundary')


def show(groups):
    table = intervals(groups)
    lim = edge(table)
    checks = [F(0), F(1, 2), F(1)]
    if lim is not None:
        b, after, lo, hi = lim
        print('exact last feasible (s)', b, f'{float(b):.12f}', 'right-hand probe', after)
        checks += [lo, b, after, hi]
    print('hold seconds | optimum | first-available issues and answers')
    for lag in sorted(set(checks)):
        print(f'{float(lag):.12f}', cap(table, lag), *total(groups, lag))
    if lim is not None:
        a, z = counts(table, b), counts(table, after)
        print('blocks crossing', [(k, a[k], z[k]) for k in sorted(a) if a[k] != z[k]])
        print('block | immediate | half second | boundary | one second')
        for k, i, h, last, one in zip(sorted(a), *[[c[k] for k in sorted(a)] for c in
                [counts(table, F(0)), counts(table, F(1, 2)), a, counts(table, F(1))]]):
            print(k, i, h, last, one)


def robustness(groups, args):
    core = intervals(groups)
    biggest = counts(core, F(0)).most_common(1)[0][0]
    print('largest by immediate capacity', biggest)
    minus = {k: v for k, v in core.items() if block(k) != biggest}
    raw = inputs(*map(Path, args), summed=True)
    print('missing ends by focal role', dict(Counter(int(r.focal) for g in raw.values()
                                                    for r in g if r.end is None)))
    alternatives = [('sum gaps ' + rule, intervals(data(args, summed=rule)))
                    for rule in ('onset', 'printed', 'drop')]
    for name, t in alternatives + [('drop largest', minus),
                    ('new A after release', intervals(groups, restart=True))]:
        z = edge(t)
        print(name, '0,.5,1', *(cap(t, f) for f in (F(0), F(1, 2), F(1))))
        if z is None:
            print('  below target even at zero')
        else:
            last, after, _, _ = z
            print('  edge seconds', last, f'{float(last):.12f}', 'at / after',
                  cap(t, last), cap(t, after))


def quiet(groups):
    lim = edge(intervals(groups))
    checks = sorted(set([F(1, 2), F(1)] + ([] if lim is None else [lim[0]])))
    per = defaultdict(list)
    for k, g in groups.items():
        assert len({x.cue.line for x in g}) == len(g)
        per[k[0], k[1]].extend(x.cue.maxgap for x in g)

    def line(label, gaps):
        ok = [g for g in gaps if g is not None]
        print(label, len(gaps), len(ok), *(sum(g > lag for g in ok) for lag in checks))
    print('archive/day, eligible, complete, interrupted after (s)', *map(float, checks))
    for k in sorted(per):
        line('/'.join(k), per[k])
    for name in ('S19A', 'S04', 'total'):
        line(name, [x for k in per if k[0] == name or name == 'total' for x in per[k]])


if __name__ == '__main__':
    args, mode = sys.argv[1:-1], sys.argv[-1]
    groups = data(args)
    if mode == 'edge':
        show(groups)
    elif mode == 'challenge':
        robustness(groups, args)
    elif mode == 'quiet':
        quiet(groups)
    else:
        raise ValueError(mode)
