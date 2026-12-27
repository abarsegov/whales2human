"""Exact independent checks for a common slope and per-day offsets."""
from fractions import Fraction


def cover(day, b, eps):
    """Largest number of closed residual intervals sharing an intercept."""
    b, eps = Fraction(b), Fraction(eps)
    if eps < 0:
        raise ValueError("eps must be nonnegative")
    events = []
    for x, y in day:
        residual = Fraction(y) - b * Fraction(x)
        events.append((residual - eps, 0))
        events.append((residual + eps, 1))
    count = best = 0
    for _, kind in sorted(events):
        if kind == 0:
            count += 1
            best = max(best, count)
        else:
            count -= 1
    return best


def _intervals(day, lo, hi, eps):
    """Slope intervals for each lower residual anchor and each row."""
    result = []
    for xi, yi in day:
        anchored = []
        for xj, yj in day:
            dx = Fraction(xj) - Fraction(xi)
            dy = Fraction(yj) - Fraction(yi)
            if dx == 0:
                if 0 <= dy <= 2 * eps:
                    anchored.append((lo, hi))
                continue
            a, b = dy / dx, (dy - 2 * eps) / dx
            left, right = max(lo, min(a, b)), min(hi, max(a, b))
            if left <= right:
                anchored.append((left, right))
        result.append(anchored)
    return result


def max_band(groups, lo, hi, eps):
    """Maximum covered rows at a common slope with independent intercepts."""
    lo, hi, eps = Fraction(lo), Fraction(hi), Fraction(eps)
    if lo > hi or eps < 0:
        raise ValueError("invalid slope range or tolerance")
    if any(not day for day in groups):
        raise ValueError("days must be nonempty")
    # Each anchor's count changes only at interval endpoints. Evaluate all
    # endpoints with inclusive starts and ends; an optimum occurs at one.
    day_events = []
    slopes = {lo, hi}
    for day in groups:
        anchors = _intervals(day, lo, hi, eps)
        events = {}
        for i, intervals in enumerate(anchors):
            for left, right in intervals:
                events.setdefault(left, [[], []])[0].append(i)
                events.setdefault(right, [[], []])[1].append(i)
                slopes.add(left)
                slopes.add(right)
        day_events.append((len(anchors), events))
    # Maintain the count of each anchor and a histogram of those counts.
    # Updates at a slope are staged globally: starts, evaluate, then ends.
    states = []
    for size, events in day_events:
        states.append(([0] * size, [size] + [0] * size, events))
    answer = 0
    for slope in sorted(slopes):
        for counts, hist, events in states:
            for i in events.get(slope, ((), ()))[0]:
                count = counts[i]
                hist[count] -= 1
                counts[i] += 1
                hist[count + 1] += 1
        total = sum(next(i for i in range(len(hist) - 1, -1, -1)
                         if hist[i]) for _, hist, _ in states)
        answer = max(answer, total)
        for counts, hist, events in states:
            for i in events.get(slope, ((), ()))[1]:
                count = counts[i]
                hist[count] -= 1
                counts[i] -= 1
                hist[count - 1] += 1
    return answer


def _self_test():
    cases = [
        ([[(0, 0), (1, 2), (2, 4)]], -2, 3, 0),
        ([[(0, 0), (0, 2), (1, 1)], [(1, 0), (2, 1)]], -1, 2, 1),
        ([[(0, 0), (0, 1), (0, 2)]], 0, 0, Fraction(1, 2)),
        ([[(0, 0), (2, 1)], [(0, 0), (1, 2)]], 0, 3, 0),
    ]
    assert cover([(0, 0), (0, 2)], 0, 1) == 2  # exact contact
    assert cover([(0, 0), (0, 1)], 4, 0) == 1
    for groups, lo, hi, eps in cases:
        lo, hi, eps = Fraction(lo), Fraction(hi), Fraction(eps)
        points = {lo, hi}
        # Derive direct residual-pair contact slopes independently of anchors.
        for day in groups:
            for x, y in day:
                for xx, yy in day:
                    if x != xx:
                        for width in (-2 * eps, 2 * eps):
                            b = (Fraction(y) - yy - width) / (Fraction(x) - xx)
                            if lo <= b <= hi:
                                points.add(b)
        points = sorted(points)
        samples = points + [(a + b) / 2 for a, b in zip(points, points[1:])]
        expected = max(sum(cover(day, b, eps) for day in groups) for b in samples)
        assert max_band(groups, lo, hi, eps) == expected
    print("ldo_verify: exact self-tests passed")


if __name__ == "__main__":
    _self_test()
