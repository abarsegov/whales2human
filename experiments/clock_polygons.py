"""Exact sign-pattern enumeration by incremental convex polygon clipping."""

from fractions import Fraction


def _clip(poly, a, b, c):
    """Intersect a (possibly degenerate) convex polygon with a*x+b*y >= c."""
    if not poly:
        return ()
    out = []
    previous = poly[-1]
    prev_value = a * previous[0] + b * previous[1] - c
    for current in poly:
        value = a * current[0] + b * current[1] - c
        if (prev_value < 0 < value) or (value < 0 < prev_value):
            t = prev_value / (prev_value - value)
            out.append((previous[0] + t * (current[0] - previous[0]),
                        previous[1] + t * (current[1] - previous[1])))
        if value >= 0:
            out.append(current)
        previous, prev_value = current, value
    cleaned = []
    for point in out:
        if not cleaned or point != cleaned[-1]:
            cleaned.append(point)
    if len(cleaned) > 1 and cleaned[0] == cleaned[-1]:
        cleaned.pop()
    return tuple(cleaned)


def patterns(lines, bound=1000):
    """Return all >= sign patterns on the closed square, with exact arithmetic.

    Each cell is represented by its closed convex hull. For its strict (<)
    constraints, each must be strict at at least one hull vertex. Convexity
    then guarantees a single point satisfying all strict constraints at once.
    """
    if bound < 0:
        raise ValueError("bound must be nonnegative")
    q = Fraction(bound)
    square = ((-q, -q), (q, -q), (q, q), (-q, q))
    cells = [((), square, ())]
    for a, b, c in lines:
        next_cells = []
        for signs, poly, strict in cells:
            for truth in (False, True):
                clipped = _clip(poly, a if truth else -a,
                                b if truth else -b, c if truth else -c)
                if not clipped:
                    continue
                required = strict if truth else strict + ((a, b, c),)
                if all(any(x * aa + y * bb < cc for x, y in clipped)
                       for aa, bb, cc in required):
                    next_cells.append((signs + (truth,), clipped, required))
        cells = next_cells
    return {signs for signs, _, _ in cells}


if __name__ == "__main__":
    assert patterns([]) == {()}
    assert patterns([(1, 0, 0)], 1) == {(False,), (True,)}
    assert patterns([(1, 0, 1), (0, 1, 1)], 1) == {
        (False, False), (False, True), (True, False), (True, True)}
    assert patterns([(1, 0, 0), (1, 0, 0)], 1) == {
        (False, False), (True, True)}
    assert patterns([(1, 0, 0), (0, 1, 0), (1, 1, 0)], 0) == {
        (True, True, True)}
    assert patterns([(1, 0, 1), (1, 1, 2)], 1) == {
        (False, False), (True, False), (True, True)}
    assert patterns([(1, 0, 2), (0, 1, -2)], 1) == {(False, True)}
