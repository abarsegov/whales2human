"""Independent scalar verifier for a delayed conditional contrast."""

from bisect import bisect_left
from math import exp, log


def at_delay(b, anchors, elapsed, baseline, full, delay):
    """Return the number of eligible waits and the first anchor's log gain."""
    if delay < 0:
        raise ValueError("delay must be nonnegative")
    if not anchors or len(anchors) != len(baseline) or len(anchors) != len(full):
        raise ValueError("anchors and weight arrays must be nonempty and aligned")
    keep = []
    for i, v in enumerate(anchors):
        cutoff = v + elapsed - delay
        if cutoff <= v:
            keep.append(i)
            continue
        pos = bisect_left(b, cutoff)
        if pos == 0 or b[pos - 1] <= v:
            keep.append(i)
    if 0 not in keep:
        raise ValueError("first anchor must be included")

    def log_probability(weights):
        peak = max(float(weights[i]) for i in keep)
        normalizer = peak + log(sum(exp(float(weights[i]) - peak) for i in keep))
        return float(weights[0]) - normalizer

    return len(keep), log_probability(full) - log_probability(baseline)


def _self_test():
    from math import isclose

    # A mark at the issue time is unseen; one just before it excludes the wait.
    assert at_delay([0, 10, 20], [0, 10], 10, [0, 0], [0, 0], 0) == (2, 0.0)
    assert at_delay([0, 9, 10, 20], [0, 10], 10, [0, 0], [0, 0], 1) == (2, 0.0)
    assert at_delay([0, 9, 10, 20], [10, 0], 10, [0, 0], [0, 0], 0) == (1, 0.0)
    # Several marks after an alternative, but before its issue time, exclude it.
    n, gain = at_delay([0, 20, 22, 24, 40], [0, 20, 40], 10, [0, 0, 0], [0, 0, 0], 0)
    assert (n, gain) == (2, 0.0)
    # Duplicate anchors represent tied alternatives and each contributes mass.
    n, gain = at_delay([0, 20], [0, 0, 20], 5, [0, 0, 0], [1001, 1001, 1000], 0)
    expected = log(3) - log(2 + exp(-1))
    assert n == 3 and isclose(gain, expected, rel_tol=1e-12, abs_tol=1e-12)
    try:
        at_delay([0, 1], [0, 1], 2, [0, 0], [0, 0], 0)
    except ValueError:
        pass
    else:
        raise AssertionError("excluded first anchor must be rejected")


if __name__ == "__main__":
    _self_test()
