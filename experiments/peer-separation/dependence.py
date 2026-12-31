"""FL217. Arbitrary dependence versus independent likelihood-ratio power."""

from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import exp, fsum, log, prod
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry
import information as info


def dependence(items, side, goal=.02):
    # Walk a common uniform rank from the best to the worst gain.
    initial = []
    jumps = defaultdict(list)
    profiles = []
    for dist in items:
        masses = defaultdict(F)
        for row in dist:
            masses[row[2]] += row[side]
        cdf = [F(0)]
        integrals = [0.]
        ordered = sorted(masses, reverse=True)
        initial.append(ordered[0])
        for i, x in enumerate(ordered):
            if i:
                jumps[cdf[-1]].append(x-ordered[i-1])
            cdf.append(cdf[-1]+masses[x])
            integrals.append(integrals[-1]+x*masses[x])
        assert cdf[-1] == 1
        profiles.append((cdf, integrals, ordered))
    jumps[F(1)].append(0.)
    slope = fsum(initial)-goal
    integral = 0.
    previous = hit = F(0)
    bound = 0.
    for end in sorted(jumps):
        if slope >= 0:
            hit = end
        after = integral+float(end-previous)*slope
        if after >= 0:
            bound = float(end)
        elif integral > 0:
            bound = float(previous)+integral/(-slope)
        integral, previous = after, end
        slope += fsum(jumps[end])
    assert abs(integral-(fsum(r[1][-1] for r in profiles)-goal)) < 1e-10

    def upper(a):
        pieces = []
        for cdf, sums, ordered in profiles:
            i = bisect_left(cdf, a)-1
            pieces.append(sums[i]+(a-float(cdf[i]))*ordered[i])
        return fsum(pieces)-goal*a

    lo, hi = 0., 1.
    for _ in range(55):
        mid = (lo+hi)/2
        if upper(mid) >= 0:
            lo = mid
        else:
            hi = mid
    assert abs(lo-bound) < 1e-9 and float(hit) <= bound+1e-10
    return hit, bound


def rejection(atoms, size=.05):
    budget, power = size, 0.
    for _, p, q in sorted(atoms, reverse=True):
        if budget <= 0:
            break
        if q > 0:
            portion = min(1., budget/q)
            power += portion*p
            budget -= portion*q
    assert abs(budget) < 1e-11
    return power


def likelihood(items, step=.0002):
    p = np.ones(1)
    q = np.ones(1)
    offset = 0
    forward = reverse = 0.
    for dist in items:
        increments = defaultdict(lambda: [0., 0.])
        for a, b, _ in dist:
            ratio = log(a/b)
            forward += a*ratio
            reverse -= b*ratio
            tick = round(ratio/step)
            assert abs(tick*step-ratio) <= step/2+1e-13
            increments[tick][0] += float(a)
            increments[tick][1] += float(b)
        base = min(increments)
        offset += base
        out_p = np.zeros(len(p)+max(increments)-base)
        out_q = np.zeros_like(out_p)
        for j, (pa, qa) in increments.items():
            section = slice(j-base, j-base+len(p))
            out_p[section] += pa*p
            out_q[section] += qa*q
        p, q = out_p, out_q
    assert abs(p.sum()-1) < 1e-10 and abs(q.sum()-1) < 1e-10
    mask = q > 0
    assert p[~mask].sum() < 1e-14
    ticks = (np.arange(len(p))+offset)*step
    eps = len(items)*(step/2+1e-12)
    assert abs(float(np.dot(p, ticks))-forward) <= eps
    assert abs(float(np.dot(q, ticks))+reverse) <= eps
    got = rejection(zip(ticks[mask], p[mask], q[mask]))
    kl = info.ceiling(forward, reverse)
    assert got <= kl+1e-11
    return got, min(1., exp(2*eps)*got, kl), kl


def examples():
    a = [(F(1, 4), F(1, 8), .015), (F(3, 4), F(7, 8), 0.)]
    hit, ceiling = dependence([a, a], 0)
    assert hit == F(1, 4) and abs(ceiling-.375) < 1e-10
    b = [(F(1, 3), F(3, 8), -.05), (F(2, 3), F(5, 8), .05)]
    for step in [.0002, .5]:
        for factors in [[a], [a, a], [a, b], [a, b, b, a]]:
            atoms = []
            for sequence in product(*factors):
                p = prod(r[0] for r in sequence)
                q = prod(r[1] for r in sequence)
                atoms.append((p/q, float(p), float(q)))
            actual = rejection(atoms)
            lo, hi, _ = likelihood(factors, step)
            assert lo-1e-12 <= actual <= hi+1e-12


def main():
    examples()
    cases = geometry.load()
    for design in "ABC":
        items = [dist for c, w in zip(cases, geometry.weights(cases))
                 for dist in info.factors(c, w, design)]
        values = likelihood(items)
        print(design, "independent size .05 power bracket and KL bound",
              *(f"{x:.9f}" for x in values))
        for side, label in enumerate(["named", "common"]):
            hit, maximum = dependence(items, side)
            print(design, label, "aligned ranks and any-dependence upper",
                  f"{float(hit):.8f}", f"{maximum:.8f}")
    print("rank integration, bisection, small exact tests and grid checks passed")


if __name__ == "__main__":
    main()
