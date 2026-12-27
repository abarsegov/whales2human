"""RMX-01. Conditional switch counts and exact randomization tail, standard library."""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import product
from math import comb, prod
import sys

import gqa_benchmark as base
import rmx_check

GROUPS = dict(A=("106a", "061b", "115b"), UF=("078a", "085a", "090a"),
              S=("119a", "091a", "097a"), J=("114a", "100a", "133a", "134a"))


def sw(word):
    return sum(a != b for a, b in zip(word, word[1:]))


def parts(n, r):
    if r == 0:
        return int(n == 0)
    return comb(n-1, r-1) if n >= r else 0


def run_poly(n, ones):
    """Coefficient s counts binary words with s switches and given margins."""
    zeros = n-ones
    ways = []
    for runs in range(1, n+1):
        x, y = runs//2, (runs+1)//2
        ways.append(parts(zeros, x)*parts(ones, y)+parts(zeros, y)*parts(ones, x))
    assert sum(ways) == comb(n, ones)
    assert sum(i*w for i, w in enumerate(ways))*n == sum(ways)*2*ones*zeros
    while not ways[-1]:
        ways.pop()
    return ways


def multiply(a, b):
    out = [0]*(len(a)+len(b)-1)
    for j, y in enumerate(b):
        if y:
            for i, x in enumerate(a):
                out[i+j] += x*y
    return out


def tails(words, observed):
    polynomials = [run_poly(len(w), sum(w)) for w in words]
    law = [1]
    for p in sorted(polynomials, key=len):
        law = multiply(law, p)
    denom = prod(comb(len(w), sum(w)) for w in words)
    assert sum(law) == denom and law[observed] > 0
    assert F(sum(i*p for i, p in enumerate(law)), denom) == sum(local(w) for w in words)
    return F(sum(law[observed:]), denom)


def local(word):
    n, b = len(word), sum(word)
    return F(2*b*(n-b), n)


def ends(word):
    if len(word) <= 3:
        return F(sw(word))
    mid = word[1:-1]
    return local(mid)+sum(F(mid.count(1-bit), len(mid)) for bit in (word[0], word[-1]))


def chunks(word, k=6):
    groups = [word[i:i+k] for i in range(0, len(word), k)]
    p = [F(sum(g), len(g)) for g in groups]
    return sum(local(g) for g in groups)+sum(x+y-2*x*y for x, y in zip(p, p[1:]))


def exhaustive():
    cases = 0
    for n in range(1, 11):
        laws = [Counter() for j in range(n+1)]
        fixed, piece = {}, {}
        for w in product((0, 1), repeat=n):
            laws[sum(w)][sw(w)] += 1
            for mapping, key, pred in [(fixed, (sum(w), w[0], w[-1]), ends(w)),
                                       (piece, (sum(w[:6]), sum(w[6:])), chunks(w))]:
                if key not in mapping:
                    mapping[key] = [0, 0, pred]
                row = mapping[key]
                assert row[2] == pred
                row[0] += sw(w)
                row[1] += 1
            cases += 1
        for b, law in enumerate(laws):
            assert run_poly(n, b) == [law[i] for i in range(max(law)+1)]
        for mapping in fixed, piece:
            assert all(F(s, n1) == pred for s, n1, pred in mapping.values())
    print("exhaustive binary lists length 1..10", cases)


def measures(path, blocks, tags):
    words = [tuple(int(bit) for t, bit in seq) for tag, seq in blocks if tag in tags]
    n, b = sum(map(len, words)), sum(map(sum, words))
    edges = n-len(words)
    s = sum(map(sw, words))
    g = F(edges*2*b*(n-b), n*(n-1)) if n > 1 else F(0)
    l, e, c = (sum(map(f, words)) for f in (local, ends, chunks))
    assert (s, g, l, e, c) == rmx_check.counts(path, tags)
    print(n, edges, s, " ".join("%.5f" % x for x in (g, l, e, c, s-g, s-l, l-g, s-e, s-c)))
    return words, s, g, l, e, c


def report(path):
    exhaustive()
    blocks = base.read(path)
    assert set(base.TAGS) == set(sum(GROUPS.values(), ())) | {"103a"}
    assert len(set(sum(GROUPS.values(), ()))) == 13
    print("set n edges S G L ends chunks S-G S-L L-G S-ends S-chunks")
    print("all", end=" ")
    words, s, g, l, e, c = measures(path, blocks, base.TAGS)
    assert s == 1278 and s-g == (s-l)+(l-g)
    p = tails(words, s)
    signs = []
    for label, tags in GROUPS.items():
        print(label, end=" ")
        _, obs, _, exp, _, _ = measures(path, blocks, tags)
        signs.append(obs > exp)
    for tag in base.TAGS:
        print(tag, end=" ")
        measures(path, blocks, [tag])
    with localcontext() as ctx:
        ctx.prec = 14
        print("exact inclusive upper tail rounded", Decimal(p.numerator)/Decimal(p.denominator))
    print("positive groups", sum(signs), "of 4")
    print("cancellation fraction", "%.6f" % ((g-l)/(s-l)) if s != l else "undefined")
    print("passes cancellation, tail, groups, endpoints, chunks",
          s > l and 2*(g-l) >= s-l, p <= F(1, 40), all(signs), s > e, s > c)
    print("PASS short lists and independent expected counts")


if __name__ == "__main__":
    report(sys.argv[1])
