"""Bounds on changing only the training labels of the T-91 unknowns."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median, mean
import runpy
import sys


def rank(g, h):
    return (2*abs(g.p-h.p) + abs(g.previous-h.previous)
            + 20000*abs(g.activity-h.activity), h.b.row)


def minimum(h):
    return (3*h.p)//4 + 1


def clamp(g, value):
    return min(F(500000), max(F(3*g.p, 4)+1, value))


def gain(g, base, actual=None):
    half = clamp(g, (3*base + 2*g.x)/4)
    return abs(base - half) if actual is None else abs(base-actual)-abs(half-actual)


def candidates(g, pool, missing):
    original = sorted((r for r in pool[g.k] if g.b.day != r.b.day), key=lambda r: rank(g, r))
    added = [r for r in missing if g.k == r.k and g.b.day != r.b.day
             and (len(original) < 15 or rank(g, r) < rank(g, original[14]))]
    return original, added


def envelope(g, original, added):
    # With r chosen new controls in the retained 15, the other controls are
    # the original prefix of length min(original size, 15-r).
    extrema = []
    for r in range(min(15, len(added)) + 1):
        k = min(len(original), 15-r)
        if k + r < 5:
            continue
        choices = [h for h in added if len(original) == k or rank(g, h) < rank(g, original[k])]
        if len(choices) < r:
            continue
        known = [F(v.y) for v in original[:k]]
        small = sorted(minimum(h) for h in choices)[:r]
        extrema += [clamp(g, median(known + list(map(F, small)))),
                    clamp(g, median(known + [F(500000)]*r))]
    return (min(extrema), max(extrema)) if extrema else None


def check_small(g, original, added, ends):
    values = []
    for n in range(len(added)+1):
        for extra in combinations(added, n):
            nearest = sorted(original + list(extra), key=lambda r: rank(g, r))[:15]
            if len(nearest) < 5:
                continue
            for low in (True, False):
                y = [F(v.y if v.y is not None else minimum(v) if low else 500000) for v in nearest]
                values.append(clamp(g, median(y)))
    assert ((min(values), max(values)) if values else None) == ends


def upper(fixed, optional):
    assert fixed
    s = sum(fixed)
    out = [s/len(fixed)]
    for i, item in enumerate(sorted(optional, reverse=True), 1):
        s += item
        out.append(s/(len(fixed)+i))
    return max(out)


def describe(name, daily):
    v = [daily[k] for k in sorted(daily)]
    count = sum(sum(x for x, take in zip(v, mask) if take) <= 0
                for mask in product((False, True), repeat=len(v)))
    print(name, "mean ms", round(float(mean(v))/1000, 7), "sign count", count,
          "min omit ms", round(float((sum(v)-max(v))/(len(v)-1))/1000, 7))
    print("daily", [round(float(x)/1000, 6) for x in v])


def examples(a, t, pool, missing, bounds):
    forecast, sets = {}, defaultdict(list)
    for g in t:
        u = a["predict"](g, pool[g.k])
        if u is None:
            forecast[g] = g.p
            continue
        y = max(minimum(g), round(a["adjust"](g, u, g.x/g.p)))
        forecast[g] = y
        sets[g.b.day].append((g, gain(g, F(u), g.y)))
    keep = set()
    for items in sets.values():
        fixed = [v for g, v in items if g.y is not None]
        options = sorted(((v, g.b.row) for g, v in items if g.y is None), reverse=True)
        k = max(range(len(options)+1), key=lambda n:
                (sum(fixed)+sum(v for v, _ in options[:n]))/(len(fixed)+n))
        keep.update(i for v, i in options[:k])
    for label, ys in [
        ("none", {}), ("minimum", {g: minimum(g) for g in missing}),
        ("maximum", {g: 500000 for g in missing}),
        ("midpoint", {g: forecast[g] for g in missing}),
        ("fixed-best subset", {g: forecast[g] for g in missing if g.b.row in keep})]:
        byday = defaultdict(list)
        for g in t:
            assert all(minimum(h) <= y <= 500000 for h, y in ys.items())
            controls = [(rank(g, h), h.y) for h in pool[g.k] if g.b.day != h.b.day]
            controls += [(rank(g, h), y) for h, y in ys.items() if g.k == h.k and g.b.day != h.b.day]
            if len(controls) < 5:
                continue
            u = clamp(g, median([F(y) for _, y in sorted(controls)[:15]]))
            low, high = bounds[g]
            assert low <= u <= high
            if g.y is not None or g in ys:
                byday[g.b.day].append(gain(g, u, ys.get(g, g.y)))
        print("updated", label, len(ys), "added", sum(map(len, byday.values())), "scored")
        describe(label, {day:mean(v) for day,v in byday.items()})


def run(path):
    file = Path(__file__).with_name("midpoint.py")
    assert sha256(file.read_bytes()).hexdigest() == "ce479d05205f925801ce70bac2c994ec65a6a5b5d724059e760fe1206472a16d"
    a = runpy.run_path(str(file))
    t, pool = a["opportunities"](list(a["read_calls"](path)))
    missing = [g for g in t if g.y is None]
    assert len(t) == 192 and len(missing) == 48
    fixed, optional, bounds = defaultdict(list), defaultdict(list), {}
    counts = Counter()
    for g in t:
        old, extra = candidates(g, pool, missing)
        ends = bounds[g] = envelope(g, old, extra)
        if len(extra) <= 8:
            check_small(g, old, extra, ends)
            counts["enumerated"] += 1
        u = a["predict"](g, pool[g.k])
        if ends is None:
            assert u is None
            counts["never scorable"] += 1
            continue
        if u is None:
            counts["newly possible"] += 1
        else:
            assert ends[0] <= u <= ends[1]
        obligatory = u is not None and g.y is not None
        counts["mandatory" if obligatory else "optional"] += 1
        if ends[0] != ends[1]:
            counts["vary mandatory" if obligatory else "vary optional"] += 1
        # The adjusted forecast is a contraction. For an observed outcome
        # advantage rises away from it on either side. For an unknown outcome
        # the signed correction decreases with the base. Both maxima occur at an endpoint.
        destination = fixed if obligatory else optional
        destination[g.b.day].append(max(gain(g, h, g.y) for h in ends))
    print("inventory", dict(counts))
    daily = {d:upper(fixed[d], optional[d]) for d in sorted(fixed)}
    print("order", list(daily))
    describe("relaxation", daily)
    examples(a, t, pool, missing, bounds)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
