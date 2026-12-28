"""Arc-consistency verifier for overlapping six-minute binary windows."""

from itertools import product


def _valid(domains):
    if not isinstance(domains, dict):
        raise TypeError("domains must be a dict")
    out = {}
    for start, choices in domains.items():
        if type(start) is not int or start < 0 or not choices:
            raise ValueError("starts must be nonnegative and domains nonempty")
        clean = set()
        for value in choices:
            if (not isinstance(value, tuple) or len(value) != 6 or
                    any(bit not in (0, 1) for bit in value)):
                raise ValueError("each candidate must be a six-bit tuple")
            clean.add(value)
        out[start] = clean
    return out


def _compatible(left, right, delta):
    """Windows start delta apart agree on their shared minutes."""
    if delta < 0:
        return _compatible(right, left, -delta)
    return left[delta:] == right[:6 - delta]


def verify(domains):
    """Return a non-mutating, arc-consistent copy of *domains*.

    Equal-length intervals form a nearest-neighbour chain; after each pass,
    the running intersection of surviving supports therefore proves exactness.
    """
    out = _valid(domains)
    starts = sorted(out)
    overlaps = [(a, b) for i, a in enumerate(starts) for b in starts[i + 1:]
                if b - a < 6]
    changed = True
    while changed:
        changed = False
        for a, b in overlaps:
            for source, target, delta in ((a, b, b - a), (b, a, a - b)):
                keep = {x for x in out[source]
                        if any(_compatible(x, y, delta)
                               for y in out[target])}
                if not keep:
                    raise ValueError("overlap constraints are infeasible")
                if keep != out[source]:
                    out[source] = keep
                    changed = True
    return out


def _brute(domains):
    """Keep candidates that occur in at least one full stream assignment."""
    keys = sorted(domains)
    supported = {k: set() for k in keys}
    for choices in product(*(tuple(domains[k]) for k in keys)):
        if all(_compatible(choices[i], choices[j], keys[j] - keys[i])
               for i in range(len(keys)) for j in range(i + 1, len(keys))
               if keys[j] - keys[i] < 6):
            for k, value in zip(keys, choices):
                supported[k].add(value)
    return supported


def _windows(stream, starts):
    return {s: {tuple(stream[s:s + 6])} for s in starts}


if __name__ == "__main__":
    # 6--11 minute streams: chained propagation, gaps, and disconnected starts.
    bits = [0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1]
    exact = _windows(bits, range(0, 6))
    exact[0].add((0, 1, 1, 0, 0, 0))
    assert verify(exact) == _windows(bits, range(0, 6))
    assert verify({0: {(0, 0, 0, 0, 0, 0)}, 5: {(0, 0, 0, 0, 0, 1)}}) == _windows(
        [0] * 10 + [1], (0, 5))
    assert verify({0: {(0,) * 6, (1,) * 6}, 10: {(0,) * 6, (1,) * 6}}) == {
        0: {(0,) * 6, (1,) * 6}, 10: {(0,) * 6, (1,) * 6}}
    bad = {0: {(0,) * 6}, 5: {(1,) * 6}}
    try:
        verify(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("infeasible overlap accepted")
    # Brute-force agreement is checked on several short streams and start sets.
    for n in range(6, 12):
        stream = [(n * 3 + i * 5) % 2 for i in range(n)]
        for starts in ((0,), (0, 1), (0, 2, 5), (0, 5), (1, 3, 5)):
            if max(starts) + 6 <= n:
                ds = _windows(stream, starts)
                assert verify(ds) == _brute(ds)
    print("coh_verify: fixtures passed")
