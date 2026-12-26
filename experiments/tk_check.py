"""Independent checks for TK timing and common-interval maxima."""
from fractions import Fraction
from collections import defaultdict


def resolve(signal, t):
    """Return (period, first expected crossing, last tick, resolution tick, late)."""
    t = Fraction(t)
    crossings = [i for i in range(max(1, int((t - 30) * 10)), min(len(signal), int((t + 15) * 10) + 1))
                 if signal[i - 1] < 0 <= signal[i]]
    history = [i for i in crossings if t - 30 < Fraction(i, 10) <= t]
    if len(history) < 2:
        raise ValueError('at least two historical crossings are required')
    spacings = sorted(Fraction(b - a, 10) for a, b in zip(history, history[1:]))
    n = len(spacings)
    period = spacings[n // 2] if n % 2 else (spacings[n // 2 - 1] + spacings[n // 2]) / 2
    expected = Fraction(history[-1], 10)
    while expected <= t:
        expected += period
    limit = (10 * (expected + period / 2)).numerator // (10 * (expected + period / 2)).denominator
    if limit >= len(signal):
        raise ValueError('signal ends before the resolution deadline')
    future = next((i for i in crossings if t < Fraction(i, 10) and i <= limit), None)
    return period, expected, limit, limit if future is None else future, int(future is None)


def maximum(intervals):
    """Maximum overlap for h > 0; starts closed, ends optionally closed."""
    events = defaultdict(lambda: [0, 0, 0])
    for left, right, right_closed in intervals:
        left, right = Fraction(left), Fraction(right)
        if right < left or (right == left and not right_closed) or right <= 0:
            continue
        events[left][0] += 1
        events[right][1 if right_closed else 2] += 1
    active = best = 0
    previous = None
    for x in sorted(events):
        if x > 0 and previous is not None and previous < x:
            best = max(best, active)
        starts, closed_ends, open_ends = events[x]
        active += starts - open_ends
        if x > 0:
            best = max(best, active)
        active -= closed_ends
        previous = x
        # A nonempty interval just to the right of zero also counts.
        if x == 0:
            best = max(best, active)
    return best


def selftest():
    def signal_with_crossings(ticks, size=120):
        signal = [-1] * size
        for i in ticks:
            signal[i] = 1
        return signal

    # Even count of spacings, crossing at t, and timely crossing at deadline.
    assert resolve(signal_with_crossings([10, 20, 40, 55]), Fraction(4)) == (
        Fraction(3, 2), Fraction(11, 2), 62, 55, 0)
    assert resolve(signal_with_crossings([10, 20, 30, 45]), Fraction(3)) == (
        Fraction(1), Fraction(4), 45, 45, 0)
    # Missing the expected cycle is late when no crossing reaches the deadline.
    assert resolve(signal_with_crossings([10, 20, 30, 50]), Fraction(3)) == (
        Fraction(1), Fraction(4), 45, 45, 1)
    # Already past one expected cycle. The first expectation after t is the second.
    assert resolve(signal_with_crossings([10, 20, 30, 47]), Fraction(4)) == (
        Fraction(1), Fraction(5), 55, 47, 0)
    # A crossing exactly 30 seconds old is excluded.
    assert resolve(signal_with_crossings([10, 20, 30, 40], 400), Fraction(31))[:2] == (Fraction(1), Fraction(32))
    assert maximum([(-1, 1, False)]) == 1
    assert maximum([]) == 0
    assert maximum([(0, 0, True), (2, 1, True), (1, 1, False)]) == 0
    assert maximum([(0, 1, False), (1, 2, True)]) == 1
    assert maximum([(0, 1, True), (1, 2, True), (1, 1, True)]) == 3
    assert maximum([(-2, 0, True), (-1, 1, False), (0, 2, True)]) == 2
    return True


if __name__ == '__main__':
    selftest()
    print('synthetic selftest passed')
