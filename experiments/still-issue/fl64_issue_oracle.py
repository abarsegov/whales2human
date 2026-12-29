"""Independent reference audit for isolation, spacing, and depth filtering."""


def audit(events, isolate, depth_first):
    """Return retained depth-passing IDs and the optimal eligible count."""
    rows = sorted(events, key=lambda row: (row[2], row[0]))
    isolated = []
    prefix_ends = []
    for uid, start, end, candidate, pass_depth in rows:
        # Equal-time rows cannot fall inside the strict interval.
        clear = not isolate or not any(end - 30 < previous < end for previous in prefix_ends)
        if candidate and clear:
            isolated.append((uid, end, pass_depth))
        prefix_ends.append(end)

    chosen = []
    last = None
    for uid, end, pass_depth in isolated:
        if depth_first and not pass_depth:
            continue
        if last is None or end - last >= 60:
            last = end
            if pass_depth:
                chosen.append(uid)

    count = 0
    next_end = None
    for uid, end, pass_depth in reversed(isolated):
        if pass_depth and (next_end is None or next_end - end >= 60):
            count += 1
            next_end = end
    return tuple(chosen), count


def _test():
    def row(uid, end, candidate=True, depth=True):
        return (uid, end, end, candidate, depth)

    assert audit([row(1, 0), row(2, 30), row(3, 60)], True, False) == ((1, 3), 2)
    assert audit([row(1, 0, False), row(2, 29), row(3, 59)], True, False) == ((3,), 1)
    assert audit([row(2, 0), row(1, 0), row(3, 60)], True, False) == ((1, 3), 2)
    events = [row(1, 0, True, False), row(2, 30), row(3, 60)]
    assert audit(events, False, False) == ((3,), 1)
    assert audit(events, False, True) == ((2,), 1)
    assert audit([], True, True) == ((), 0)
    assert audit([row(1, 0), row(2, 60), row(3, 120)], False, True) == ((1, 2, 3), 3)
    print('fl64_issue_oracle: synthetic tests passed')


if __name__ == '__main__':
    _test()
