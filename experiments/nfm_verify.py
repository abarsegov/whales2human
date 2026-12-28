"""Small independent checks for missing binary assignments and listener matching."""

from itertools import combinations
from math import asin, cos, radians, sin, sqrt


def binary_extrema(near, far, missing, k):
    """Return min/max of mean(near)-mean(far) over exactly k missing items."""
    m = len(missing)
    if not 0 <= k <= m:
        raise ValueError("k must be between zero and len(missing)")
    if not near or not far:
        raise ValueError("near and far must be non-empty")
    ones = sum(int(value) for value in missing)
    lo = max(0, k - (m - ones))
    hi = min(k, ones)
    values = []
    for x in range(lo, hi + 1):
        values.append((sum(near) + x) / (len(near) + k)
                      - (sum(far) + ones - x) / (len(far) + m - k))
    return min(values), max(values)


def _angular_distance(b1, h1, b2, h2):
    """Great-circle angular distance, with bearing as longitude and height latitude."""
    dlat = radians(h2 - h1)
    dlon = radians((b2 - b1 + 180) % 360 - 180)
    a = sin(dlat / 2) ** 2 + cos(radians(h1)) * cos(radians(h2)) * sin(dlon / 2) ** 2
    return 2 * asin(min(1.0, sqrt(a))) * 180 / 3.141592653589793


def match(b, h, candidates):
    """Return closest candidate id strictly within six degrees, or None."""
    best = None
    best_d = None
    for whale_id, cb, ch in candidates:
        distance = _angular_distance(b, h, cb, ch)
        if distance < 6 and (best_d is None or distance < best_d or
                             (distance == best_d and whale_id < best)):
            best, best_d = whale_id, distance
    return best


def _check_extrema():
    near, far, missing, k = [1.0], [0.0], [0.0, 1.0, 1.0], 2
    observed = []
    for chosen in combinations(range(len(missing)), k):
        chosen = set(chosen)
        n = near + [missing[i] for i in chosen]
        f = far + [missing[i] for i in range(len(missing)) if i not in chosen]
        observed.append(sum(n) / len(n) - sum(f) / len(f))
    expected = (min(observed), max(observed))
    assert binary_extrema(near, far, missing, k) == expected
    assert binary_extrema([0.0], [1.0], [0.0, 1.0], 1) == (-1.0, 0.0)


def _check_match():
    candidates = [(9, 0.0, 0.0), (3, 360.0, 0.0), (7, 5.0, 0.0)]
    assert match(0.0, 0.0, candidates) == 3  # 0/360 tie: smaller id
    assert match(0.0, 0.0, [(4, 6.0, 0.0)]) is None  # strict threshold
    assert match(0.0, 0.0, [(8, 1.0, 0.0), (2, -1.0, 0.0)]) == 2
    assert match(0.0, 0.0, [(1, 30.0, 0.0)]) is None


if __name__ == "__main__":
    _check_extrema()
    _check_match()
    print("nfm_verify: exhaustive assignment and matching fixtures passed")
