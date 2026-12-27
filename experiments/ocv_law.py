"""OCV-02. Exact switch histograms conditional on time occupancy and block totals."""
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
from math import comb, prod
import sys
from typing import NamedTuple

from occupied_voice import Block, intervals, graph, conflicts, audit
from role_mixture import GROUPS, sw, run_poly, multiply, local
from ocv_check import reference


class Law(NamedTuple):
    hist: list
    fast_sum: int


def exact(b, pad=D(0), pool=False, endpoints=False):
    """Keep exactly the observed pairs of conflicting wearer marks."""
    n = len(b.bits)
    m = sum(b.bits)
    masks = graph(b, pad)
    required = conflicts(b.bits, masks)
    k = max(2, 1+max(x.bit_count() for x in masks)) if pool else 1
    # The number of weighted words never exceeds (k+1)**n.
    # Store each integer polynomial coefficient in a separate field.
    width = ((k+1)**n).bit_length()
    field = (1 << width)-1
    dp = {(0, 0, -1): (1, 1, 0)}
    for i, mask in enumerate(masks):
        fast = i > 0 and b.time[i]-b.time[i-1] <= D(".5")
        after = masks[i+1] if i+1 < n else 0
        choices = (b.bits[i],) if endpoints and i in (0, n-1) else (0, 1)
        nxt = {}
        for (used, live, prev), (poly, weight, quick) in dp.items():
            for bit in choices:
                if not used+bit <= m <= used+bit+n-i-1:
                    continue
                if (live if bit else 0) != required[i]:
                    continue
                mult = k-(mask ^ live).bit_count() if pool and not bit else 1
                assert mult > 0
                key = (used+bit, (live | (bit << i)) & after, bit)
                p, w, f = nxt.get(key, (0, 0, 0))
                switch = i > 0 and prev != bit
                nxt[key] = (p+mult*(poly << (width*switch)), w+mult*weight,
                            f+mult*(quick+weight*(switch and fast)))
        dp = nxt
    value = sum(p for p, w, f in dp.values())
    hist = [(value >> (i*width)) & field for i in range(n)]
    assert hist[sw(b.bits)] and sum(hist) == sum(w for p, w, f in dp.values())
    assert value >> (n*width) == 0
    while not hist[-1]:
        hist.pop()
    return Law(hist, sum(f for p, w, f in dp.values()))


def moment(hist):
    return sum(s*n for s, n in enumerate(hist))


def ratio(x):
    with localcontext() as ctx:
        ctx.prec = 9
        return str(D(x.numerator)/D(x.denominator))


def combine(polys):
    out = [1]
    for p in sorted(polys, key=len):
        if p != [1]:
            out = multiply(out, p)
    assert sum(out) == prod(sum(p) for p in polys)
    return out


def threshold(hist):
    """Smallest number with upper probability at most 1/40."""
    den = sum(hist)
    tail = 0
    for j in range(len(hist)-1, -1, -1):
        tail += hist[j]
        if 40*tail > den:
            return j+1
    raise AssertionError("empty law")


class Result(NamedTuple):
    obs: int
    old: F
    expected: F
    tail: F
    rule: F
    critical: int
    signs: tuple


def analyze(blocks, laws, name, detail=True):
    assert len(blocks) == len(laws)
    s = sum(sw(b.bits) for b in blocks)
    old = sum(local(b.bits) for b in blocks)
    oldlaw = combine([run_poly(len(b.bits), sum(b.bits)) for b in blocks])
    crit = threshold(oldlaw)
    joint = combine([r.hist for r in laws])
    n = sum(joint)
    expected = F(moment(joint), n)
    tail = F(sum(joint[s:]), n)
    rule = F(sum(joint[crit:]), n)
    mean = [F(moment(r.hist), sum(r.hist)) for r in laws]
    assert sum(mean) == expected
    assert old == F(moment(oldlaw), sum(oldlaw))
    signs = tuple(sum(sw(b.bits)-mu for b, mu in zip(blocks, mean) if b.tag in tags)
                  for tags in GROUPS.values())
    print(name, "blocks obs old new residual fraction_absorbed", len(blocks), s,
          "%.6f %.6f %.6f %.6f" % (old, expected, s-expected, (expected-old)/(s-old)))
    print("upper_tail", ratio(tail), "old_critical", crit, "old_rule_probability", ratio(rule),
          "old_rule_miss", ratio(1-rule))
    print("residual A UF S J", *("%.5f" % x for x in signs))
    if detail:
        fast_obs = sum(x != y and u-t <= D(".5") for b in blocks
                       for t, u, x, y in zip(b.time, b.time[1:], b.bits, b.bits[1:]))
        fast_old = sum(local(b.bits)*sum(u-t <= D(".5") for t, u in zip(b.time, b.time[1:]))
                       / (len(b.bits)-1) for b in blocks if len(b.bits) > 1)
        fast_new = sum(F(r.fast_sum, sum(r.hist)) for r in laws)
        print("band obs old new residual")
        print("early", fast_obs, "%.6f %.6f %.6f" % (fast_old, fast_new, fast_obs-fast_new))
        print("later", s-fast_obs, "%.6f %.6f %.6f" % (old-fast_old, expected-fast_new,
              s-fast_obs-expected+fast_new))
    return Result(s, old, expected, tail, rule, crit, signs)


def brute(b, pad=D(0), endpoints=False):
    pairs = [(i, j) for i in range(len(b.bits)) for j in range(i+1, len(b.bits))
             if b.time[i]+b.length[i]+pad > b.time[j]]

    def violations(w):
        return [(i, j) for i, j in pairs if w[i] and w[j]]

    hist, quick = Counter(), 0
    for w in product((0, 1), repeat=len(b.bits)):
        if sum(w) != sum(b.bits) or violations(w) != violations(b.bits):
            continue
        if endpoints and (w[0], w[-1]) != (b.bits[0], b.bits[-1]):
            continue
        hist[sw(w)] += 1
        quick += sum(x != y and u-t <= D(".5") for t, u, x, y in zip(b.time, b.time[1:], w, w[1:]))
    return Law([hist[j] for j in range(max(hist)+1)], quick)


def synthetic():
    cases = 0
    for n in range(1, 8):
        t = tuple(D(i*i+3*i)/10 for i in range(n))
        for y in product((0, 1), repeat=n):
            for dur in [(".1",), ("1", "2.3", ".3"), ("4", ".1"), (".4", ".6", ".8", "1")]:
                b = Block("toy", t, tuple(D(dur[i % len(dur)]) for i in range(n)), y)
                for pad, fix in [(D(0), False), (D(0), True), (D(".5"), False), (D("-.02"), False)]:
                    law = exact(b, pad, endpoints=fix)
                    assert law == brute(b, pad, fix)
                    if dur == (".1",) and pad == 0 and not fix:
                        assert law.hist == run_poly(n, sum(y))
                    cases += 1
    print("binary microcases including conflicts, fixed ends and padding", cases)


def report(path):
    synthetic()
    blocks, _ = intervals(path)
    laws = [exact(b) for b in blocks]
    checks = reference(path)
    assert [(sum(law.hist), moment(law.hist)) for law in laws] == checks
    print("independent counts and first moments matched", len(checks))
    print("blocks one admissible word", sum(n == 1 for n, _ in checks),
          "single switch count", sum(sum(v > 0 for v in law.hist) == 1 for law in laws))
    result = analyze(blocks, laws, "wearer")
    good = [(b, r) for b, r in zip(blocks, laws) if not any(conflicts(b.bits, graph(b)))]
    clean = sum(sw(b.bits)-F(moment(r.hist), sum(r.hist)) for b, r in good)
    print("conflict-free blocks and residual", len(good), "%.6f" % clean)
    assert result.obs == 1278
    old = result.old
    print("passes A, B", 2*(result.expected-old) >= result.obs-old,
          result.tail <= F(1, 40) and min(result.signs) > 0 and clean > 0)


if __name__ == "__main__":
    report(sys.argv[1])
