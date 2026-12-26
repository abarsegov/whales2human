"""EL-03. Sensitivity to dependence at two different cluster scales."""
from collections import Counter
from itertools import combinations_with_replacement
from math import comb, exp, lgamma, prod
from pathlib import Path
import sys

from echo_recount import count, binom
from echo_bound import supports, upper, maximum


def law(n, p, rho, alternative=False):
    if rho == 0:
        return [comb(n, j)*p**j*(1-p)**(n-j) for j in range(n+1)]
    if rho == 1:
        return [1-p]+[0.]*(n-1)+[p]
    s = (1-rho)/rho
    a, b = p*s, (1-p)*s
    if alternative:
        def lb(x, y):
            return lgamma(x)+lgamma(y)-lgamma(x+y)
        return [comb(n, j)*exp(lb(a+j, b+n-j)-lb(a, b)) for j in range(n+1)]
    pmf = [prod((b+i)/(s+i) for i in range(n))]
    for j in range(1, n+1):
        pmf.append(pmf[-1]*(n-j+1)/j*(a+j-1)/(b+(n-j)))
    return pmf


def convolve(u, v):
    a, b, c = u
    x, y, z = v
    return (a*x, a*y+b*x, a*z+b*y+c*x)


def tail(sizes, p, rho, alternative=False):
    u = (1., 0., 0.)
    for n in sizes:
        pmf = law(n, p, rho, alternative)
        assert abs(sum(pmf)-1) < 1e-7
        u = convolve(u, (pmf+[0])[:3])
    return sum(u)


def grouped(sizes, p):
    # For a repeated size only the multiplicities of each support matter.
    layer = [(1., 0., 0.)]
    for n, copies in Counter(sizes).items():
        nxt = []
        for block in combinations_with_replacement(supports(n, p, 2, True), copies):
            v = (1., 0., 0.)
            for law_n in block:
                v = convolve(v, law_n)
            nxt.extend(convolve(u, v) for u in layer)
        layer = nxt
    return max(map(sum, layer))


def study(name, sizes):
    print(name, sorted(sizes))
    assert abs(tail(sizes, .2, 0)-binom(sum(sizes), .2, 2)) < 1e-12
    # Tail when entire clusters echo together, from no cluster, a singleton,
    # a double, or two singletons.
    n = len(sizes)
    a, b = sizes.count(1), sizes.count(2)
    expected = .8**n+(a+b)*.2*.8**(n-1)+comb(a, 2)*.04*.8**(n-2)
    assert abs(tail(sizes, .2, 1)-expected) < 1e-12
    print('rho, P(total<=2 | p=.20), 95% upper')
    for rho in [0, .01, .05, .1, .2, .3, .5, .9, 1]:
        print(f'{rho:.2f} {tail(sizes, .2, rho):.8f} {upper(lambda p: tail(sizes,p,rho)):.8f}')
    grid = [tail(sizes, .2, j/1000) for j in range(1001)]
    print('Grid decreases', sum(b < a-1e-12 for a, b in zip(grid, grid[1:])))
    if max(grid) >= .05:
        j = next(i for i, v in enumerate(grid) if v >= .05)
        l, r = (j-1)/1000, j/1000
        for _ in range(40):
            mid = (l+r)/2
            if tail(sizes, .2, mid) < .05:
                l = mid
            else:
                r = mid
        assert abs(tail(sizes, .2, r, True)-.05) < 1e-10
        print(f'First crossing {r:.8f}, beta function check passes')
    else:
        print('No crossing on grid')
    worst = grouped(sizes, .2)
    if name == 'date':
        assert abs(worst-maximum(sizes, 2, .2)) < 1e-12
    print(f'Worst common-mean tail at .20 {worst:.8f}')


if __name__ == '__main__':
    rec = Counter()
    sizes, hits = count(Path(sys.argv[1]), rec_counts=rec)
    assert sum(hits) == 2 and rec.total() == sum(sizes)
    study('date', sizes)
    study('REC', list(rec.values()))
