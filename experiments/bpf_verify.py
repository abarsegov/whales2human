"""Small, independent checks for the BLE-prefix retrospective analysis."""

from fractions import Fraction


def links(left, right, limit, percent=60):
    """Link old tracks to new tracks using only their direct-arrival prefixes.

    A link is accepted only when it has at least 30 shared samples, reaches
    ``percent`` of both eligible sets, and is the sole qualifying link on each
    side.  Samples at ``limit`` and above are excluded.
    """
    lsets = [set(x for x in track if x < limit) for track in left]
    rsets = [set(x for x in track if x < limit) for track in right]
    sample_to_right = {}
    for j, samples in enumerate(rsets):
        for sample in samples:
            sample_to_right.setdefault(sample, set()).add(j)

    candidates, reverse = {}, {}
    for i, samples in enumerate(lsets):
        counts = {}
        for sample in samples:
            for j in sample_to_right.get(sample, ()):
                counts[j] = counts.get(j, 0) + 1
        good = [
            j for j, shared in counts.items()
            if shared >= 30
            and shared * 100 >= percent * len(samples)
            and shared * 100 >= percent * len(rsets[j])
        ]
        for j in good:
            reverse.setdefault(j, []).append(i)
        if len(good) == 1:
            candidates[i] = good[0]

    return {i: j for i, j in candidates.items() if len(reverse[j]) == 1}


def date_means(rows):
    """Return per-date, equally row-weighted MSEs in F, P, H, M order."""
    grouped = {}
    for date, true_y, f, p, h, m in rows:
        values = (true_y, f, p, h, m)
        grouped.setdefault(date, []).append(values)
    result = {}
    for date, values in grouped.items():
        n = len(values)
        result[date] = tuple(
            sum((Fraction(preds[pred] - true) ** 2
                 for true, *preds in values), Fraction()) / n
            for pred in range(4)
        )
    return result


def _check(condition, message):
    if not condition:
        raise AssertionError(message)


if __name__ == "__main__":
    base = list(range(30))
    _check(links([base + [30]], [base + [30]], 30) == {0: 0}, "strict limit")
    _check(links([base], [base], 29) == {}, "sample limit")
    _check(links([list(range(29))], [list(range(29))], 100) == {}, "29 shared")
    _check(links([list(range(50))], [base], 100) == {0: 0}, "60 percent")
    _check(links([base], [list(range(51))], 100) == {}, "below 60 percent")
    _check(links([list(range(29)) + [30]], [list(range(29)) + [30]], 30) == {}, "cutoff sample cannot help")
    _check(links([list(range(50)), base], [base, list(range(20, 50))], 100) == {}, "ambiguous competitor")

    # Ambiguous on the left, then ambiguous on the right: neither survives.
    _check(links([base], [base, base], 100) == {}, "ambiguity both ways")
    _check(links([base, base], [base], 100) == {}, "reverse ambiguity")

    rows = [
        ("d1", Fraction(1), Fraction(2), Fraction(0), Fraction(1), Fraction(3)),
        ("d1", Fraction(3), Fraction(3), Fraction(1), Fraction(3), Fraction(1)),
        ("d2", Fraction(0), Fraction(1), Fraction(2), Fraction(0), Fraction(2)),
    ]
    expected = {
        "d1": (Fraction(1, 2), Fraction(5, 2), Fraction(0), Fraction(4)),
        "d2": (Fraction(1), Fraction(4), Fraction(0), Fraction(4)),
    }
    _check(date_means(rows) == expected, "date-weighted MSE")
    print("bpf_verify: synthetic checks passed")
