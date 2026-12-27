"""Exact box-and-ratio membership oracle; no data or model dependencies.

Proof: write l_i,u_i for nonnegative magnitude bounds and k=15/13.
The closed feasible set is the box intersected with all x_i <= k*x_j.
It is convex. It is nonempty exactly when max(l)*13 <= min(u)*15.
Its coordinatewise least member is a_i=max(l_i,13*max(l)/15);
its coordinatewise greatest member is b_i=min(u_i,15*min(u)/13).
Both satisfy every box and ratio constraint, so squared norm ranges
continuously over [sum(a_i**2), sum(b_i**2)]. Integer cross-products
below avoid floating-point uncertainty.

If every box has width and max(l)*13 < min(u)*15, the strict feasible
set is nonempty, open, and convex. Its closure is the closed set above
(mix any closed point with a strict point). Therefore its squared-norm
image is exactly the open interval between the same extrema. This proves
the yes/no/edge distinction, including coincident norm or ratio bounds.
"""


def classify(length, positions, radius):
    """Return yes for strict membership, no outside closure, else edge.

    Inputs are converted with int; callers must supply integral values.
    Positions must be a nonempty iterable of internal native samples.
    """
    length = int(length)
    radius = int(radius)
    positions = tuple(int(q) for q in positions)
    if length % 2 or length <= 0:
        raise ValueError('length must be positive and even')
    if not 0 <= radius <= 96:
        raise ValueError('radius must be between 0 and 96')
    if not positions or any(not 0 < q < length for q in positions):
        raise ValueError('positions must be nonempty and internal')
    lower = []
    upper = []
    for q in positions:
        distance = abs(2 * q - length)
        lower.append(max(0, 50 * (distance - 2 * radius - 1)))
        upper.append(50 * (distance + 2 * radius + 1))
    return _box_classify(lower, upper, len(positions) * (14 * length) ** 2)


def _box_classify(lower, upper, squared_norm):
    """Classify nonnegative integer boxes at a positive squared norm."""
    if any(lo > hi for lo, hi in zip(lower, upper)):
        return 'no'
    largest_lower = max(lower)
    smallest_upper = min(upper)
    if 13 * largest_lower > 15 * smallest_upper:
        return 'no'
    minimum_numerator = sum(max(15 * lo, 13 * largest_lower) ** 2
                            for lo in lower)
    maximum_numerator = sum(min(13 * hi, 15 * smallest_upper) ** 2
                            for hi in upper)
    lower_gap = 225 * squared_norm - minimum_numerator
    upper_gap = maximum_numerator - 169 * squared_norm
    if lower_gap < 0 or upper_gap < 0:
        return 'no'
    if (lower_gap > 0 and upper_gap > 0
            and 13 * largest_lower < 15 * smallest_upper
            and all(lo < hi for lo, hi in zip(lower, upper))):
        return 'yes'
    return 'edge'


if __name__ == '__main__':
    # Fabricated native-sample schedules, independent of all real records.
    cases = [
        ((7000, [4480], 0), 'yes'),
        ((7000, [2520, 4480], 0), 'yes'),
        ((7000, [3500], 96), 'no'),
        ((7000, [1, 6999], 96), 'no'),
        ((7000, [4480, 3500], 0), 'no'),
        ((7000, [4576, 2424], 96), 'yes'),
        ((7000, [4577, 2423], 96), 'no'),
    ]
    for arguments, expected in cases:
        assert classify(*arguments) == expected, (arguments, expected)
    # Explicit rational-ratio and norm boundary tests on invented boxes.
    boxes = [
        (([13, 15], [13, 15], 394), 'edge'),
        (([13, 15], [13, 15], 395), 'no'),
        (([12, 14], [14, 16], 394), 'yes'),
        (([0, 15], [13, 20], 394), 'edge'),
        (([10], [20], 100), 'edge'),
        (([10], [20], 400), 'edge'),
        (([10], [20], 225), 'yes'),
        (([10], [20], 401), 'no'),
    ]
    for arguments, expected in boxes:
        assert _box_classify(*arguments) == expected, (arguments, expected)
    print('PASS: 7 native-sample toy cases and 8 exact box boundary cases')
