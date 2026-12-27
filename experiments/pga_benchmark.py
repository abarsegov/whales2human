"""PGA-02. Exact variance and fixed simulations of partial catalogue audits."""
import math
import random
import sys
from fractions import Fraction as F

import gqa_benchmark as base
import paired_audit as a
from pga_reference import reference


def prepare(blocks, mask, omit=""):
    frame, change, _ = base.masked(blocks, mask, omit)
    interiors = []
    truth = []
    for number, (tag, block) in enumerate(blocks, 1):
        if tag == omit or len(block) < 2:
            continue
        word = "".join(s for t, s in block)
        truth.append(a.table(word))
        hide = mask == "switch" or (mask == "mixed" and number % 2 == 1)
        start = 0
        for end in range(1, len(block)):
            if end != len(word)-1 and (word[end] != word[end-1]) == hide:
                continue
            gap = frame[len(interiors)]
            assert (gap.left, gap.right) == (word[start], word[end])
            assert gap.seconds == F(block[end][0]-block[start][0])
            interiors.append(word[start+1:end])
            start = end
    assert len(interiors) == len(frame)
    t = a.total(truth)
    v = a.total(a.table(g.left+g.right) for g in frame)
    delta = [a.drow(g, s) for g, s in zip(frame, interiors)]
    assert [a.equal(x) for x in delta] == change
    assert a.plus(v, a.total(delta)) == t
    assert all(d[1] == d[2] for d in delta)
    return t, v, frame, interiors, delta


def exact(t, frame, delta):
    # Track covariance of 00, 01 and 11 errors and variance of the
    # corrected Q error as we add independent, centered octet errors.
    # The changes in 01 and 10 are identical for every anchored path.
    cov28 = [[0]*3 for _ in range(3)]
    var784 = bias28 = ev28 = 0
    choices = []
    for row in a.octets(frame):
        ds = [a.ZERO if i is None else delta[i] for i in row]
        center = a.total(ds)
        group = []
        hs = []
        errors = []
        for i, j in a.PAIRS:
            d, c, ve = a.outcome(ds[i], ds[j])
            e = a.minus(d, center)
            h = a.q(a.plus(t, e))-a.q(t)-c
            # Previously accumulated errors interact with this group's errors.
            x, y, _, z = e
            u = (-z, 2*y, -x)
            var784 += 28*h*h+sum(u[r]*cov28[r][s]*u[s] for r in range(3) for s in range(3))
            bias28 += c
            ev28 += ve
            hs.append(h)
            errors.append((x, y, z))
            group.append((*d, c, ve))
        assert sum(hs) == 0 and all(sum(col) == 0 for col in zip(*errors))
        for r in range(3):
            for s in range(3):
                cov28[r][s] += sum(e[r]*e[s] for e in errors)
        choices.append(group)
    assert ev28 == cov28[0][0]+2*cov28[0][2]+cov28[2][2]
    assert bias28 == cov28[1][1]-cov28[0][2]
    return F(var784, 784), F(ev28, 28), F(bias28, 28), choices


def cost(frame, setup):
    full = sum(g.seconds+setup for g in frame)
    cap = sum(sum(frame[j].seconds+setup for j in row[:2] if j is not None)
              for row in a.octets(frame))
    assert cap >= full/4
    return full, full/4, cap


def measure(path, blocks, mask, omit=""):
    t, v, frame, interiors, delta = prepare(blocks, mask, omit)
    vq, ve, bias, choices = exact(t, frame, delta)
    assert (t, a.q(t), vq, ve) == reference(path, mask, omit)
    (ind, old, *_), _cost = base.details(frame, [a.equal(d) for d in delta])
    costs = [cost(frame, h) for h in (0, 2)]
    budget = 10*ve <= 9*ind and all(10*cap <= 3*full for full, _, cap in costs)
    precision = a.q(t) != 0 and a.q(t)**2 >= 4*vq
    return (t, v, frame, interiors, choices), (vq, ve, bias, ind, old, costs, budget, precision)


def wilson(hits, n):
    z = 1.96
    p = hits/n
    m = p+z*z/(2*n)
    w = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return (m-w)/(1+z*z/n), (m+w)/(1+z*z/n)


def simulate(data, seed, n=50000):
    t, v, frame, interiors, choices = data
    truth_q = a.q(t)
    truth_e = a.equal(t)
    rng = random.Random(seed)
    ok = raw = zero = covered = tie = 0
    for trial in range(n):
        w, x, y, z = v
        b = ve = 0
        for group in choices:
            f, g, h, k, c, u = group[rng.randrange(28)]
            w += f
            x += g
            y += h
            z += k
            b += c
            ve += u
        naive = x*y-w*z
        corr = naive-b
        if not trial:
            pairs = a.draw(frame, random.Random(seed))
            reviews = {i: interiors[i] for ab in pairs for i in ab if i is not None}
            assert a.estimate(frame, pairs, reviews) == ((w, x, y, z), corr, ve)
        ok += corr*truth_q > 0
        raw += naive*truth_q > 0
        tie += corr == 0
        zero += ve == 0
        covered += (100*(w+z-truth_e))**2 <= 196**2*ve
    lo, hi = wilson(ok, n)
    print("seed n corrected_ok naive_ok ties zero_var E_coverage", seed, n, ok, raw, tie, zero, covered)
    print("accuracy Wilson_lo Wilson_hi coverage", f"{ok/n:.6f} {lo:.6f} {hi:.6f} {covered/n:.6f}")
    return lo >= .95, .93 <= covered/n <= .97


def report(path):
    blocks = base.read(path)
    for mask, seed in (("switch", 381301), ("repeat", 381302)):
        print(mask)
        data, metrics = measure(path, blocks, mask)
        t, v, frame, _, choices = data
        vq, ve, bias, ind, old, costs, budget, precision = metrics
        print("truth Q", t, a.q(t), "visible Q", v, a.q(v))
        print("next wearer given outside, given wearer, difference",
              "%.8f %.8f %.8f" % (t[1]/sum(t[:2]), t[3]/sum(t[2:]), a.q(t)/(sum(t[:2])*sum(t[2:]))))
        print("gaps groups naive_bias corrected_bias", len(frame), len(choices), bias, 0)
        print("variance_Q SD_Q signal_to_SD", vq, f"{math.sqrt(vq):.5f} {abs(a.q(t))/math.sqrt(vq):.6f}")
        print("E_variances independent quartet paired reduction_pct", ind, old, ve, f"{100*float(1-ve/ind):.5f}")
        for setup, (full, expected, cap) in zip((0, 2), costs):
            print("setup full mean max max_pct", setup,
                  "%.5f %.5f %.5f %.5f" % (full, expected, cap, 100*cap/full))
        sign, interval = simulate(data, seed)
        print("passes budget precision signs both_sign_gates E_coverage", budget, precision, sign,
              precision and sign, interval)
    print("PASS independent exact calculations, table identities and draw checks")


if __name__ == "__main__":
    report(sys.argv[1])
