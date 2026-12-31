"""FL216. Power bounds and numerical benchmark tails for fixed forecasts."""

from fractions import Fraction as F
from itertools import combinations
from math import ceil, comb, floor, fsum, log, prod
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry

SIZE = .05
GRID = 100000


def binary(p, q):
    return p*log(p/q)+(1-p)*log((1-p)/(1-q))


def ceiling(forward, reverse):
    def invert(budget, rev):
        lo, hi = SIZE, 1.
        for _ in range(70):
            mid = (lo+hi)/2
            if mid in (lo, hi):
                break
            cost = binary(SIZE, mid) if rev else binary(mid, SIZE)
            if cost > budget:
                hi = mid
            else:
                lo = mid
        return hi
    return min(invert(forward, False), invert(reverse, True))


def symmetric(p, k):
    sums = [F(1)]+[F(0)]*k
    for x in p:
        for i in range(k, 0, -1):
            sums[i] += x*sums[i-1]
    return sums[k]


def factors(c, weight, design):
    p, q = c["named"], c["common"]
    m, u = c["labels"], c["unseen"]
    if design in "AB":
        n = m if design == "B" else 1
        factor = [(a, b, float(weight/n)*log(a/b)) for a, b in zip(p, q)]
        return [factor]*n
    k = m-u
    assert design == "C" and comb(len(p)-1, k) <= 1000000
    a, b = symmetric(p[:-1], k), symmetric(q[:-1], k)
    result = []
    for js in combinations(range(len(p)-1), k):
        x = prod(p[j] for j in js)
        y = prod(q[j] for j in js)
        ratio = F(x, y)*(p[-1]/q[-1])**u
        result.append((x/a, y/b, float(weight/m)*log(ratio)))
    assert sum(r[0] for r in result) == sum(r[1] for r in result) == 1
    return [result]


def rounded_law(factors, side, upper):
    # Convolve sparse one-factor masses by shifted vector addition.
    probs = np.ones(1)
    first = 0
    for dist in factors:
        weights = {}
        for item in dist:
            v = item[2]
            j = ceil((v+1e-12)*GRID) if upper else floor((v-1e-12)*GRID)
            weights[j] = weights.get(j, 0.)+float(item[side])
        start = min(weights)
        out = np.zeros(len(probs)+max(weights)-start)
        for j, mass in weights.items():
            out[j-start:j-start+len(probs)] += mass*probs
        first += start
        probs = out
    assert abs(float(probs.sum())-1.) < 1e-10
    expected = float(np.dot(probs, np.arange(len(probs))+first))/GRID
    threshold = GRID//50
    return float(probs[max(0, threshold-first):].sum()), expected


def run(cases, design):
    items = [dist for c, w in zip(cases, geometry.weights(cases))
             for dist in factors(c, w, design)]
    forward = fsum(x*log(x/y) for d in items for x, y, _ in d)
    reverse = fsum(y*log(y/x) for d in items for x, y, _ in d)
    power = ceiling(forward, reverse)
    minimum = ceil(max(binary(.8, SIZE)/forward, binary(SIZE, .8)/reverse))
    assert ceiling(forward*minimum, reverse*minimum) >= .8
    assert ceiling(forward*(minimum-1), reverse*(minimum-1)) < .8
    print(design, "factors", len(items), "KL forward/reverse", f"{forward:.8f}",
          f"{reverse:.8f}", "size .05 power <=", f"{power:.8f}", "copies >=", minimum)
    for side, name in enumerate(["named", "common"]):
        mu = fsum(row[side]*row[2] for d in items for row in d)
        lower, a = rounded_law(items, side, False)
        upper, b = rounded_law(items, side, True)
        assert a-1e-12 <= mu <= b+1e-12
        assert b-a <= len(items)*(2/GRID+1e-11) and lower <= upper+1e-12
        print(design, name, "mean", f"{mu:+.9f}", "P(gain>=.02)",
              f"{lower:.9g}", f"{upper:.9g}")
        if design in "AB":
            assert abs(mu-(.00069296 if side == 0 else -.00068314)) < 1e-8


def main():
    assert abs(ceiling(binary(.6, SIZE), binary(SIZE, .6))-.6) < 1e-12
    assert abs(ceiling(0, 0)-SIZE) < 1e-7
    toy = [(F(3, 4), F(1, 4), .016), (F(1, 4), F(3, 4), -.001)]
    for up in (False, True):
        assert rounded_law([toy, toy], 0, up)[0] == .5625
    assert symmetric([F(1, 2), F(1, 3), F(1, 6)], 2) == F(11, 36)
    cases = geometry.load()
    for design in "ABC":
        run(cases, design)
    print("binary, exact set normalization, mass and first-moment checks passed")


if __name__ == "__main__":
    main()
