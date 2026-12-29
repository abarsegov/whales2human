"""Independent integer-millisecond verifier for the frozen Earlier labels rule."""


def _integer(value):
    return type(value) is int


def _events(events):
    if not isinstance(events, dict):
        raise TypeError("events must be a dict")
    for event_id, interval in events.items():
        if not _integer(event_id):
            raise TypeError("event ids must be integers")
        if not isinstance(interval, (tuple, list)) or len(interval) != 2:
            raise TypeError("intervals must contain start and end")
        start, end = interval
        if not _integer(start) or not _integer(end):
            raise TypeError("interval endpoints must be integer milliseconds")
        if start > end:
            raise ValueError("interval start exceeds end")


def _minimum_discrepancy_twice(a_interval, b_interval, guard):
    """Minimize max(|Astart-Bstart-s|, |Aend-Bend-s|) for |s|<=g.

    The unrestricted minimizer is the mean of the two discrepancies.
    All arithmetic is doubled so a half-millisecond optimum stays exact.
    """
    start_difference = a_interval[0] - b_interval[0]
    end_difference = a_interval[1] - b_interval[1]
    shift_twice = max(-2 * guard, min(2 * guard,
                                     start_difference + end_difference))
    return max(abs(2 * start_difference - shift_twice),
               abs(2 * end_difference - shift_twice))


def check(a, t, g, left, right):
    """Return recent A ids, old A ids, and possible duplicate (A id,B id) pairs.

    Inputs represent one class and one clock; the caller must check the other
    clock independently. FC1 filtering is an upstream precondition.
    """
    if not all(_integer(value) for value in (a, t, g)):
        raise TypeError("a, t, and g must be integer milliseconds")
    if g < 0:
        raise ValueError("guard must be nonnegative")
    _events(left)
    _events(right)
    recent = {key for key, (_, end) in left.items() if a < end <= a + 60000}
    old = {key for key, (_, end) in left.items()
           if a - 180000 < end <= a - 120000}
    veto = set()
    if bool(recent) != bool(old):
        for a_id in recent | old:
            for b_id, b_interval in right.items():
                if b_interval[1] <= t and _minimum_discrepancy_twice(
                        left[a_id], b_interval, g) <= 2000:
                    veto.add((a_id, b_id))
    return recent, old, veto


def self_test():
    # Exact open/closed boundaries; starts do not decide window membership.
    left = {1: (-999999, 0), 2: (-999999, 1), 3: (0, 60000),
            4: (0, 60001), 5: (-200000, -180000),
            6: (-200000, -179999), 7: (-200000, -120000),
            8: (-200000, -119999)}
    assert check(0, 1000000, 0, left, {}) == ({2, 3}, {6, 7}, set())
    assert check(0, 100, 2, {}, {}) == (set(), set(), set())
    assert check(0, 100, 2, {1: (0, 10)}, {2: (0, 101)})[2] == set()
    assert check(0, 10, 0, {1: (0, 10)}, {2: (0, 10)})[2] == {(1, 2)}
    assert check(0, 0, 0, {1: (-130000, -120000)},
                 {2: (-130000, -120000)}) == (set(), {1}, {(1, 2)})
    # Endpoints individually reachable, but not jointly under one shift.
    assert check(0, 10000, 1000, {1: (0, 100)},
                 {2: (-1500, 1600)})[2] == set()
    # Opposite endpoint errors: inclusive one-second threshold.
    assert check(0, 10000, 0, {1: (0, 100)},
                 {2: (-1000, 1100)})[2] == {(1, 2)}
    # Large common displacement succeeds only when guard permits it.
    assert check(0, 10000, 3000, {1: (0, 100)},
                 {2: (4000, 4100)})[2] == {(1, 2)}
    assert check(0, 10000, 2999, {1: (0, 100)},
                 {2: (4000, 4100)})[2] == set()
    assert check(0, 10000, 0, {1: (0, 10), 3: (0, 20)},
                 {2: (0, 10), 4: (0, 20)})[2] == {
                     (1, 2), (1, 4), (3, 2), (3, 4)}
    # Enumerate every half-ms shift for small guards, independent of minimizer.
    for guard in range(6):
        for d_start in range(-12, 13):
            for d_end in range(-12, 13):
                ai = (0, 100)
                bi = (-d_start, 100 - d_end)
                brute = min(max(abs(2 * d_start - shift),
                                abs(2 * d_end - shift))
                            for shift in range(-2 * guard, 2 * guard + 1))
                assert _minimum_discrepancy_twice(ai, bi, guard) == brute
    # Brute checks around the actual 1000ms cutoff and completion boundary.
    for guard in range(4):
        for ds in (-1004, -1001, -1000, -999, 0, 999, 1000, 1001, 1004):
            for de in (-1004, -1001, -1000, -999, 0, 999, 1000, 1001, 1004):
                bi = (-ds, 5000 - de)
                feasible = any(max(abs(2 * ds - shift), abs(2 * de - shift))
                               <= 2000
                               for shift in range(-2 * guard, 2 * guard + 1))
                for t in (bi[1] - 1, bi[1], bi[1] + 1):
                    expected = {(1, 2)} if feasible and bi[1] <= t else set()
                    assert check(0, t, guard, {1: (0, 5000)}, {2: bi})[2] == expected
    for args in ((0.0, 0, 0, {}, {}), (0, True, 0, {}, {}),
                 (0, 0, -1, {}, {}), (0, 0, 0, {True: (0, 1)}, {}),
                 (0, 0, 0, {1: (0, 1.0)}, {}),
                 (0, 0, 0, {1: (2, 1)}, {})):
        try:
            check(*args)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError("invalid input accepted")


if __name__ == "__main__":
    self_test()
    print("fl39-marks: synthetic boundary and brute-force audits passed")
