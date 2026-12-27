"""Independent circular-direction and same-recording link checks for BT-01."""
import math
import numpy as np


def _midpoint(values):
    values = [float(x) % 360 for x in values if math.isfinite(x)]
    if not values:
        return math.nan
    if len(values) == 1:
        return values[0]
    a, b = values
    delta = (b - a) % 360
    if math.isclose(delta, 180, rel_tol=0, abs_tol=1e-12):
        return a
    if delta > 180:
        delta -= 360
    return (a + delta / 2) % 360


def _track_median(row):
    values = [float(x) % 360 for x in row if math.isfinite(x)]
    if not values:
        return math.nan
    ordered = sorted(values)
    gaps = [((ordered[(i + 1) % len(ordered)] - x) % 360)
            for i, x in enumerate(ordered)]
    if len(ordered) == 1 or ordered[0] == ordered[-1]:
        return ordered[0]
    largest = max(gaps)
    candidates = [ordered[(i + 1) % len(ordered)] for i, gap in enumerate(gaps)
                  if math.isclose(gap, largest, rel_tol=0, abs_tol=1e-12)]
    start = min(candidates, key=lambda x: (x - values[0]) % 360)
    unwrapped = sorted((x - start) % 360 for x in values)
    n = len(unwrapped)
    result = unwrapped[n // 2] if n % 2 else (unwrapped[n // 2 - 1] + unwrapped[n // 2]) / 2
    return (start + result) % 360


def check(b, past, nxt, mid):
    """Assert circular directions and missing masks agree to 1e-8 degrees."""
    b = np.asarray(b, dtype=float)
    if b.ndim != 2 or b.shape[1] != 30:
        raise ValueError('b must have shape (tracks, 30)')
    expected_past = np.full(b.shape, np.nan)
    expected_next = np.full(b.shape, np.nan)
    for i, row in enumerate(b):
        for m in range(30):
            expected_past[i, m] = _midpoint([row[j] for j in (m - 2, m - 1) if 0 <= j < 30])
            expected_next[i, m] = _midpoint([row[j] for j in (m + 1, m + 2) if 0 <= j < 30])
    expected_mid = np.array([_track_median(row) for row in b])
    for name, actual, expected in (("past", past, expected_past), ("nxt", nxt, expected_next), ("mid", mid, expected_mid)):
        actual = np.asarray(actual, dtype=float)
        if actual.shape != expected.shape:
            raise AssertionError(f'{name}: shape {actual.shape} != {expected.shape}')
        if not np.array_equal(np.isfinite(actual), np.isfinite(expected)):
            raise AssertionError(f'{name}: missing mask differs')
        good = np.isfinite(expected)
        difference = np.abs((actual[good] - expected[good] + 180) % 360 - 180)
        if np.any(difference > 1e-8):
            raise AssertionError(f'{name}: maximum circular difference {difference.max()} degrees')
    return True


def keys(mid, past_v, next_v, rec):
    """Return eligible (target, minute, source) links, with no hour controls."""
    mid = np.asarray(mid, dtype=float)
    past_v = np.asarray(past_v, dtype=float)
    next_v = np.asarray(next_v, dtype=float)
    rec = np.asarray(rec)
    if mid.ndim != 1 or past_v.ndim != 2 or past_v.shape != next_v.shape or past_v.shape[0] != len(mid) or rec.shape != mid.shape:
        raise ValueError('incompatible input shapes')
    out = set()
    for i in range(len(mid)):
        if not math.isfinite(mid[i]):
            continue
        for j in range(len(mid)):
            if i == j or rec[i] != rec[j] or not math.isfinite(mid[j]):
                continue
            separation = abs((mid[j] - mid[i] + 180) % 360 - 180)
            if round(separation, 10) < 15:
                continue
            for m in range(past_v.shape[1]):
                if math.isfinite(past_v[i, m]) and math.isfinite(next_v[i, m]) and math.isfinite(past_v[j, m]):
                    out.add((i, m, j))
    return out
