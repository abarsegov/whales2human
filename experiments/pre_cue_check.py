"""Small, integer-only checks used by the pre-cue cadence protocol."""

from bisect import bisect_left


def history(marks, cut):
    """Return ``(elapsed, median_gap)`` for a qualifying four-mark history.

    ``marks`` is a sorted, unique tuple of microsecond timestamps.  The
    search is deliberately bounded to the twelve seconds immediately before
    ``cut``; this keeps repeated calls cheap even for long recordings.
    """
    left = bisect_left(marks, cut - 12_000_000)
    right = bisect_left(marks, cut)
    if right - left < 4:
        return None
    tail = marks[max(left, right - 4):right]
    if len(tail) != 4:
        return None
    gaps = [tail[i + 1] - tail[i] for i in range(3)]
    if not all(300_000 <= gap <= 2_000_000 for gap in gaps):
        return None
    elapsed = cut - tail[-1]
    if elapsed > 2_000_000:
        return None
    return int(elapsed), int(sorted(gaps)[1])


def labels(runs, one_based_run, one_based_control, cue):
    """Reconstruct age-matched 15-second ending labels from merged RC runs.

    Runs are only ``(start_ms, end_ms)`` pairs, active on the half-open
    interval ``start <= t < end``.  The two one-based indices select exposed
    and control runs.  The control is age-matched by translating the exposed
    run's age at ``cue``; its translated time must remain inside the control
    run.  The strict final inequality prevents a control ending exactly
    15 seconds before the cue from entering the panel.
    """
    cue = int(cue)
    run_start, run_end = map(int, runs[int(one_based_run) - 1])
    control_start, control_end = map(int, runs[int(one_based_control) - 1])
    assert run_start <= cue < run_end
    age = cue - run_start
    assert age >= 15_000
    control_time = control_start + age
    assert control_start <= control_time < control_end
    assert control_time + 15_000 < cue
    y = int(run_end <= cue + 15_000)
    z = int(control_end <= control_time + 15_000)
    return int(control_time), y, z


def _self_test():
    # Positive boundary: inclusive cadence gaps and exactly two seconds since
    # the final mark are accepted.
    assert history((0, 300_000, 600_000, 900_000), 2_900_000) == (2_000_000, 300_000)
    assert history((0, 300_000, 600_000, 900_000), 2_900_001) is None
    assert history((0, 299_999, 599_999, 899_999), 2_000_000) is None
    assert labels(((0, 35_000), (-20_000, 10_000)), 1, 2, 20_000) == (0, 1, 1)
    assert labels(((0, 36_000), (-20_000, 15_000)), 1, 2, 20_000) == (0, 0, 1)
    try:
        labels(((0, 20_000), (-20_000, 10_000)), 1, 2, 20_000)
    except AssertionError:
        pass
    else:
        raise AssertionError("exposed run end was incorrectly treated as active")
    try:
        labels(((0, 35_000), (-5_000, 40_000)), 1, 2, 20_000)
    except AssertionError:
        pass
    else:
        raise AssertionError("strict control boundary was not enforced")


if __name__ == "__main__":
    _self_test()
    print("success")
