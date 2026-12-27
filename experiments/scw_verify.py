"""Independent cross-pair verifier for a within-group comparison."""

from collections import defaultdict


def verify(rows):
    """Return eligible rows, successes, groups, pairs, discordances and difference."""
    groups = defaultdict(lambda: [[], []])
    for key, fresh, outcome in rows:
        if type(fresh) not in (bool, int) or fresh not in (0, 1):
            raise ValueError("fresh must be boolean or integer 0/1")
        if type(outcome) not in (bool, int) or outcome not in (0, 1):
            raise ValueError("outcome must be boolean or integer 0/1")
        groups[key][int(fresh)].append(int(outcome))

    eligible = successes = overlap = pairs = fresh_only = nonfresh_only = 0
    numerator = denominator = 0.0
    for nonfresh, fresh in groups.values():
        if not fresh or not nonfresh:
            continue
        size = len(fresh) + len(nonfresh)
        eligible += size
        successes += sum(fresh) + sum(nonfresh)
        overlap += 1
        for f in fresh:
            for n in nonfresh:
                pairs += 1
                fresh_only += f == 1 and n == 0
                nonfresh_only += f == 0 and n == 1
                numerator += (f - n) / size
                denominator += 1 / size
    return (eligible, successes, overlap, pairs, fresh_only, nonfresh_only,
            numerator / denominator if denominator else None)


if __name__ == "__main__":
    rows = [("a", 1, 1), ("a", 1, 0), ("a", 1, 1),
            ("a", 0, 0), ("b", 1, 1), ("b", 0, 1),
            ("b", 0, 0), ("c", 1, 1)]
    result = verify(rows)
    assert result[:6] == (7, 4, 2, 5, 3, 0)
    assert abs(result[6] - (10 / 12) / (17 / 12)) < 1e-12
    assert verify([("x", 1, 0), ("y", 0, 1)]) == (0, 0, 0, 0, 0, 0, None)
    assert verify([("x", 1, 1), ("x", 0, 1)]) == (2, 2, 1, 1, 0, 0, 0.0)
    print("scw_verify: synthetic tests passed")
