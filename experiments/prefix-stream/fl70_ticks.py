"""Synthetic-only oracle for greedy click retention and group summaries."""

from typing import List, Tuple


def oracle(records, threshold=500000, merge=2000):
    """Summarize retained click groups from a list of single-row records.

    Each record is ``(row, role, ticks)``.  Role 1 is B; roles greater than 1
    are A; role 0 is unknown.  The returned rows are
    ``(start, second, capped_duration, eligible, wait)``.
    """
    flat = []
    row_starts_b = []
    for row, role, ticks in records:
        if not isinstance(row, int) or isinstance(row, bool) or row <= 0:
            raise ValueError("row must be a positive integer")
        if not isinstance(role, int) or isinstance(role, bool):
            raise ValueError("role must be an integer")
        if not ticks:
            raise ValueError("ticks must be nonempty")
        previous = None
        for index, tick in enumerate(ticks):
            if not isinstance(tick, int) or isinstance(tick, bool):
                raise ValueError("ticks must contain integers")
            if previous is not None and tick < previous:
                raise ValueError("ticks must be nondecreasing")
            previous = tick
            flat.append((tick, row, index, role))
        if role == 1:
            row_starts_b.append(ticks[0])

    flat.sort(key=lambda item: (item[0], item[1], item[2]))
    retained = []
    last = None
    for item in flat:
        if last is None or item[0] - last > merge:
            retained.append(item)
            last = item[0]

    if len(retained) < 2:
        return []

    groups = []
    current = [retained[0]]
    for item in retained[1:]:
        if item[0] - current[-1][0] > threshold:
            groups.append(current)
            current = [item]
        else:
            current.append(item)
    groups.append(current)

    result = []
    for group in groups[1:]:
        if len(group) < 2:
            continue
        first, second = group[0], group[1]
        s, _, first_index, first_role = first
        u = second[0]
        e = group[-1][0]
        eligible = first_index == 0 and first_role > 1 and second[1] == first[1]
        landmark = s + 500000
        later_starts = [start for start in row_starts_b if start > landmark]
        next_start = min(later_starts) if later_starts else None
        wait = 2000000 if next_start is None else min(2000000, next_start - landmark)
        result.append((s, u, min(2000000, e - u), eligible, wait))
    return result


def _check(name, got, want):
    if got != want:
        raise AssertionError(f"{name}: got {got!r}, want {want!r}")


if __name__ == "__main__":
    # Greedy suppression is against the last retained tick, not transitively
    # against every earlier tick.  The first group is discarded.
    records = [(3, 0, [0, 1000, 3000]), (2, 2, [900000, 1200000]), (1, 1, [2000000])]
    _check("greedy and first-group exclusion", oracle(records),
           [(900000, 1200000, 0, True, 600000)])

    # Exact merge and threshold boundaries: <= merge is suppressed, while
    # exactly threshold still stays in a group (a gap must be > threshold).
    records = [(3, 0, [0, 2000, 500000]),
               (4, 2, [1000001, 1500001]), (5, 1, [3000000])]
    _check("boundaries", oracle(records, threshold=500000, merge=2000),
           [(1000001, 1500001, 0, True, 1499999)])

    # Ties are deterministic by (time, row, click index); this makes the
    # earliest retained click and eligibility stable.
    records = [(8, 2, [0, 100]), (7, 1, [0, 1000000, 1400000]),
               (9, 1, [3000000]), (6, 1, [2000001])]
    _check("tie ordering", oracle(records, threshold=500000, merge=0),
           [(1000000, 1400000, 0, False, 500001)])

    # A later raw row cannot alter retention of the first two retained clicks.
    base = [(1, 2, [0, 100]), (2, 2, [1000000, 1000100])]
    changed = base + [(3, 1, [9000000, 9000100])]
    _check("future replacement", oracle(base), oracle(changed))

    # Ineligible groups still receive a wait, and no later B start uses the
    # landmark itself because the comparison is strictly greater.
    records = [(1, 0, [0, 100]), (2, 1, [500500, 700000]),
               (3, 1, [800000])]
    _check("ineligible wait", oracle(records),
           [(500500, 700000, 100000, False, 2000000)])

    _check("rounded tie within a row", oracle([(1,0,[0]),(2,2,[1000000,1000000,1100000])]),
           [(1000000,1100000,0,True,2000000)])
    print("fl70_ticks: all tests passed")
