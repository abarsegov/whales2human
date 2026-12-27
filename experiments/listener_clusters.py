"""Exact audit calibration with fair encounter signs in independent small blocks."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb, lcm, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pcd_verify import review_vector

N = 40
GRID = range(27, 33)
LIMIT = F(1, 20)


def pct(x):
    return f"{100*float(x):.8f}"


def tail(n, k, p=F(1, 2)):
    return sum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(k, n+1))


@cache
def counts(u, h):
    a = min(10, u)
    return tuple(comb(h, x)*comb(u-h, a-x) for x in range(a+1))


@cache
def needed(u, boundary, allowance):
    # Invert the certification test. Search the raw true sample count,
    # accounting for a possible extra reported positive and the allowance.
    a = min(10, u)
    null = counts(u, min(u, boundary))
    den = comb(u, a)
    for x in range(a+1):
        certified = max(0, min(x+1, a)-allowance)
        if 40*sum(null[certified:]) <= den:
            return x
    return a+1


@cache
def worst(k, allowance=1):
    maxima = [F(0)]*k + [F(1)]*(N-k+1)
    for s in range(k):
        for u in range(N-s+1):
            minimum = needed(u, k-1-s, allowance)
            if minimum > min(10, u):
                continue
            for h in range(min(u+1, k-s)):
                prob = F(sum(counts(u, h)[minimum:]), comb(u, min(10, u)))
                maxima[s+h] = max(maxima[s+h], prob)
    assert tuple(maxima) == review_vector(N, k, allowance=allowance)
    if allowance == 1:
        assert max(maxima[:k]) <= F(1, 40)
    return tuple(maxima)


def anchor():
    print("k independent copied-pairs copied-pair-power complete (%)")
    for k, expected in zip(GRID, [(1.923865, 5.765915, 78.578195),
                                  (.829450, 5.765915, 78.578195),
                                  (.321329, 2.069473, 61.717265)]):
        values = tail(40, k), tail(20, (k+1)//2), tail(20, (k+1)//2, F(3, 4))
        assert [round(100*float(x), 6) for x in values] == list(expected)
        print(k, *map(pct, values))
    for i, expected in enumerate([6.1418, 2.1680]):
        risk = sum(comb(40, t)*v for t, v in enumerate(worst(27, i)))/2**40
        assert round(100*float(risk), 4) == expected
        print("independent k27 allowance", i, "worst (%)", pct(risk))
    for k in GRID:
        print("k", k, "maximum conditional below k (%)", pct(max(worst(k)[:k])))
    print("all conditional entries agree with direct tail enumeration")


def vertices(size):
    # A vertex places all mass at the centre, or has endpoints bracketing it.
    for m in range(size, 0, -1):
        for lo in range((m+1)//2):
            for hi in range(m//2+1, m+1):
                yield m, lo, hi
        if m % 2 == 0:
            yield m, m//2, m//2


def extend(w, law):
    m, lo, hi = law
    if lo == hi:
        return [0]*lo + w + [0]*(m-lo)
    p = F(m-2*lo, 2*(hi-lo))
    a, b = p.denominator-p.numerator, p.numerator
    out = [0]*(len(w)+m)
    for i, value in enumerate(w):
        out[i+lo] += value*a
        out[i+hi] += value*b
    return out


def mixtures(laws, left=N, index=0, weights=None, desc=()):
    # Repeated convolution with whole-number coefficients. Normalize only at the leaf.
    w = [1] if weights is None else weights
    m = laws[index][0]
    if index == len(laws)-1:
        assert m == 1
        for _ in range(left):
            w = extend(w, laws[index])
        yield desc+(left,), w
        return
    for j in range(left//m+1):
        yield from mixtures(laws, left-j*m, index+1, w, desc+(j,))
        if (j+1)*m <= left:
            w = extend(w, laws[index])


def grouped(laws, counts_by_law):
    # Independent check of winners. Count how many blocks of each type
    # take their upper value using binomials, then sum across combinations.
    factors = []
    for (m, lo, hi), n in zip(laws, counts_by_law):
        if not n or lo == hi:
            factors.append([(n*lo, F(1))])
            continue
        p = (F(m, 2)-lo)/(hi-lo)
        factors.append([(n*lo+i*(hi-lo), comb(n, i)*p**i*(1-p)**(n-i))
                        for i in range(n+1)])
    out = [F(0)]*(N+1)
    for row in product(*factors):
        out[sum(t for t, _ in row)] += prod(prob for _, prob in row)
    assert sum(out) == 1 and sum(t*p for t, p in enumerate(out)) == N//2
    return out


def scale(k):
    v = worst(k)
    den = lcm(*(p.denominator for p in v))
    return [int(den*p) for p in v], den


def describe(laws, desc):
    return " ".join(f"{n}x{m}[{a},{b}]" for (m, a, b), n in zip(laws, desc) if n)


def assess(size):
    laws = tuple(vertices(size))
    assert len(laws) == (3 if size == 2 else 7)
    vectors = {k: scale(k) for k in GRID}
    best = {}
    first = N+1
    number = 0

    def update(key, num, den):
        prev = best.get(key)
        if prev is None or num*prev[0].denominator > prev[0].numerator*den:
            best[key] = F(num, den), desc

    for desc, w in mixtures(laws):
        number += 1
        den = sum(w)
        assert len(w) == N+1 and sum(i*v for i, v in enumerate(w)) == den*(N//2)
        triples = sum(n for n, (m, _, _) in zip(desc, laws) if m == 3)
        copied = all(not n or (a == 0 and b == m) for n, (m, a, b) in zip(desc, laws))
        for k, (v, scale_k) in vectors.items():
            full = sum(w[k:])
            num = full*scale_k + sum(x*y for x, y in zip(w[:k], v[:k]))
            total = den*scale_k
            update((k, "complete"), full, den)
            update((k, "audit"), num, total)
            if copied:
                update((k, "copies"), num, total)
            if k == 29 and num*20 > total:
                first = min(first, triples)
                update((k, "breach", triples), num, total)

    # Count the block multisets independently by the coefficients of
    # the product of (1-z**m)**(-1) over admissible block types.
    ways = [1]+[0]*N
    for m, _, _ in laws:
        for i in range(m, N+1):
            ways[i] += ways[i-m]
    assert number == ways[N]
    for key, (value, desc) in best.items():
        dist = grouped(laws, desc)
        k = key[0]
        test = sum(dist[k:]) if key[1] == "complete" else sum(p*x for p, x in zip(dist, worst(k)))
        assert test == value

    print("block cap", size, "extreme multisets", number)
    print("k max_complete max_complete+2.5pp max_reviewed max_reviewed_copies (%)")
    safe = []
    for k in GRID:
        complete = best[k, "complete"][0]
        reviewed = best[k, "audit"][0]
        copies = best[k, "copies"][0]
        print(k, *map(pct, [complete, complete+F(1, 40), reviewed, copies]))
        if reviewed <= LIMIT:
            safe.append(k)
    print("first safe in grid", min(safe, default=None))
    for k in sorted({29} | set(safe[:1])):
        print("k", k, "copied-pair power (%)", pct(tail(20, (k+1)//2, F(3, 4))))
        for key in ("complete", "audit"):
            val, desc = best[k, key]
            print(" ", key, describe(laws, desc), "exact", val)
    if first <= N:
        val, desc = best[29, "breach", first]
        print("fewest triples breaching 29", first, "risk (%)", pct(val), describe(laws, desc))
    else:
        print("no breach at 29")
    print("all winning distributions checked by grouped binomial sums")


if __name__ == "__main__":
    mode, = sys.argv[1:]
    if mode == "anchor":
        anchor()
    elif mode == "pairs":
        assess(2)
    elif mode == "triples":
        assess(3)
    else:
        raise ValueError("use anchor, pairs or triples")
