"""Exact feasibility check for a shared affine clock-rate model."""

from fractions import Fraction
from heapq import heappop, heappush


def check(points, edges, err, ppm, limit):
    """Return whether all lag intervals admit edgewise-compatible lags."""
    limit = Fraction(limit)
    adjacency = {v: [] for v in points}
    for i, j in edges:
        adjacency[i].append(j)
        adjacency[j].append(i)

    low = Fraction(1) - Fraction(ppm, 10**6)
    high = Fraction(1) + Fraction(ppm, 10**6)
    rate = (low + high) / 2

    while True:
        # The least upper envelope is the shortest-path distance from any
        # vertex's interval upper bound. Retain its originating vertex and
        # path length to recover an exact affine separating inequality.
        upper = {}
        origin = {}
        hops = {}
        heap = []
        for v, (x, y) in points.items():
            value = y - rate * x + err * (1 + rate)
            upper[v], origin[v], hops[v] = value, v, 0
            heappush(heap, (value, v))

        while heap:
            value, v = heappop(heap)
            if value != upper[v]:
                continue
            candidate = value + limit
            for w in adjacency[v]:
                if candidate < upper[w]:
                    upper[w] = candidate
                    origin[w] = origin[v]
                    hops[w] = hops[v] + 1
                    heappush(heap, (candidate, w))

        violation = None
        for v, (x, y) in points.items():
            lower = y - rate * x - err * (1 + rate)
            if lower > upper[v]:
                violation = v
                break
        if violation is None:
            return True

        v = violation
        o = origin[v]
        x, y = points[v]
        xo, yo = points[o]
        # Necessary condition: a + b * rate <= 0.
        a = y - yo - 2 * err - hops[v] * limit
        b = xo - x - 2 * err
        if b == 0:
            return False
        boundary = -a / b
        if b > 0:
            high = min(high, boundary)
            rate = high
        else:
            low = max(low, boundary)
            rate = low
        if low > high:
            return False
