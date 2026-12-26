"""Independent exact compatibility checker for shared pressure schedules.

Tick indices are tenths of a second (10 ticks per second).
"""
from decimal import Decimal
from functools import lru_cache


def check(rows, mode):
    if mode not in ('links', 'main', 'audit', 'span', '6529', '3735'):
        raise ValueError('unknown mode: ' + str(mode))
    n = len(rows)
    ncol = len(rows[0]['gains']) if n else 2
    zero = (0.0,) * ncol
    if any(len(r['gains']) != ncol for r in rows):
        raise ValueError('inconsistent gain dimensions')

    def tags(key):
        parts = key.split('/')
        if len(parts) != 2:
            raise ValueError('expected two linked tags')
        return tuple(p.split(':', 1)[0] for p in parts)

    def intervals(r):
        a, b = tags(r['key'])
        if mode == 'span':
            ra, rb = tags(r['reference_key'])
            spans = {}
            def add(tag, lo, hi):
                if tag in spans:
                    oldlo, oldhi = spans[tag]
                    spans[tag] = (min(oldlo, lo), max(oldhi, hi))
                else:
                    spans[tag] = (lo, hi)
            for tt, ts in ((r['times'], (a, b)), (r['reference_times'], (ra, rb))):
                add(ts[0], Decimal(tt[0]), Decimal(tt[1]))
                add(ts[1], Decimal(tt[2]), Decimal(tt[3]))
            add(a, Decimal(r['s'] - 99) / 10, Decimal(r['s']) / 10)
            add(b, Decimal(r['t'] - 199) / 10, Decimal(r['t'] + 50) / 10)
            return {k: [v] for k, v in spans.items()}
        d = {}
        a_back = 49 if mode == '3735' else 99
        b_back = 49 if mode in ('6529', '3735') else (99 if mode == 'main' else 199)
        b_forward = 40 if mode == '6529' else 50
        for tag, lo, hi in ((a, r['s'] - a_back, r['s']),
                            (b, r['t'] - b_back, r['t'] + b_forward)):
            d.setdefault(tag, []).append((lo, hi))
        return d

    links = [{r['key'], r['reference_key']} for r in rows]
    ranges = [intervals(r) for r in rows] if mode != 'links' else None
    adj = [0] * n
    for i in range(n):
        for j in range(i):
            conflict = bool(links[i] & links[j])
            if not conflict and ranges is not None:
                for tag in ranges[i].keys() & ranges[j].keys():
                    if any(lo <= end and start <= hi
                           for lo, hi in ranges[i][tag]
                           for start, end in ranges[j][tag]):
                        conflict = True
                        break
            if conflict:
                adj[i] |= 1 << j
                adj[j] |= 1 << i

    def combine(x, y):
        return (x[0] + y[0], x[1] * y[1],
                tuple(a+b for a, b in zip(x[2], y[2])),
                tuple(a+b for a, b in zip(x[3], y[3])))

    @lru_cache(None)
    def solve(mask):
        if not mask:
            return (0, 1, zero, zero)
        # Decompose residual graph into connected components.
        bit = mask & -mask
        component = bit
        frontier = bit
        while frontier:
            next_frontier = 0
            f = frontier
            while f:
                b = f & -f
                f ^= b
                next_frontier |= adj[b.bit_length() - 1]
            frontier = next_frontier & mask & ~component
            component |= frontier
        if component != mask:
            return combine(solve(component), solve(mask ^ component))
        i = bit.bit_length() - 1
        without = solve(mask ^ bit)
        taken = solve(mask & ~bit & ~adj[i])
        gains = rows[i]['gains']
        taken = (taken[0] + 1, taken[1],
                 tuple(x + y for x, y in zip(taken[2], gains)),
                 tuple(x + y for x, y in zip(taken[3], gains)))
        if without[0] > taken[0]:
            return without
        if taken[0] > without[0]:
            return taken
        return (taken[0], taken[1] + without[1],
                tuple(min(a, b) for a, b in zip(taken[2], without[2])),
                tuple(max(a, b) for a, b in zip(taken[3], without[3])))

    return solve((1 << n) - 1)
