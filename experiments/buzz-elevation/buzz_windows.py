"""Independent reconstruction of issued MAIN forecasts; timestamps are milliseconds."""
import numpy as np

MIN = 60_000
MAIN = ("182a 182b", "186a 186b", "199a 199b 199c", "244a 245a", "255b 255c", "259a 259b")


def reconstruct(tracks, shift=0):
    """Map (caller, recipient, issue time) to selection and observation details."""
    result = {}
    for group in MAIN:
        keys = group.split()
        for a, b in zip(keys, keys[1:] + keys[:1]):
            ends = {key: np.asarray(tracks[key].end) + (shift if key == a else 0)
                    for key in keys}
            for key in keys:
                grid = ends[key]
                if len(grid) and np.any(np.diff(grid) != MIN):
                    raise ValueError(f"nonregular minute grid: {key}")
            A, B = tracks[a], tracks[b]
            ae, be = ends[a], ends[b]
            abuzz = np.asarray(A.buzz) + np.array([shift, shift, 0])
            bbuzz = np.asarray(B.buzz)
            for i, t in enumerate(be):
                # Every member of a group participates in session and sonar screens.
                invalid = False
                for key in keys:
                    x, clock = tracks[key], ends[key]
                    through = clock <= t
                    if not np.asarray(x.baseline)[through].all():
                        invalid = True
                        break
                    if np.asarray(x.sonar)[through & (clock >= t - 60 * MIN)].any():
                        invalid = True
                        break
                if invalid or not len(ae):
                    continue
                j = int((int(t) - 15000 - int(ae[0])) // MIN)
                if j < 0:
                    continue
                j = min(j, len(ae) - 1)
                if t - ae[j] >= 75000:
                    continue
                good = True
                for x, clock, idx in ((B, be, i), (A, ae, j)):
                    if (idx < 4 or clock[idx] - clock[idx - 4] != 4 * MIN
                            or not np.asarray(x.audited)[idx - 4:idx + 1].all()
                            or not np.isfinite([x.h[idx - 4:idx + 1],
                                                x.p[idx - 4:idx + 1],
                                                x.z[idx - 4:idx + 1]]).all()
                            or x.z[idx] < 100 or abs(x.p[idx]) > np.pi / 3):
                        good = False
                        break
                if not good:
                    continue
                u = ae[j]
                age = u - abuzz[:, 1]
                recent = (age >= 0) & (age < MIN)
                older = (age >= 3 * MIN) & (age < 4 * MIN)
                if bool(recent.any()) == bool(older.any()):
                    continue
                selected = abuzz[recent | older]
                past = bbuzz[bbuzz[:, 1] <= t]
                if any(np.any((np.abs(past[:, 0] - start) <= 1000)
                              & (np.abs(past[:, 1] - end) <= 1000))
                       for start, end, _ in selected):
                    continue
                if i + 1 == len(be) or be[i + 1] != t + MIN:
                    status = "absent"
                else:
                    status = "graded"
                    for key in keys:
                        clock, x = ends[key], tracks[key]
                        future = (clock > t) & (clock < t + 2 * MIN)
                        if not np.asarray(x.baseline)[future].all():
                            status = "session"
                            break
                        if np.asarray(x.sonar)[future].any():
                            status = "sonar"
                            break
                    if status == "graded" and not B.audited[i + 1]:
                        status = "audit"
                    if status == "graded" and not np.isfinite(B.h[i + 1]):
                        status = "missing"
                pitch = float(B.p[i + 1]) if status == "graded" and np.isfinite(B.p[i + 1]) else None
                count = int(np.sum(t - past[:, 1] < MIN))
                key = (a, b, int(t))
                if key in result:
                    raise ValueError(f"duplicate issue key: {key}")
                result[key] = (bool(recent.any()), tuple(sorted(int(v) for v in selected[:, 2])),
                               int(u), status, pitch, count, int(np.sign(B.z[i] - A.z[j])))
    return result
