"""Sharp outer bounds for nested means with independently optional records."""

from itertools import product


def _issue_bounds(records):
    """Return (has_mandatory, (low, high)) for one issue."""
    fixed = [gain for gain, _ in records if gain is not None]
    optional = sorted((-radius, radius) for gain, radius in records if gain is None)
    mandatory_sum = sum(fixed)
    mandatory_count = len(fixed)
    lows = []
    highs = []
    low_sum = high_sum = 0.0
    for k in range(len(optional) + 1):
        if k:
            low_sum += optional[k - 1][0]
            high_sum += optional[k-1][1]
        if mandatory_count + k:
            denom = mandatory_count + k
            lows.append((mandatory_sum + low_sum) / denom)
            highs.append((mandatory_sum + high_sum) / denom)
    if not lows:
        return False, None
    return bool(mandatory_count), (min(lows), max(highs))


def _group_bounds(issues):
    """Return (has_mandatory, (low, high)) for a group."""
    mandatory = [(lo, hi) for required, (lo, hi) in issues if required]
    optional = [(lo, hi) for required, (lo, hi) in issues if not required]
    low_options = sorted(lo for lo, _ in optional)
    high_options = sorted((hi for _, hi in optional), reverse=True)
    lows = []
    highs = []
    for q in range(max(1, len(mandatory)), len(issues) + 1):
        take = q - len(mandatory)
        low = sum(lo for lo, _ in mandatory) + sum(low_options[:take])
        high = sum(hi for _, hi in mandatory) + sum(high_options[:take])
        lows.append(low / q)
        highs.append(high / q)
    if not lows:
        return False, None
    return bool(mandatory), (min(lows), max(highs))


def envelope(rows):
    """Compute sharp bounds grouped by the exact number of present groups.

    Each row is ``(group, issue, observed_gain, radius)``. Observed records
    are mandatory; missing records may be omitted or assigned any value in
    ``[-radius, radius]``. Empty issues and groups are ignored.
    """
    if not rows:
        raise ValueError("rows must be nonempty")
    grouped = {}
    for group, issue, gain, radius in rows:
        if gain is not None:
            gain = float(gain)
        radius = float(radius)
        if radius < 0:
            raise ValueError("radius must be nonnegative")
        grouped.setdefault(group, {}).setdefault(issue, []).append((gain, radius))

    groups = []
    for issues in grouped.values():
        bounds = [_issue_bounds(records) for records in issues.values()]
        bounds = [b for b in bounds if b[1] is not None]
        groups.append(_group_bounds(bounds))

    mandatory_groups = [b for b in groups if b[0]]
    optional_groups = [b for b in groups if not b[0]]
    result = {}
    for count in range(len(mandatory_groups), len(groups) + 1):
        take = count - len(mandatory_groups)
        lows = [b[1][0] for b in mandatory_groups] + sorted(
            (b[1][0] for b in optional_groups)
        )[:take]
        highs = [b[1][1] for b in mandatory_groups] + sorted(
            (b[1][1] for b in optional_groups), reverse=True
        )[:take]
        result[count] = (sum(lows) / count, sum(highs) / count)
    return result


def _brute(rows):
    """Finite endpoint brute force used only by the local self-test."""
    states = []
    for _, _, gain, radius in rows:
        states.append([(float(gain),)] if gain is not None else
                      [(), (-float(radius),), (float(radius),)])
    out = {}
    for choice in product(*states):
        values = {}
        for (group, issue, _, _), chosen in zip(rows, choice):
            if chosen:
                values.setdefault(group, {}).setdefault(issue, []).append(chosen[0])
        if not values:
            continue
        group_means = []
        for issues in values.values():
            group_means.append(sum(sum(v) / len(v) for v in issues.values()) / len(issues))
        n = len(group_means)
        mean = sum(group_means) / n
        lo, hi = out.get(n, (mean, mean))
        out[n] = (min(lo, mean), max(hi, mean))
    return out


def _self_test():
    cases = [
        [(1, 0, 0., 0.), (1, 1, None, 1.), (1, 1, None, 5.)],
        [(1, 0, 0., 0.), (2, 1, None, 1.), (2, 1, None, 5.)],
        [("g", "i", 1.0, 0.0), ("g", "i", None, 2.0)],
        [("g", "i", 1.0, 0.0), ("g", "i", 3.0, 0.0)],
        [("a", "i", 2.0, 0.0), ("b", "j", None, 1.0),
         ("c", "k", None, 3.0)],
    ]
    for rows in cases:
        got = envelope(rows)
        expected = _brute(rows)
        for n, (lo, hi) in expected.items():
            assert abs(got[n][0] - lo) < 1e-12, (rows, got, expected)
            assert abs(got[n][1] - hi) < 1e-12, (rows, got, expected)
    print("fl78_outer: brute-force toy audit passed")


if __name__ == "__main__":
    _self_test()
