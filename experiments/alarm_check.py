"""Independent, deliberately direct reference for the DW-02 alarm definition."""
import math
import numpy as np


def reference(z, c):
    """Return fully scored issue seconds mapped to (surface start, hit).

    z is already cropped to release and has one depth sample per second;
    c contains sorted, unique nonwearer onset times in seconds.
    """
    z = np.asarray(z, dtype=float)
    c = np.asarray(c, dtype=float)
    if z.ndim != 1 or c.ndim != 1:
        raise ValueError("z and c must be one-dimensional")
    if np.isinf(z).any():
        raise ValueError("missing pressure must be NaN")
    if (not np.isfinite(c).all() or np.any(c < 0) or
            np.any(c >= len(z)) or np.any(np.diff(c) <= 0)):
        raise ValueError("onsets must be sorted, unique and within the grid")

    def outcome(issue):
        # The issue itself and every second through issue + 900 are needed.
        if issue + 900 >= len(z) or not np.isfinite(z[issue:issue + 901]).all():
            return None
        for crossing in range(issue + 1, issue + 301):
            if z[crossing - 1] < 10 <= z[crossing]:
                for second in range(crossing, crossing + 601):
                    if z[second] < 10:
                        break
                    if z[second] >= 200:
                        return True
        return False

    result = {}
    active_start = None
    deep_reached = False
    timer = None
    onset_index = 0
    for t, depth in enumerate(z):
        if not np.isfinite(depth):
            active_start = None
            deep_reached = False
            timer = None
        elif depth >= 10:
            if depth >= 200:
                deep_reached = True
                active_start = None
                timer = None
        else:
            if deep_reached:
                active_start = t
                timer = None
            deep_reached = False

        # Onsets exactly at t reset a timer before the issue at t.
        while onset_index < len(c) and c[onset_index] == t:
            if active_start is not None:
                timer = math.ceil(c[onset_index] + 300)
            onset_index += 1

        if timer == t:
            if active_start is not None and np.isfinite(depth) and depth < 10:
                hit = outcome(t)
                if hit is not None:
                    result[t] = (active_start, hit)
            timer = None

        # Fractional starts use the pressure and active state at floor(start).
        while onset_index < len(c) and c[onset_index] < t + 1:
            if active_start is not None:
                timer = math.ceil(c[onset_index] + 300)
            onset_index += 1
    return result
