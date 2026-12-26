"""Independent weighted-median check of bounded braking-family loss."""
from collections import Counter
import math


def _median(points):
    if not points:
        return 0.0
    ordered = sorted(points)
    half = sum(w for _, w in ordered) / 2
    total = 0.0
    for value, weight in ordered:
        total += weight
        if total >= half:
            return min(0.20, max(0.0, value))
    return min(0.20, max(0.0, ordered[-1][0]))


def minimum(rows, extra):
    if not rows:
        raise ValueError('at least one row is required')
    counts = Counter(row.date for row in rows)
    dates = len(counts)
    lines = []
    for row in rows:
        if row.c == 0:
            raise ValueError('c must be nonzero')
        sign = 1.0 if row.c > 0 else -1.0
        lines.append((sign * (row.c - row.y), sign * (row.c - row.b),
                      1.0 / (dates * counts[row.date]), row.flag))
    # Each line represents the correction that makes one residual zero.
    boundaries = [(a, b) for a, b, _, _ in lines] + [(0.0, 0.0), (0.20, 0.0)]
    candidates = [0.0, 1.0]
    for i, (a, b) in enumerate(boundaries):
        for a2, b2 in boundaries[i + 1:]:
            if b != b2:
                k = (a2 - a) / (b - b2)
                if math.isfinite(k) and 0.0 <= k <= 1.0:
                    candidates.append(k)
    best = math.inf
    for k in candidates:
        ordinary = [(a + k * b, w) for a, b, w, flag in lines if not flag]
        stretched = [(a + k * b, w) for a, b, w, flag in lines if flag]
        if extra and ordinary and stretched:
            r, s = _median(ordinary), _median(stretched)
            if r > s:
                r = s = _median(ordinary + stretched)
        else:
            r = s = _median(ordinary + stretched)
        loss = sum(w * abs(a + k * b - (s if flag else r))
                   for a, b, w, flag in lines)
        best = min(best, loss)
    return best
