"""Independent interval-sweep and ordered-interval DP verifier for SR-03.

Times are integer microseconds from pressure sample zero. Missing samples,
including times outside the array, pass each pressure screen.
"""

import math
from collections import defaultdict

import numpy as np


def _eligible(p, fs, low, high, threshold, padding):
    """Inclusive integer intervals passing a pressure screen, clipped to range."""
    # Expand the query before constructing the wide screen; this also permits
    # missing pressure immediately outside the recording to qualify a start.
    a, b = low - padding, high + padding
    p = np.asarray(p)
    if p.ndim != 1 or not math.isfinite(fs) or fs <= 0:
        raise ValueError("pressure must be 1-D and sample rate positive")

    def boundary(i):
        # First integer microsecond assigned to sample i (ties go forward).
        return math.ceil((i - 0.5) * 1_000_000 / fs)

    def index(t):
        return math.floor(t * fs / 1_000_000 + 0.5)

    first, last = index(a), index(b)
    intervals = []
    if first < 0:
        intervals.append((a, min(b, boundary(0) - 1)))
    start, stop = max(first, 0), min(last + 1, len(p))
    if start < stop:
        q = p[start:stop]
        good = ~np.isfinite(q) | (q < threshold)
        edges = np.flatnonzero(np.diff(np.r_[False, good, False]))
        for left, right in edges.reshape(-1, 2):
            intervals.append((max(a, boundary(start + int(left))),
                              min(b, boundary(start + int(right)) - 1)))
    if last >= len(p):
        intervals.append((max(a, boundary(len(p))), b))
    expanded = sorted((max(low, x - padding), min(high, y + padding))
                      for x, y in intervals if x <= y)
    merged = []
    for x, y in expanded:
        if x > y:
            continue
        if merged and x <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(y, merged[-1][1]))
        else:
            merged.append((x, y))
    return merged


def verify(rows, depth, mode):
    """Return (joint hit patterns, minimum scores, maximum scores).

    Score extrema use at most k added starts, for k=0,...,len(rows).
    Each input row is (tag, forecast time in integer microseconds, delta).
    """
    if mode not in ('one', 'two', 'wide', 'all'):
        raise ValueError("unknown pressure screen")
    n = len(rows)
    by_tag = defaultdict(list)
    for i, (tag, t, value) in enumerate(rows):
        if not isinstance(t, (int, np.integer)) or not math.isfinite(value):
            raise ValueError("times must be integer and deltas finite")
        by_tag[tag].append((int(t), i, float(value)))

    patterns = set()
    for tag, group in by_tag.items():
        events = defaultdict(lambda: [[], [], 0])
        low = min(t + 1 for t, _, _ in group)
        high = max(t + 1_000_000 for t, _, _ in group)
        if mode == 'all':
            allowed = [(low, high)]
        else:
            p, fs = depth[tag]
            allowed = _eligible(p, float(fs), low, high,
                                1.0 if mode == 'one' else 2.0,
                                1_000_000 if mode == 'wide' else 0)
        for t, i, _ in group:
            events[t + 1][0].append(i)
            events[t + 1_000_001][1].append(i)
        for a, b in allowed:
            events[a][2] += 1
            events[b + 1][2] -= 1
        active, permitted = set(), 0
        points = sorted(events)
        for pos, next_pos in zip(points, points[1:]):
            adds, removes, change = events[pos]
            active.difference_update(removes)
            active.update(adds)
            permitted += change
            if pos < next_pos and permitted and active:
                patterns.add(tuple(sorted(active)))

    # Every window has equal duration: after sorting rows by tag and time,
    # each hit pattern is an interval. Ordering by its right endpoint makes
    # the previous rightmost endpoint sufficient to score a newly covered
    # suffix. This differs from component-union/knapsack optimization.
    ordered = sorted(range(n), key=lambda i: (rows[i][0], rows[i][1], i))
    rank = {row: j for j, row in enumerate(ordered)}
    weights = np.array([rows[i][2] for i in ordered], dtype=float)
    prefix = np.r_[0.0, np.cumsum(weights)]
    spans = sorted({(min(rank[i] for i in pattern), max(rank[i] for i in pattern))
                    for pattern in patterns}, key=lambda x: (x[1], x[0]))
    m = len(spans)
    lo = np.zeros(n + 1)
    hi = np.zeros(n + 1)
    if not m:
        return patterns, lo, hi
    # Exact-k states ending at a pattern. Equal or nested endpoints never add
    # hits and can be omitted, so there are at most min(n,m) useful marks.
    prev_min = np.array([prefix[b + 1] - prefix[a] for a, b in spans])
    prev_max = prev_min.copy()
    limit = min(n, m)
    lo[1], hi[1] = min(0.0, np.min(prev_min)), max(0.0, np.max(prev_max))
    starts = np.array([a for a, _ in spans], dtype=int)
    ends = np.array([b for _, b in spans], dtype=int)
    for k in range(2, limit + 1):
        next_min = np.full(m, np.inf)
        next_max = np.full(m, -np.inf)
        for j, (a, b) in enumerate(spans):
            valid = ends[:j] < b
            if np.any(valid):
                old_ends = ends[:j][valid]
                incremental = prefix[b + 1] - prefix[np.maximum(a, old_ends + 1)]
                next_min[j] = np.min(prev_min[:j][valid] + incremental)
                next_max[j] = np.max(prev_max[:j][valid] + incremental)
        lo[k] = min(lo[k - 1], np.min(next_min))
        hi[k] = max(hi[k - 1], np.max(next_max))
        prev_min, prev_max = next_min, next_max
    lo[limit + 1:] = lo[limit]
    hi[limit + 1:] = hi[limit]
    return patterns, lo, hi
