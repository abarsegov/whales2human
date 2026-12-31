"""FL227. Bound the forecast gain after every held-block training refit."""

from collections import defaultdict
from fractions import Fraction as F
from heapq import heappop, heappush
from itertools import product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import rebuild, weights, fit


def mean_coeff(rows, indices):
    subset = [rows[j] for j in indices]
    return {j: F(1, w) for j, w in zip(indices, weights(subset))}


def training(rows, i):
    r = rows[i]
    outer = [j for j, s in enumerate(rows) if s["block"] != r["block"]]
    same = [j for j in outer if rows[j]["stratum"] == r["stratum"]]
    n = len({rows[j]["block"] for j in same})
    pool, local = mean_coeff(rows, outer), mean_coeff(rows, same)
    coeff = {j: (2*pool[j]+n*local.get(j, 0))/(n+2) for j in outer}
    assert sum(coeff.values()) == 1
    return coeff


class Model:
    def __init__(self, rows):
        self.rows = rows
        self.miss = [i for i, r in enumerate(rows) if r["y"] is None]
        idx = {i: j for j, i in enumerate(self.miss)}
        self.observed = [int(2*r["y"]) if r["y"] is not None else 0 for r in rows]
        pieces = []
        denoms = [20]
        for i, r in enumerate(rows):
            coef = training(rows, i)
            fixed = sum((v*self.observed[j]/2 for j, v in coef.items()), F())
            terms = [(idx[j], v/2) for j, v in coef.items() if j in idx]
            d, e = F(r["recent"])/5, F(r["stale"])/5
            denoms.extend(x.denominator for x in [fixed, d, e, *(v for _, v in terms)])
            pieces.append((fixed, terms, d, e))
        D = self.scale = lcm(*denoms)
        self.lo, self.hi = D//20, D-D//20
        divisors = weights(rows)
        W = lcm(*divisors)
        self.den = D*D*W
        self.model = []
        for i, (a, terms, d, e) in enumerate(pieces):
            self.model.append((int(a*D), [(j, int(v*D)) for j, v in terms],
                               int(d*D), int(e*D), W//divisors[i], idx.get(i)))
        self.star = tuple(2*int(rows[j]["recent"] >= 0) for j in self.miss)

    def clip(self, z):
        return max(self.lo, min(self.hi, z))

    def value(self, guesses, check=False):
        own = stale = 0
        D = self.scale
        if check:
            sample = [r.copy() for r in self.rows]
            for i, y in zip(self.miss, guesses):
                sample[i]["y"] = y/2
            fit(sample)
        for i, (a, terms, d, e, w, j) in enumerate(self.model):
            y = (self.observed[i] if j is None else guesses[j])*(D//2)
            p = self.clip(a+sum(v*guesses[k] for k, v in terms))
            b, c = self.clip(p+d), self.clip(p+e)
            own += w*((p-y)**2-(b-y)**2)
            stale += w*((c-y)**2-(b-y)**2)
            if check:
                assert max(abs(g/D-h) for g, h in zip((p, b, c), sample[i]["p"])) < 2e-14
        return own, stale

    def upper(self, box):
        # box[j] stores twice a heading outcome, or -1 for unassigned.
        # All objective numerators are doubled to interpolate the two labels.
        D = self.scale
        bias, slope, priority = 0, [0]*len(box), [0]*len(box)
        for i, (a, terms, d, _, w, j) in enumerate(self.model):
            x = a+sum(v*box[k] for k, v in terms if box[k] >= 0)
            free = [(k, v) for k, v in terms if box[k] < 0]
            z = x+2*sum(v for _, v in free)
            y = self.observed[i] if j is None else box[j]
            cuts = {x, z}
            cuts.update(h for h in (self.lo, self.hi, self.lo-d, self.hi-d) if x < h < z)
            # At a fixed course the reward on each piece is affine or convex.
            # Values at the cut points therefore bound gain minus any slope.
            data = []
            for t in cuts:
                p = self.clip(t)
                q = self.clip(p+d)
                data.append((t, p*p-q*q, (q-p)*D))
            # Test slopes at zero, in the unclipped middle, and across the box.
            choices = {0, -2*d}
            if x < z:
                ends = {t: b+c*(1 if y < 0 else y) for t, b, c in data}
                choices.add((ends[z]-ends[x])//(z-x))
            def envelope(m):
                # Interpolate upper bounds at labels 0 and 1 for an unknown y.
                # The true gain at each training mean is affine in the label.
                if y < 0:
                    u = max(b-m*t for t, b, c in data)
                    v = max(b+2*c-m*t for t, b, c in data)
                else:
                    u = v = max(b+y*c-m*t for t, b, c in data)
                return u+v+m*(x+z), m, u, v
            mid, m, u, v = min(envelope(h) for h in choices)
            bias += 2*w*(u+m*x)
            if y < 0:
                slope[j] += w*(v-u)
            for k, a1 in free:
                slope[k] += 2*w*m*a1
            # Split on a coordinate that moves the least well bounded rows.
            if free:
                slack = mid-2*min(b+c*(1 if y < 0 else y)-m*t for t, b, c in data)-m*(x+z)
                for k, a1 in free:
                    priority[k] += w*slack*2*a1//(z-x)
                if y < 0:
                    priority[j] += w*slack
        pick = tuple(x if x >= 0 else 2*int(s > 0) for x, s in zip(box, slope))
        bound = (bias+sum(s*v for s, v in zip(slope, pick)))//2
        candidates = [k for k, x in enumerate(box) if x < 0]
        pivot = max(candidates, key=priority.__getitem__, default=None)
        return bound, pick, pivot


def optimize(model, cap):
    todo = []
    best, cert = model.value(model.star)[0], model.star

    def consider(box):
        nonlocal best, cert
        bound, witness, j = model.upper(box)
        actual = model.value(witness)[0]
        assert actual <= bound
        if j is None:
            assert actual == bound
        if actual > best:
            best, cert = actual, witness
        if bound > best:
            heappush(todo, (-bound, box, j))

    consider((-1,)*len(cert))
    root = max(best, -todo[0][0] if todo else best)
    used = 0
    while todo and -todo[0][0] > best and used < cap:
        _, box, j = heappop(todo)
        for v in range(3):
            consider(box[:j]+(v,)+box[j+1:])
        used += 1
    bound = max(best, -todo[0][0] if todo else best)
    return root, best, bound, cert, used


def test():
    # Strong clipping in one of two end blocks, opposite control directions.
    toy = [dict(y=y, key=(i, i), block=i//2, stratum=i % 2,
                recent=(1 if i % 3 else -1), stale=-0.25)
           for i, y in enumerate([0., None, None, 0., 0., None, None, 1.])]
    m = Model(toy)
    n = len(m.miss)
    truth = {z: m.value(z, True)[0] for z in product(range(3), repeat=n)}
    for box in product(range(-1, 3), repeat=n):
        upper, _, _ = m.upper(box)
        assert max(score for z, score in truth.items()
                   if all(k < 0 or k == x for k, x in zip(box, z))) <= upper
    _, best, upper, _, _ = optimize(m, 200)
    assert upper == best == max(truth.values())


def report(rows):
    m = Model(rows)
    print("issues", len(rows), "unknown", len(m.miss))
    for kind, choices in [("agree", m.star), ("disagree", tuple(2-x for x in m.star)),
                          ("ties", (1,)*len(m.star))]:
        a, b = m.value(choices, True)
        print(kind, "own stale", f"{a/m.den:+.9f}", f"{b/m.den:+.9f}")
    root, best, bound, cert, used = optimize(m, 5000)
    exact, stale = m.value(cert, True)
    assert exact == best <= bound <= root
    print("root upper, splits, exact", f"{root/m.den:+.9f}", used, best == bound)
    print("best lower upper stale-at-witness",
          *(f"{x/m.den:+.9f}" for x in (best, bound, stale)))
    print("agreeing with recent, ties", sum(u == v for u, v in zip(cert, m.star)), cert.count(1))
    print("own sign blocked", bound < 0, "0.01 blocked", 100*bound < m.den)


def main():
    test()
    rows = rebuild(False)
    report(rows)
    report([r for r in rows if r["reason"] != "speed"])
    print("small boxes, exhaustive optimum, direct held-block refits checked")


if __name__ == "__main__":
    main()
