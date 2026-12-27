"""Exact minimum-cost coverage for a closed interval by half-open intervals."""

from fractions import Fraction
import heapq
import random


def min_cost(intervals, end):
    """Return the minimum 0/1 cost covering [0, end], or None if impossible.

    An interval ``(left, right]`` can extend a currently covered frontier when
    ``left <= frontier < right``.  The initial interval must contain zero, so
    its left endpoint must be strictly negative (zero is excluded by ``(,]``).
    """
    end = Fraction(end)
    if end <= 0:
        raise ValueError("end must be positive")

    prepared = []
    for item in intervals:
        try:
            left, right, cost = item
        except (TypeError, ValueError):
            raise ValueError("intervals must contain (left, right, cost) triples")
        left, right = Fraction(left), Fraction(right)
        if cost not in (0, 1) or isinstance(cost, bool):
            raise ValueError("cost must be integer 0 or 1")
        if right <= left:
            continue
        prepared.append((left, right, int(cost)))

    heap = []
    distances = {}
    for left, right, cost in prepared:
        if left < 0 <= right:
            frontier = min(right, end)
            old = distances.get(frontier)
            if old is None or cost < old:
                distances[frontier] = cost
                heapq.heappush(heap, (cost, frontier))

    while heap:
        cost, frontier = heapq.heappop(heap)
        if distances.get(frontier) != cost:
            continue
        if frontier >= end:
            return cost
        for left, right, edge_cost in prepared:
            if left <= frontier < right:
                new_frontier = min(right, end)
                new_cost = cost + edge_cost
                old = distances.get(new_frontier)
                if old is None or new_cost < old:
                    distances[new_frontier] = new_cost
                    heapq.heappush(heap, (new_cost, new_frontier))
    return None


def _covered_by_subset(intervals, subset, end):
    """Exact coverage check using all interval endpoints and intervening points."""
    points = {Fraction(0), Fraction(end)}
    for index in subset:
        left, right, _ = intervals[index]
        points.add(Fraction(left))
        points.add(Fraction(right))
    ordered = sorted(p for p in points if 0 <= p <= end)
    probes = set(ordered)
    probes.update((a + b) / 2 for a, b in zip(ordered, ordered[1:]))
    for point in probes:
        if not any(
            Fraction(intervals[i][0]) < point <= Fraction(intervals[i][1])
            for i in subset
        ):
            return False
    return True


def _exhaustive(intervals, end):
    best = None
    n = len(intervals)
    for mask in range(1 << n):
        cost = sum(intervals[i][2] for i in range(n) if mask & (1 << i))
        if best is not None and cost >= best:
            continue
        subset = [i for i in range(n) if mask & (1 << i)]
        if _covered_by_subset(intervals, subset, end):
            best = cost
    return best


def _self_test():
    zero = Fraction(0)
    one = Fraction(1)
    assert min_cost([(-one, zero, 0)], one) is None
    assert min_cost([(-one, zero, 0), (-one, one, 1)], one) == 1
    assert min_cost([(-one, Fraction(1, 2), 0), (Fraction(1, 2), one, 0)], one) == 0
    assert min_cost([(-one, Fraction(1, 2), 1), (Fraction(1, 2), one, 1)], one) == 2
    assert min_cost([(-one, Fraction(1, 2), 0), (Fraction(1, 2), one, 1)], one) == 1
    assert min_cost([(-one, Fraction(1, 2), 0), (Fraction(2, 3), one, 0)], one) is None
    assert min_cost([(-one, one, 0), (zero, one, 1)], one) == 0

    rng = random.Random(20261220)
    values = [Fraction(i, 4) for i in range(-4, 5)]
    for _ in range(100):
        end = Fraction(rng.choice((1, 1, 2, 3)), 1)
        intervals = []
        for _ in range(7):
            left = rng.choice(values)
            right = rng.choice(values)
            if right <= left:
                right = left + Fraction(1, 4)
            intervals.append((left, right, rng.randrange(2)))
        assert min_cost(intervals, end) == _exhaustive(intervals, end), (
            intervals,
            end,
            min_cost(intervals, end),
            _exhaustive(intervals, end),
        )
    print("asg_verify: 100 exhaustive comparisons and boundary tests passed")


if __name__ == "__main__":
    _self_test()
