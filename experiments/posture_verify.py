"""Exact piecewise-linear verification of strict posture-transfer inequalities."""

from fractions import Fraction


def verify(groups):
    """Return intervals where all T > 0, then where all T > 0 and G > 0.

    Each group is a nonempty selection of (weight, D, Y) Fraction triples
    with weights summing to one. Intervals have Fraction endpoints; None is
    positive infinity. The domain is h > 0, and interval endpoints are open.
    """
    groups = [list(group) for group in groups]
    for group in groups:
        if not group or any(len(row) != 3 or any(not isinstance(x, Fraction) for x in row) for row in group):
            raise ValueError("Each selection must contain Fraction triples")
        if sum((row[0] for row in group), Fraction(0)) != 1:
            raise ValueError("Weights must sum to one")

    def values(h):
        result = []
        for group in groups:
            g = sum((w * (abs(d) - abs(d - h)) for w, d, _ in group), Fraction(0))
            y = sum((w * (abs(y) - abs(y - h)) for w, _, y in group), Fraction(0))
            result.append((g - y, g))
        return result

    knots = sorted({Fraction(0)} | {x for group in groups for _, d, y in group for x in (d, y) if x > 0})
    # On each segment every expression is affine. Add all interior zeros.
    cuts = set(knots)
    for left, right in zip(knots, knots[1:]):
        lv, rv = values(left), values(right)
        for pair_left, pair_right in zip(lv, rv):
            for a, b in zip(pair_left, pair_right):
                if a * b < 0:
                    cuts.add(left + (right - left) * (-a) / (b - a))
    # All absolute-value terms have the same slope beyond the last knot,
    # but compute tail roots directly rather than relying on cancellation.
    last = knots[-1]
    lv, rv = values(last), values(last + 1)
    for pair_left, pair_right in zip(lv, rv):
        for a, b in zip(pair_left, pair_right):
            slope = b - a
            if slope and -a / slope > 0:
                cuts.add(last - a / slope)
    cuts = sorted(cuts)

    def intervals(require_g):
        def meets(h):
            return all(t > 0 and (not require_g or g > 0) for t, g in values(h))

        pieces = []
        for i, left in enumerate(cuts):
            right = cuts[i + 1] if i + 1 < len(cuts) else None
            sample = (left + right) / 2 if right is not None else left + 1
            if not meets(sample):
                continue
            if pieces and pieces[-1][1] == left and meets(left):
                pieces[-1] = (pieces[-1][0], right)
            else:
                pieces.append((left, right))
        return tuple(pieces)

    return intervals(False), intervals(True)


def selfcheck():
    F = Fraction
    def group(d, y):
        return [(F(1), F(d), F(y))]
    assert verify([group(2, 1)]) == (((F(1), None),), ((F(1), F(4)),))
    assert verify([group(1, 2)]) == ((), ())
    assert verify([group(2, 1), group(1, 2)]) == ((), ())
    assert verify([]) == (((F(0), None),), ((F(0), None),))
    assert verify([group(1, 1)]) == ((), ())
    # Opposite slopes form a zero-valued point between positive segments.
    hole = [(F(1, 4), F(d), F(y)) for d, y in [(2, 1), (3, 4), (5, 4), (6, 7)]]
    assert verify([hole])[0] == ((F(1), F(4)), (F(4), F(7)))
    print("selfcheck passed")


if __name__ == "__main__":
    selfcheck()
