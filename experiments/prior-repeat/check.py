"""Exact interval checker for a weighted absolute-loss contrast."""

from fractions import Fraction


def _q(value):
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        return Fraction(value)
    return Fraction(value)


def _loss(row, u, gate):
    residual, delta, weight, _current, _prior = row
    residual, delta, weight = map(_q, (residual, delta, weight))
    return weight * abs(residual - u * delta * gate)


def intervals(rows):
    """Return maximal portions of (0, 1] where current beats all controls.

    Each result is ``(lo, hi, right_included)``; the left endpoint is open,
    and the right endpoint is included only when the strict comparison holds.
    """
    data = [tuple(_q(x) if i != 3 and i != 4 else x
                  for i, x in enumerate(row)) for row in rows]
    if any(row[2] <= 0 for row in data):
        raise ValueError("weights must be positive")

    # A loss can change slope only at residual / delta for a gate of one.
    points = {Fraction(0), Fraction(1)}
    for residual, delta, _weight, _current, _prior in data:
        if delta:
            x = residual / delta
            if 0 < x < 1:
                points.add(x)
    points = sorted(points)

    def _total(u, which):
        if which == "current":
            return sum((_loss(row, u, row[3]) for row in data), Fraction(0))
        if which == "prior":
            return sum((_loss(row, u, row[4]) for row in data), Fraction(0))
        return sum((_loss(row, u, int(which)) for row in data), Fraction(0))

    # Within a knot cell every absolute value has fixed sign, hence each
    # current-minus-control difference is affine.  Add its interior root(s)
    # before doing the final midpoint classification.
    extra = set()
    for lo, hi in zip(points, points[1:]):
        mid = (lo + hi) / 2
        mid2 = (mid + hi) / 2
        for control in ("prior", 0, 1):
            y1 = _total(mid, "current") - _total(mid, control)
            y2 = _total(mid2, "current") - _total(mid2, control)
            slope = (y2 - y1) / (mid2 - mid)
            if slope:
                root = mid - y1 / slope
                if lo < root < hi:
                    extra.add(root)
    points = sorted(set(points) | extra)

    def good(u):
        current = _total(u, "current")
        prior = _total(u, "prior")
        zero = _total(u, 0)
        one = _total(u, 1)
        return current < prior and current < zero and current < one

    pieces = []
    for lo, hi in zip(points, points[1:]):
        if good((lo + hi) / 2):
            pieces.append([lo, hi, False])
    if good(Fraction(1)):
        if pieces and pieces[-1][1] == 1:
            pieces[-1][2] = True

    # Add good internal breakpoints to the adjacent piece when possible.
    for x in points[1:-1]:
        if not good(x):
            continue
        left = next((p for p in pieces if p[1] == x and p[0] < x), None)
        right = next((p for p in pieces if p[0] == x and p[1] > x), None)
        if left is not None:
            left[2] = True
        elif right is not None:
            # The public representation has open left endpoints; retain the
            # point as a degenerate marker only if it is genuinely isolated.
            right[0] = x
    # Merge adjoining open-cell pieces; an internal endpoint is included only
    # when it passed the strict test, so the union remains exact.
    out = []
    for p in sorted(pieces, key=lambda z: (z[0], z[1])):
        if p[0] == p[1] and p[2]:
            continue
        if out and out[-1][1] == p[0] and out[-1][2] and p[0] != 1:
            out[-1][1], out[-1][2] = p[1], p[2]
        else:
            out.append(p)
    return [(lo, hi, right) for lo, hi, right in out if lo < hi]


def _tests():
    assert intervals([]) == []
    # Exact tie against every control: strict improvement is impossible.
    assert intervals([(1, 0, 1, 0, 0)]) == []
    # Current gate equal to a control gives no strict improvement.
    assert intervals([(1, 2, 1, 1, 1)]) == []
    # A nonzero-slope interior window and an included endpoint at one.
    assert intervals([(1, 1, 1, 1, 0), (0, 1, 1, 0, 1)]) == [(Fraction(0), Fraction(1), True)]
    # A crossing at an interior breakpoint can close the interval strictly.
    assert intervals([(1, 2, 1, 1, 0), (1, 1, 1, 0, 1)]) == []
    assert intervals([(Fraction(1, 5), 1, 1, 1, 0),
                      (0, 1, 1, 0, 1)]) == [(Fraction(0), Fraction(2, 5), False)]


if __name__ == "__main__":
    _tests()
    print("fl257_verify: tests passed")
