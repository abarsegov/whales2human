"""Direct time-set enumeration separate from the main interval algorithm."""
from itertools import combinations


def capacity(before, after):
    source = set()
    for i, j in combinations(before, 2):
        a, b = before[i], before[j]
        left = max(min(a), min(b))
        right = min(max(a), max(b))
        if right - left < 120:
            continue
        if any(sum(left <= t <= right for t in s) < 4 for s in (a, b)):
            continue
        source.update(k for k in (i, j) if max(before[k]) >= 450)
    destination = 0
    for series in after.values():
        future = [s for s in series if s >= min(series) + 60]
        if min(series) <= 90 and len(future) >= 4 and max(future) - min(future) >= 120:
            destination += 1
    return min(len(source), destination)


def verify(files):
    result = {}
    for a, b in combinations(sorted(files), 2):
        if a[:2] != b[:2]:
            continue
        seconds = (b[2] - a[2]).total_seconds()
        if 0 < seconds <= 1200:
            result[a, b] = capacity(files[a], files[b])
    return result


if __name__ == "__main__":
    p = [330, 360, 390, 420, 450]
    q = [90, 150, 180, 210, 270]
    assert capacity({1: p, 2: p}, {3: q}) == 1
    assert capacity({1: p, 2: p}, {3: q, 4: q}) == 2
    assert capacity({1: p}, {3: q}) == 0
    assert capacity({1: p, 2: p[:-1]}, {3: q}) == 0
    assert capacity({1: p, 2: p}, {3: q[:-1]}) == 0
    print("temporal endpoint fixtures passed")
