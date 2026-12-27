"""Exhaustive reference implementation for small overlap-alarm inputs."""


def check(values, mode):
    values = tuple(values)
    n = len(values)
    if not 6 <= n <= 16 or any(type(x) is not int for x in values):
        raise ValueError("expected 6 to 16 integer measurements")
    if mode not in ("timing", "pulse"):
        raise ValueError("mode must be timing or pulse")
    if mode == "timing" and any(a >= b for a, b in zip(values, values[1:])):
        raise ValueError("timing measurements must be strictly increasing")

    def cost(indices):
        samples = [values[i] for i in indices]
        if mode == "pulse":
            median = sorted(samples)[(len(samples) - 1) // 2]
            return sum(abs(x - median) for x in samples)
        gaps = [b - a for a, b in zip(samples, samples[1:])]
        return sum(abs(b - a) for a, b in zip(gaps, gaps[1:]))

    # Enumerate all potential boundaries; discard segments shorter than three.
    null_min = None
    for cuts in range(1 << (n - 1)):
        starts = [0] + [i + 1 for i in range(n - 1) if cuts & (1 << i)] + [n]
        if any(b - a < 3 for a, b in zip(starts, starts[1:])):
            continue
        score = sum(cost(range(a, b)) for a, b in zip(starts, starts[1:]))
        null_min = score if null_min is None else min(null_min, score)

    overlap_min = None
    best = None
    for mask in range(1, 1 << n, 2):
        first = tuple(i for i in range(n) if mask & (1 << i))
        other = tuple(i for i in range(n) if not mask & (1 << i))
        if len(first) < 3 or len(other) < 3 or first[-1] <= other[0]:
            continue
        score = cost(first) + cost(other)
        if overlap_min is None or score < overlap_min:
            overlap_min, best = score, first
        elif score == overlap_min:
            best = None
    return null_min, overlap_min, best


def selfcheck():
    assert check([0, 100, 0, 100, 0, 100], "pulse") == (200, 0, (0, 2, 4))
    assert check([0, 1, 10, 11, 20, 21], "timing") == (16, 0, (0, 2, 4))
    assert check([1, 1, 1, 1, 1, 1], "pulse") == (0, 0, None)
    assert check([0, 1, 2, 3, 4, 5], "timing") == (0, 0, (0, 2, 4))


if __name__ == "__main__":
    selfcheck()
    print("selfcheck passed")
