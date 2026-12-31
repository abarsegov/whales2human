"""FL242. A finite certificate over all nonnegative intercept pseudo-counts."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from heapq import heappop, heappush
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def make_rows(sessions):
    size = Counter()
    for (d, _), seq in sessions.items():
        size[d] += len(seq)
    for d in sorted(size):
        train = [seq for (e, _), seq in sessions.items() if e != d]
        coef = score.fit(train)
        cold = [mean(score.residual(c, b) for seq in train for c in seq) for b in coef]
        wt = Q(1, len(size)*size[d])
        for (e, _), seq in sessions.items():
            if e != d:
                continue
            prev = [[], []]
            for m, c in enumerate(seq):
                assert all(earlier.t.end < c.t.t for earlier in seq[:m])
                r = [score.residual(c, b) for b in coef]
                h = [mean(a) if a else z for a, z in zip(prev, cold)]
                yield d, m, wt, r, h, cold
                for a, b in zip(prev, r):
                    a.append(b)


def mul(x, y):
    a, b = x
    u, v = y
    return a*u, a*v+b*u, b*v


def aggregate(rows):
    blocks = defaultdict(lambda: [[Q(0)]*3 for _ in range(3)])
    for d, m, w, r, h, c in rows:
        # Each error is affine in z=k/(k+m).
        base, full = [(x-y, y-b) for x, y, b in zip(r, h, c)]
        step = tuple(i-j for i, j in zip(base, full))
        for dest, poly, scale in zip(blocks[m], (mul(base, base), mul(base, step),
                                                  mul(step, step)), (1, 2, 1)):
            for i, v in enumerate(poly):
                dest[i] += w*v*scale
    return blocks


def argument(t, m):
    # t = k/(1+k). Cold rows use the training intercept on the entire interval.
    return t/(t+m*(1-t)) if m else Q(1)


def poly(coeff, x):
    a, b, c = coeff
    return a+x*(b+x*c)


def at(blocks, t):
    out = [Q(0)]*3
    for m, group in blocks.items():
        z = argument(t, m)
        for j, c in enumerate(group):
            out[j] += poly(c, z)
    return out


def optimum(b, l, q):
    assert b > 0 and q >= 0
    if l <= 0:
        return Q(0), Q(0)
    a = min(Q(1), l/(2*q)) if q else Q(1)
    return a*(l-a*q)/b, a


def upper(blocks, left, right):
    # Exact Bernstein control values on each transformed interval, then
    # outward rounding to a common denominator to limit integer growth.
    denom = 10**14
    sums = [0, 0, 0]
    for m, group in blocks.items():
        x, y = argument(left, m), argument(right, m)
        for j, c in enumerate(group):
            a, b, q = c
            middle = a+b*(x+y)/2+q*x*y
            coeff = (poly(c, x), middle, poly(c, y))
            if j == 1:
                sums[j] -= (-max(coeff)*denom)//1
            else:
                sums[j] += (min(coeff)*denom)//1
    b, l, q = (Q(z, denom) for z in sums)
    if b <= 0:
        return Q(1)
    return min(Q(1), optimum(b, l, max(q, Q(0)))[0])


def direct(rows, t, a):
    bydate = defaultdict(list)
    for d, m, w, r, h, c in rows:
        errors = []
        for y, v, z in zip(r, h, c):
            if not m or t == 1:
                intercept = z
            else:
                k = t/(1-t)
                intercept = (m*v+k*z)/(m+k)
            errors.append(y-intercept)
        b, f = errors
        bydate[d].append((b*b, ((1-a)*b+a*f)**2))
    return {d: tuple(map(mean, zip(*v))) for d, v in bydate.items()}


def check(rows, blocks, t, a):
    raw = direct(rows, t, a)
    x, y = map(mean, zip(*raw.values()))
    b, l, q = at(blocks, t)
    assert b == x and x-y == a*(l-a*q)
    return x, y


def kstr(t):
    return "infinity" if t == 1 else "%.9g" % (t/(1-t))


def search(blocks):
    def trial(t):
        value, a = optimum(*at(blocks, t))
        return value, t, a
    best = max(trial(t) for t in (Q(0), Q(1, 2), Q(10, 11), Q(1)))
    heap = [(-upper(blocks, Q(0), Q(1)), Q(0), Q(1))]
    while -heap[0][0]-best[0] > Q(1, 10000):
        if len(heap) >= 4096:
            raise RuntimeError("budget reached")
        neg, x, y = heappop(heap)
        z = (x+y)/2
        candidate = trial(z)
        assert candidate[0] <= -neg
        best = max(best, candidate)
        for u, v in ((x, z), (z, y)):
            heappush(heap, (-upper(blocks, u, v), u, v))
    assert sum(r-l for _, l, r in heap) == 1
    return best, -heap[0][0], len(heap)


def main(path):
    rows = list(make_rows(score.roster(path)))
    assert len(rows) == 246
    data = aggregate(rows)
    for t in (Q(0), Q(1, 2), Q(10, 11), Q(1)):
        b, f = check(rows, data, t, Q(1))
        check(rows, data, t, Q(1, 3))
        if not t:
            assert abs(b-f+.02237623) < 5.1e-9
        print("k", kstr(t), "own full gain best_fraction best_a",
              score.fmt([b, f, b-f, *optimum(*at(data, t))]))
    (low, t, a), high, count = search(data)
    assert low <= high <= low+Q(1, 10000)
    x, y = check(rows, data, t, a)
    assert (x-y)/x == low
    print("cells", count, "fraction bounds", score.fmt([low, high]))
    print("witness k", kstr(t), "a own mixed", score.fmt([a, x, y]))
    if high < Q(1, 100):
        print("one percent impossible in the specified family")
    elif low >= Q(1, 100):
        days = direct(rows, t, a)
        ratios = []
        for d in days:
            b, f = map(mean, zip(*(v for day, v in days.items() if day != d)))
            ratios.append((b-f)/b)
        print("date omission fraction range", score.fmt([min(ratios), max(ratios)]))
    else:
        print("unresolved at one percent")


if __name__ == "__main__":
    main(sys.argv[1])
