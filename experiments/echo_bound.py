"""EL-02. Independent clusters, arbitrary dependence inside each one. No resampling."""
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import sys

from echo_recount import binom, count


def supports(n, p, k, prune):
    """Keep the part at counts 0..k of the extreme distributions with mean n*p."""
    mu = n*p
    found = set()
    for a in range(min(n, k)+1):
        if a > mu:
            break
        if a == mu:
            found.add(tuple(int(j == a) for j in range(k+1)))
        for b in range(a+1, n+1):
            if b < mu or (prune and k < b < n):
                continue
            u = (b-mu)/(b-a)
            found.add(tuple(u if j == a else 1-u if j == b else 0 for j in range(k+1)))
    return found


def maximum(sizes, k, p):
    # Partial convolution. Never maximize intermediate coefficients separately.
    layer = [(1,) + (0,)*k]
    for n in sorted(sizes):
        options = supports(n, p, k, True)
        layer = [tuple(sum(v[i]*option[j-i] for i in range(j+1)) for j in range(k+1))
                 for v in layer for option in options]
    return max(map(sum, layer))


def brute(sizes, k, p):
    # Small exact check without the high-end reduction or convolution.
    configs = [supports(n, p, k, False) for n in sizes]
    small = [u for u in product(range(k+1), repeat=len(sizes)) if sum(u) <= k]
    return max(sum(prod(row[j] for row, j in zip(rows, u)) for u in small)
               for rows in product(*configs))


def synced(sizes, k, p):
    # Whole date succeeds or fails as one.
    return sum(p**sum(bits)*(1-p)**(len(bits)-sum(bits))
               for bits in product((0, 1), repeat=len(sizes))
               if sum(i*n for i, n in zip(bits, sizes)) <= k)


def upper(fun):
    l, r = 0., 1.
    for _ in range(39):
        p = (l+r)/2
        if fun(p) > .05:
            l = p
        else:
            r = p
    return r


def report(sizes, hits):
    k, days = sum(hits), len(sizes)
    print('date sizes', sizes, 'hits', hits)
    for p in [.1, .2, .3]:
        worst = maximum(sizes, k, p)
        joint = synced(sizes, k, p)
        iid = binom(sum(sizes), p, k)
        by_day = binom(days, p, k)
        assert max(iid, joint) <= worst+1e-10 <= by_day+2e-10
        print(f'p={p:.1f} P(total<={k}) iid {iid:.7f} synchronized {joint:.7f} '
              f'maximum {worst:.7f} date-event ceiling {by_day:.7f}')
    limit = upper(lambda p: maximum(sizes, k, p))
    print(f'95% upper iid {upper(lambda p: binom(sum(sizes), p, k)):.7f} '
          f'common mean {limit:.7f} any per date {upper(lambda p: binom(days, p, k)):.7f}')
    assert maximum(sizes, k, limit-1e-8) > .05 >= maximum(sizes, k, limit)
    # For unequal means a product test inverts E[prod(1-X_i/n_i)] = prod(1-p_i).
    obs = prod(1-x/n for x, n in zip(hits, sizes))
    target = .05*obs
    equal = 1-target**(1/days)
    # Minimize sum n_i*q_i with prod q_i >= target, 0 < q_i <= 1.
    lo, hi = 0., max(sizes)
    for _ in range(60):
        c = (lo+hi)/2
        if prod(min(1, c/n) for n in sizes) < target:
            lo = c
        else:
            hi = c
    missing = [min(n, hi) for n in sizes]
    weighted = 1-sum(missing)/sum(sizes)
    assert abs(prod(q/n for q, n in zip(missing, sizes))-target) < 1e-12
    # One model puts mass .0501 on the entire observation and .9499 on a
    # different outcome in the largest cluster only.
    j = sizes.index(max(sizes))
    example = (k+.9499*(sizes[j]-hits[j]))/sum(sizes)
    assert example <= weighted+1e-10
    print(f'Unequal means: product observed {obs:.7f}, upper equal-date {equal:.7f}, '
          f'upper cue-weighted {weighted:.7f}, possible cue-weighted mean {example:.7f}')


if __name__ == '__main__':
    for sizes in ([2, 3, 6], [1, 4, 5]):
        for k in [1, 2]:
            for p in [Fraction(1, 5), Fraction(1, 3), Fraction(1, 2), Fraction(7, 8)]:
                assert maximum(sizes, k, p) == brute(sizes, k, p)
    print('16 rational small cases agree.')
    sizes, hits = count(Path(sys.argv[1]))
    report(sizes, hits)
    i = sizes.index(max(sizes))
    print('Without the largest date')
    report(sizes[:i]+sizes[i+1:], hits[:i]+hits[i+1:])
