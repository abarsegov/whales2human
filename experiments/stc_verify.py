"""Scalar verifier for settled-click continuity features."""

from bisect import bisect_left
import math


def history(a, t, S):
    """Return start/end history features ending at the strict cutoff ``t-S``.

    ``a`` must be sorted, unique integer timestamps and ``S`` must be a
    positive integer.  Only timestamps strictly earlier than the cutoff are
    visible to the calculation.
    """
    c = t - S
    left = t - 60 * S
    first = bisect_left(a, left)
    stop = bisect_left(a, c)

    # Include one observation before the window solely to decide whether the
    # first visible click starts a run.  No observation at or after c is used.
    scan_start = max(0, first - 1)
    visible = a[scan_start:stop]
    window_offset = first - scan_start

    starts = 0
    for i in range(window_offset, len(visible)):
        if i == 0 or visible[i] - visible[i - 1] > S:
            starts += 1

    end_left = t - 60 * S
    end_right = t - 2 * S
    ends = 0
    any_recent_end = 0
    for i in range(window_offset, len(visible)):
        x = visible[i]
        if x < end_left:
            continue
        closed = i + 1 < len(visible) and visible[i + 1] - x > S
        provisional = i + 1 == len(visible) and 4 * (c - x) > S
        if closed or provisional:
            if x < end_right:
                ends += 1
            else:
                any_recent_end = 1

    return (math.log1p(starts), math.log1p(ends), int(any_recent_end))


def _tests():
    S = 10
    t = 1000

    # Exact cutoff is invisible; a click just before it is visible.
    assert history([989, 990], t, S) == (math.log1p(1), 0.0, 0)
    assert history([987], t, S) == (math.log1p(1), 0.0, 1)

    # A gap exactly S does not start/end a run; strictly over S does.
    assert history([400, 410, 421, 431], t, S) == (math.log1p(2), math.log1p(2), 0)

    # Left boundary uses one earlier observation, but does not count it.
    assert history([399, 400, 461], t, S) == (math.log1p(1), math.log1p(2), 0)
    assert history([399, 400], t, S) == (0.0, math.log1p(1), 0)

    # No visible clicks and the provisional near-boundary threshold.
    assert history([990], t, S) == (0.0, 0.0, 0)
    assert history([988], t, S) == (math.log1p(1), 0.0, 0)
    assert history([987], t, S) == (math.log1p(1), 0.0, 1)

    # Strict quarter-second boundary on the source clock.
    ticks = 10**22
    cut = 99*ticks
    assert history([cut-ticks//4], 100*ticks, ticks)[2] == 0
    assert history([cut-ticks//4-1], 100*ticks, ticks)[2] == 1

    # A closed end before t-2S is counted. A recent provisional end sets the flag.
    assert history([400, 961, 985], t, S) == (math.log1p(3), math.log1p(2), 1)


if __name__ == "__main__":
    _tests()
    print("stc_verify: boundary tests passed")
