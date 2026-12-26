import numpy as np


def check_windows(raw, trials):
    """Return midpoint and four offset hit flags for each trial."""
    hits = np.zeros((len(trials), 5), dtype=bool)
    offsets = (0, -0.15, 0.15, -0.30, 0.30)
    for i, (name, rec, track, left, right, bearing) in enumerate(trials):
        t, b = raw[(name, rec)]
        t, b = np.asarray(t), np.asarray(b)
        same_bin = np.floor(t / 30) == np.floor(left / 30)
        angular = np.abs((b - bearing + 180) % 360 - 180)
        for j, offset in enumerate(offsets):
            probe = (left + right) / 2 + offset
            hits[i, j] = np.any(
                same_bin & (np.abs(t - probe) <= 0.05) & (angular <= 10)
            )
    return hits


def average(trials, hits):
    """Average gaps, tracks, files, then dates with equal group weights."""
    hits = np.asarray(hits)
    if hits.shape != (len(trials), 5):
        raise ValueError("hits must have shape (len(trials), 5)")
    tracks = {}
    for trial, row in zip(trials, hits):
        name, rec, track = trial[:3]
        tracks.setdefault((name, rec, track), []).append(row)
    files = {}
    for (name, rec, track), rows in tracks.items():
        files.setdefault((name, rec), []).append(np.mean(rows, axis=0))
    dates = {}
    for (name, rec), rows in files.items():
        dates.setdefault(rec[:8], []).append(np.mean(rows, axis=0))
    if not dates:
        return np.full(5, np.nan)
    return np.mean([np.mean(rows, axis=0) for rows in dates.values()], axis=0)


def check_eligible(grouped):
    """Return eligible gaps, deduplicated by track and exact endpoint times.

    When a gap appears in multiple windows, use its first observed bearing.
    """
    eligible = set()
    for (name, rec, track), forecasts in grouped.items():
        gaps = {}
        for times, bearings in forecasts:
            for left, right in zip(times[:-1], times[1:]):
                bin_number = int(np.floor(left / 30))
                if (np.floor(right / 30) == bin_number
                        and 1.4 <= right - left <= 2.1
                        and bin_number in bearings):
                    gaps.setdefault((left, right), bearings[bin_number])
        if len(gaps) >= 10:
            eligible.update((name, rec, track, left, right, bearing)
                            for (left, right), bearing in gaps.items())
    return eligible
