"""Independent fractional-clock selection for fully graded pair observations."""
import numpy as np

MIN = 60000


def graded(tracks, group):
    keys = group.split()
    result = {}
    for a, b in zip(keys, keys[1:] + keys[:1]):
        A, B = tracks[a], tracks[b]
        ae, be = np.asarray(A.end), np.asarray(B.end)
        for key in keys:
            clock = np.asarray(tracks[key].end)
            if len(clock) and np.any(np.diff(clock) != MIN):
                raise ValueError(f"nonregular minute grid: {key}")
        if not len(ae) or not len(be):
            continue
        abuzz, bbuzz = np.asarray(A.buzz), np.asarray(B.buzz)
        # Extrapolating the clock back before index zero preserves older candidates.
        first = np.ceil((abuzz[:, 1] - ae[0]) / MIN).astype(np.int64)
        candidates = set()
        for j in np.concatenate((first, first + 3)):
            j = int(j)
            if 0 <= j < len(ae):
                lo = int(np.searchsorted(be, ae[j] + 15000, side="left"))
                hi = int(np.searchsorted(be, ae[j] + 75000, side="left"))
                candidates.update((i, j) for i in range(lo, hi))
        for i, j in sorted(candidates):
            t, u = be[i], ae[j]
            if any(not np.asarray(tracks[k].baseline)[np.asarray(tracks[k].end) <= t].all()
                   or np.asarray(tracks[k].sonar)[(np.asarray(tracks[k].end) >= t - 60 * MIN)
                                                  & (np.asarray(tracks[k].end) <= t)].any()
                   for k in keys):
                continue
            ok = True
            for x, idx in ((B, i), (A, j)):
                if (idx < 4 or not np.asarray(x.audited)[idx-4:idx+1].all()
                    or not np.isfinite([x.h[idx-4:idx+1], x.p[idx-4:idx+1],
                                        x.z[idx-4:idx+1]]).all()
                    or x.z[idx] < 100 or abs(x.p[idx]) > np.pi / 3):
                    ok = False
                    break
            if not ok:
                continue
            age = u - abuzz[:, 1]
            recent = (age >= 0) & (age < MIN)
            older = (age >= 3 * MIN) & (age < 4 * MIN)
            if bool(recent.any()) == bool(older.any()):
                continue
            chosen = abuzz[recent | older]
            past = bbuzz[bbuzz[:, 1] <= t]
            if any(np.any((np.abs(past[:, 0] - start) <= 1000)
                          & (np.abs(past[:, 1] - end) <= 1000))
                   for start, end, _ in chosen):
                continue
            if i + 1 >= len(be) or be[i+1] != t + MIN:
                continue
            # Order is material: observe checks each track's session then sonar.
            post_ok = True
            for k in keys:
                x, clock = tracks[k], np.asarray(tracks[k].end)
                mask = (clock > t) & (clock < t + 2 * MIN)
                if not np.asarray(x.baseline)[mask].all() or np.asarray(x.sonar)[mask].any():
                    post_ok = False
                    break
            if not post_ok or not B.audited[i+1] or not np.isfinite(B.h[i+1]) or not np.isfinite(B.p[i+1]):
                continue
            key = (a, b, int(i))
            if key in result:
                raise ValueError(f"duplicate issue: {key}")
            result[key] = (bool(recent.any()), int(np.sign(B.z[i] - A.z[j])),
                           int(j), tuple(sorted(int(x) for x in chosen[:, 2])))
    return result
