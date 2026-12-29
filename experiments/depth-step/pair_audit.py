"""Independent FL35 continuation audit; consumes prefix.build() cases only.

No data loading or scoring-module imports. All matching uses doubled integer
microseconds, retaining the prefix's half-microsecond lag exactly.
"""
import math
import numpy as np

US = 1_000_000
CONE = math.cos(math.radians(3)) + 1e-9
SEPARATION = math.cos(math.radians(15))


def _select(marks, mask):
    """Select, order, then thin against the preceding ORIGINAL selected mark."""
    ix = np.flatnonzero(mask)
    ix = ix[np.lexsort((marks.number[ix], marks.time[ix]))]
    if len(ix):
        ix = ix[np.r_[True, np.diff(marks.time[ix]) > 120_000]]
    return ix


def _half(x, y, ident, cone, twice_lag, start, rotation=0):
    low, high = 2 * start * US, 2 * (start + 28) * US
    a = _select(x, (2*x.time >= low+twice_lag)
                & (2*x.time < high+twice_lag)
                & (x.axis @ np.asarray(cone) > CONE))
    b = _select(y, (y.track == ident) & (2*y.time >= low)
                & (2*y.time < high))
    tx = 2*x.time[a] - twice_lag
    if rotation:
        tx = low + (tx-low + 2*rotation*US) % (56*US)
    order = np.argsort(tx, kind="stable")
    tx, a = tx[order], a[order]
    ty = 2*y.time[b]
    i = j = 0
    matches = []
    while i < len(a) and j < len(b):
        delta = int(tx[i])-int(ty[j])
        if delta < -30_000:
            i += 1
        elif delta > 30_000:
            j += 1
        else:
            matches.append((int(y.time[b[j]]), int(x.number[a[i]]),
                            int(y.number[b[j]])))
            i += 1
            j += 1
    passes = len(matches) >= 5 and matches[-1][0]-matches[0][0] >= 4*US
    bins = [0, 0, 0, 0]
    for time, _, _ in matches:
        bins[(time-start*US)//(7*US)] += 1
    return bool(passes), bins, matches


def _paired(x, y, ids, links, rotations=(0, 0), check_disjoint=False):
    both = True
    coactive = True
    used = [[set(), set()], [set(), set()]]
    for start in (2, 30):
        halves = [_half(x, y, ident, links[ident].axis,
                        int(links[ident].twice), start, rotation)
                  for ident, rotation in zip(ids, rotations)]
        passes = all(h[0] for h in halves)
        both = both and passes
        coactive = coactive and passes and any(
            a >= 2 and b >= 2 for a, b in zip(halves[0][1], halves[1][1]))
        if check_disjoint:
            for endpoint in (0, 1):
                for sensor in (1, 2):
                    used[endpoint][sensor-1].update(m[sensor] for m in halves[endpoint][2])
    if check_disjoint:
        for sensor in (0, 1):
            assert used[0][sensor].isdisjoint(used[1][sensor]), \
                "Shared physical click in native pair across the whole trial"
    return bool(both), bool(coactive)


def audit(cases):
    """Return per-key ten-boolean tuples in the parent-specified field order."""
    groups = {}
    for echo, window, row, frozen, x, y in cases:
        links = frozen[0]
        focal = int(row["b"])
        if focal not in links:
            continue
        for peer in row["peers"]:
            peer = int(peer)
            if peer == focal or peer not in links:
                continue
            if np.dot(links[focal].axis, links[peer].axis) > SEPARATION:
                continue
            ids = tuple(sorted((focal, peer)))
            key = (bool(echo), str(row["file"]), int(row["m"]), *ids)
            measured = row["y"] is not None
            if key in groups:
                old = groups[key]
                assert old[1] == window, "Repeated key with different window"
                for ident in ids:
                    assert old[2][ident] == links[ident], "Inconsistent frozen link"
                groups[key] = (old[0] or measured, *old[1:])
            else:
                groups[key] = (measured, window, links, x, y)
    result = {}
    for key, (measured, _, links, x, y) in groups.items():
        ids = key[-2:]
        assert set(links[ids[0]].used).isdisjoint(links[ids[1]].used), \
            "Shared physical 384 click in prefix"
        both, coactive = _paired(x, y, ids, links, check_disjoint=True)
        ambiguous = fully_swapped = False
        for start in (2, 30):
            for lag_with_cone in (True, False):
                cross = []
                for ident, other in (ids, ids[::-1]):
                    lag_owner = other if lag_with_cone else ident
                    cross.append(_half(x, y, ident, links[other].axis,
                                       int(links[lag_owner].twice), start)[0])
                ambiguous = ambiguous or any(cross)
                fully_swapped = fully_swapped or all(cross)
        controls = tuple(_paired(x, y, ids, links, rotation)[1]
                         for rotation in ((9, 0), (-9, 0), (0, 9), (0, -9)))
        result[key] = tuple(bool(v) for v in
                            (measured, both, coactive, ambiguous, fully_swapped,
                             coactive and not ambiguous, *controls))
    return result
