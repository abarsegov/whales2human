"""Independent finite-breakpoint checker for clipped isotonic absolute loss."""

from math import isfinite


def minimum(rows, anchored=False):
    """Return minimum total absolute error over nondecreasing real f."""
    rows = list(rows)
    groups = {}
    points = {0.0}
    for x, direction, base, y in rows:
        if not (isfinite(x) and x > 0 and direction in (-1, 0, 1)
                and isfinite(base) and isfinite(y) and y >= 0):
            raise ValueError("invalid row")
        groups.setdefault(x, []).append((direction, base, y))
        if direction:
            points.add(-base / direction)
            points.add((y - base) / direction)
    # Each pooled block has piecewise-linear loss; some optimum occurs at a
    # breakpoint or at the anchor. Extreme flat rays can also be represented.
    values = sorted(points)
    previous = None
    for x, group in sorted(groups.items()):
        current = []
        for value in values:
            if anchored and ((x < 1 and value > 0) or
                             (x == 1 and value != 0) or
                             (x > 1 and value < 0)):
                current.append(float("inf"))
                continue
            loss = sum(abs(max(0.0, base + direction * value) - y)
                       for direction, base, y in group)
            if previous is None:
                current.append(loss)
            else:
                # Enumerate every compatible predecessor independently.
                current.append(loss + min(cost for old, cost in zip(values, previous)
                                          if old <= value))
        previous = current
    return min(previous) if previous is not None else 0.0


def _test():
    def check(rows, anchored, expected):
        actual = minimum(rows, anchored)
        assert abs(actual - expected) < 1e-8, (actual, expected)

    check([], True, 0)
    check([(2, 1, 0, 3), (2, 1, 0, 5)], False, 2)  # Tie.
    check([(1, 1, 0, 3)], True, 3)  # Anchor at an observed x.
    check([(0.5, 1, 0, 2), (2, -1, 0, 2)], True, 4)
    check([(1, 1, -3, 0), (1, -1, -3, 0)], False, 0)  # Clipping.
    check([(2, 0, 2, 5)], True, 3)
    check([(0.2, 1, 3, 1), (0.5, -1, 1, 2),
           (1, 1, 2, 2), (3, -1, 3, 1), (3, 1, 0, 2)], True, 0)
    check([(1, 1, 0, 4), (2, 1, 0, 1)], False, 3)
    print("fl250_check: all tests passed")


if __name__ == "__main__":
    _test()
