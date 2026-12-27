"""SP-01. Exact population comparisons under the H laws of #3775."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

import proxy_check

BITS = (0, 1)
C = F(1, 64), F(1, 4)
N = 1200
HORIZONS = (60, 120)
E = F(1, 10)
G = F(1, 20)
# Published first-opportunity risks, no observed data.
PRINTED = {60: ("0.0196667756", "0.0538981485"),
           120: ("0.0471741261", "0.1067886981")}
BLOCKED = {(1, 60): "0.0245203631", (1, 120): "0.0518641142",
           (0, 60): "0.0196667756", (0, 120): "0.0471741261",
           (-1, 60): "0.0161140926", (-1, 120): "0.0437733264"}


def rate(k):
    return F(min(k+120, 420), 3360)


def channel(i, j, error):
    return 1-error if i == j else error


@lru_cache(None)
def joint(sign):
    # Joint probabilities for D, L, A. Factorization, not temporal order.
    table = {}
    for d in range(1, N+1):
        a = rate(d)
        b = {1: rate(61), 0: a, -1: a*a/rate(61)}[sign] if d <= 60 else a
        high = (b-C[0])/(C[1]-C[0])
        # Sum_i P(i)c_i=b. Allocate the call mass a by these two weights.
        for i, part in enumerate((1-high, high)):
            table[d, i, 1] = part*C[i]*a/(N*b)
            table[d, i, 0] = part/N-table[d, i, 1]
        assert sum(table[d, i, 1] for i in BITS) == a/N
    assert min(table.values()) > 0 and sum(table.values()) == 1
    return table


@lru_cache(None)
def data(sign, h):
    cells = joint(sign)
    return {(i, a): (sum(cells[d, i, a] for d in range(1, N+1)),
                     sum(cells[d, i, a] for d in range(1, h+1)))
            for i, a in product(BITS, repeat=2)}


def mass(tab, a, field=0):
    return sum(tab[i, a][field] for i in BITS)


def risk(tab, a):
    return mass(tab, a, 1)/mass(tab, a)


def mix(tab, err):
    return {(k, a): tuple(sum(tab[i, a][j]*channel(i, k, err) for i in BITS) for j in BITS)
            for k, a in product(BITS, repeat=2)}


def standardize(tab):
    return sum(tab[i, 1][0]*tab[i, 0][1]/tab[i, 0][0] for i in BITS)/mass(tab, 1)


def single_formula(tab, err):
    # Variance decomposition of noisy binary state in the quiet stratum.
    q = tab[1, 0][0]/mass(tab, 0)
    signal = (1-2*err)**2*q*(1-q)
    between = signal/(signal+err*(1-err))
    raw = risk(tab, 0)
    return raw+between*(standardize(tab)-raw)


def threshold(tab):
    # The variance fraction decreases strictly from 1 to 0 on [0,1/2].
    def diff(p):
        a = standardize(mix(tab, p))
        assert a == single_formula(tab, p)
        return risk(tab, 1)-a
    lo, hi = F(0), F(1, 2)
    assert diff(lo) > 0 > diff(hi)
    for _ in range(32):
        mid = (lo+hi)/2
        if diff(mid) > 0:
            lo = mid
        else:
            hi = mid
    assert diff(lo) > 0 >= diff(hi) and hi-lo < F(1, 10**8)
    return lo, hi


def proxy(tab, g, e):
    ktab = mix(tab, g)
    single = standardize(mix(ktab, e))
    assert single == single_formula(tab, g+e-2*g*e)
    if e == F(1, 2):
        raise ValueError("Singular proxy matrix")
    # Invert the measurement channel, then check both observable moment equations.
    low, high = (ktab[i, 0][1]/ktab[i, 0][0] for i in BITS)
    step = (high-low)/(1-2*e)
    b = low-e*step, high+e*step
    table = {(x, z, a): tuple(sum(ktab[i, a][j]*channel(i, x, e)*channel(i, z, e)
                                   for i in BITS) for j in BITS)
             for x, z, a in product(BITS, repeat=3)}
    for z in BITS:
        assert sum(table[x, z, 0][0]*b[x]-table[x, z, 0][1] for x in BITS) == 0
    determinant = table[0, 0, 0][0]*table[1, 1, 0][0]-table[1, 0, 0][0]**2
    assert determinant == ktab[0, 0][0]*ktab[1, 0][0]*(1-2*e)**2 > 0
    bridge = sum(table[x, z, 1][0]*b[x] for x, z in product(BITS, repeat=2))/mass(tab, 1)
    assert bridge == standardize(ktab)
    # Bayes Brier risk within a cell is p(1-p).
    def loss(n, y):
        return y*(n-y)/n if n else F(0)
    baseline = sum(loss(*(sum(table[x, z, a][j] for a in BITS) for j in BITS))
                   for x, z in product(BITS, repeat=2))
    with_call = sum(loss(n, y) for n, y in table.values())
    return (risk(tab, 1), risk(tab, 0), standardize(tab), single, bridge,
            baseline-with_call), b


def main():
    if not __debug__:
        raise ValueError("Enable assertions")
    settings = [(F(i, 100), E) for i in (0, 1, 5, 10, 25, 50)]
    settings += list(product((F(0), G), (F(0), F(1, 4), F(45, 100))))
    print("sign h common private true_pp one_pp two_pp Brier_gain b0 b1")
    checks, success = 0, True
    for s, h in product((1, 0, -1), HORIZONS):
        tab = data(s, h)
        a, q, blocked = risk(tab, 1), risk(tab, 0), standardize(tab)
        assert all(abs(x-F(y)) < F(1, 10**9)
                   for x, y in zip((a, q, blocked), (*PRINTED[h], BLOCKED[s, h])))
        assert single_formula(tab, F(0)) == blocked and single_formula(tab, F(1, 2)) == q
        if s == -1:
            bounds = threshold(tab)
            print("threshold", h, *(f"{float(v):.11f}" for v in bounds))
        for g, e in settings:
            values, b = proxy(tab, g, e)
            assert values == proxy_check.check(s, h, g, e)
            checks += 1
            _, _, _, one, two, gain = values
            assert gain >= 0
            if g == 0:
                assert two == blocked
                if s == 0:
                    assert (gain > 0) == (e > 0)
            if g == G and s in (0, -1):
                success &= a < two
            print("%+d %3d %.2f %.2f" % (s, h, g, e),
                  *(f"{float(100*(a-r)):+.7f}" for r in (blocked, one, two)),
                  f"{float(gain):.12f}", *(f"{float(t):+.7f}" for t in b))
        for fn, args in ((proxy, (tab, G)), (proxy_check.check, (s, h, G))):
            try:
                fn(*args, F(1, 2))
            except ValueError:
                continue
            raise AssertionError("Undetected singular system")
    print(checks, "exact comparisons passed, singular guards passed")
    print("5% shared error reverses acceleration and biases the null at both horizons", success)


if __name__ == "__main__":
    main()
