"""PGA-01. Two complete reviews per octet. Pure Python, no I/O except self-test."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
import random
from typing import NamedTuple

from gap_quartets import Gap


PAIRS = tuple(combinations(range(8), 2))
ZERO = (0, 0, 0, 0)


def table(word):
    if len(word) < 2 or set(word) - {"0", "1"}:
        raise ValueError("need an anchored binary word")
    t = [0]*4
    for a, b in zip(word, word[1:]):
        t[2*int(a)+int(b)] += 1
    return tuple(t)


def plus(x, y):
    return tuple(a+b for a, b in zip(x, y))


def minus(x, y):
    return tuple(a-b for a, b in zip(x, y))


def total(rows):
    a = b = c = d = 0
    for w, x, y, z in rows:
        a, b, c, d = a+w, b+x, c+y, d+z
    return a, b, c, d


def equal(t):
    return t[0]+t[3]


def q(t):
    return t[1]*t[2]-t[0]*t[3]


def drow(g, interior):
    if not isinstance(interior, str):
        raise ValueError("each review needs a confirmed binary string")
    return minus(table(g.left+interior+g.right), table(g.left+g.right))


def octets(frame):
    buckets = [[], []]
    for j, g in enumerate(frame):
        if g.left not in ("0", "1") or g.right not in ("0", "1") or g.seconds < 0:
            raise ValueError("invalid endpoints or duration")
        buckets[int(g.left == g.right)].append(j)
    for seq in buckets:
        seq.sort(key=lambda j: -frame[j].seconds)
        for j in range(0, len(seq), 8):
            ix = seq[j:j+8]
            yield tuple(ix+[None]*(8-len(ix)))


def draw(frame, rng=None):
    """Retain pairs in octet order, with dummies recorded as None."""
    if rng is None:
        rng = random.SystemRandom()
    return [(row[i], row[j]) for row in octets(frame) for i, j in [rng.choice(PAIRS)]]


def outcome(x, y):
    a, b, c, d = x
    e, f, g, h = y
    diff = a-e, b-f, c-g, d-h
    return (4*(a+e), 4*(b+f), 4*(c+g), 4*(d+h)), 12*q(diff), 12*equal(diff)**2


class Score(NamedTuple):
    counts: tuple
    q_corrected: int
    variance_equal: int


def estimate(frame, pairs, reviews):
    """Use '' only for a confirmed empty gap. Never skip a selected real gap."""
    sets = list(octets(frame))
    if len(pairs) != len(sets):
        raise ValueError("wrong number of draws")
    selected = set()
    for ab, row in zip(pairs, sets):
        if tuple(ab) not in combinations(row, 2):
            raise ValueError("need two slots in increasing order per octet")
        selected.update(i for i in ab if i is not None)
    if selected != set(reviews):
        raise ValueError("review mismatch")
    delta = {i: drow(frame[i], reviews[i]) for i in selected}
    delta[None] = ZERO
    t = total(table(g.left+g.right) for g in frame)
    bias = var = 0
    for i, j in pairs:
        change, b, v = outcome(delta[i], delta[j])
        t, bias, var = plus(t, change), bias+b, var+v
    return Score(t, q(t)-bias, var)


def possible_q(frame, pairs, reviews, missing, cap):
    """Sharp endpoints for the audit statistic with one unreadable selected gap."""
    if cap < 0 or missing is None or missing in reviews:
        raise ValueError("expected a finite nonnegative bound and one missing review")
    vals = [estimate(frame, pairs, {**reviews, missing: "".join(bits)}).q_corrected
            for k in range(cap+1) for bits in product("01", repeat=k)]
    return min(vals), max(vals)


def checks():
    words = ["".join(p) for k in (2, 3) for p in product("01", repeat=k)]
    visible = [table(w[0]+w[-1]) for w in words]
    full = [table(w) for w in words]
    delta = [minus(t, v) for t, v in zip(full, visible)]
    lookup = {(i, j): outcome(delta[i], delta[j]) for i in range(12) for j in range(12)}
    n = 0
    # Includes artificial groupings across endpoint classes to test the algebra.
    for slots in combinations_with_replacement(range(12), 8):
        t = total(full[i] for i in slots)
        v = total(visible[i] for i in slots)
        sq = se = sve = sse = 0
        for i, j in combinations(slots, 2):
            (w, x, y, z), b, var = lookup[i, j]
            est = v[0]+w, v[1]+x, v[2]+y, v[3]+z
            sq += q(est)-b
            se += equal(est)
            sve += var
            sse += (equal(est)-equal(t))**2
        assert (sq, se, sve) == (28*q(t), 28*equal(t), sse)
        n += 1
    print("octet multisets, outcomes", n, 28*n)

    frame = [Gap(w[0], w[-1], F(1)) for w in words]
    interiors = [w[1:-1] for w in words]
    truth = total(full)
    sets = list(octets(frame))
    assert len(sets) == 2
    results = []
    for pairs in product(*(combinations(row, 2) for row in sets)):
        rev = {i: interiors[i] for ab in pairs for i in ab if i is not None}
        results.append(estimate(frame, pairs, rev))
    assert len(results) == 28**2
    assert sum(r.q_corrected-q(truth) for r in results) == 0
    assert sum(r.variance_equal-(equal(r.counts)-equal(truth))**2 for r in results) == 0
    assert total(r.counts for r in results) == tuple(len(results)*x for x in truth)
    one = [Gap("0", "0", 1)]
    assert estimate(one, [(None, None)], {}).counts == (1, 0, 0, 0)
    for pairs, rev in [([], {}), ([(0, 0)], {0: ""}), ([(0, None)], {}),
                       ([(0, None)], {0: "?"}), ([(0, None)], {0: None}),
                       ([(None, None)], {0: ""})]:
        try:
            estimate(one, pairs, rev)
        except ValueError:
            continue
        raise AssertionError("accepted invalid review")
    # Two real same-endpoint gaps 00 and 11, padded by two dummies.
    # One draw can only have additive expectation in the two unseen bits.
    target = [q((1+i, 0, 0, 1+j)) for i, j in product((0, 1), repeat=2)]
    variance = [4*(i*i+j*j)-(i+j)**2 for i, j in product((0, 1), repeat=2)]
    for values, expected in ((target, -1), (variance, -2)):
        assert values[3]-values[2]-values[1]+values[0] == expected
    print("two padded groups", len(results), "bad reviews rejected", 6)
    print("single-slot rectangular contrasts Q, variance(E)", -1, -2)
    print("PASS corrected cross product, table and equal-count variance")


if __name__ == "__main__":
    checks()
