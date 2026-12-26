"""Arrival ladders on a flat sea floor: for a whale at range r and depth m, when and from how high each path reaches a recorder on the floor. c(z) from a table."""
import numpy as np

def ladder_table(z, c, H, ranges, depths, paths=8):
    """times (s after a common zero) and heights (deg) of each path: arrays [range, depth, path], nan if there is no such path. paths in the order X, 2F-X, 2F+X, 4F-X ..."""
    zz = np.arange(0, H + 0.5, 1.0); cc = np.interp(zz, z, c)
    th = np.radians(np.r_[np.arange(0.02, 3, 0.02), np.arange(3, 20, 0.05), np.arange(20, 88, 0.25)])
    p = np.cos(th) / cc[-1]
    s = np.sqrt(np.clip(1 - (p[:, None] * cc[None]) ** 2, 0, None))            # sine of the angle at each depth
    dead = np.cumsum((p[:, None] * cc[None] >= 1)[:, ::-1], 1)[:, ::-1] > 0      # above the turning depth
    s[dead] = 0
    ok = ~dead
    dz = np.diff(zz)
    mid = (s[:, 1:] + s[:, :-1]) / 2; cm = (cc[1:] + cc[:-1]) / 2
    both = ok[:, 1:] | ok[:, :-1]                                                # the layer with the turn counts in part
    part = np.where(ok[:, 1:] & ok[:, :-1], 1.0, np.where(both, (1 / p[:, None] - np.minimum(cc[1:], cc[:-1])) / np.maximum(abs(cc[1:] - cc[:-1]), 1e-6), 0)).clip(0, 1)
    dx = np.where(both, part * dz * p[:, None] * cm / np.maximum(mid, 1e-4), 0)
    dt = np.where(both, part * dz / (cm * np.maximum(mid, 1e-4)), 0)
    X = np.concatenate([np.cumsum(dx[:, ::-1], 1)[:, ::-1], np.zeros((len(p), 1))], 1)      # from the floor up to each depth
    T = np.concatenate([np.cumsum(dt[:, ::-1], 1)[:, ::-1], np.zeros((len(p), 1))], 1)
    F, G = X[:, 0], T[:, 0]
    i = np.round(depths).astype(int)
    out = np.full((len(ranges), len(depths), paths), np.nan); high = out.copy()
    for k in range(paths):
        n = 2 * ((k + 1) // 2)
        sg = 1 if k % 2 == 0 else -1
        x = n * F[:, None] + sg * X[:, i]; t = n * G[:, None] + sg * T[:, i]
        x = np.where(ok[:, i], x, np.nan)
        for j in range(len(depths)):
            a, b = x[:-1, j], x[1:, j]
            for q, r in enumerate(ranges):
                f = np.flatnonzero((a - r) * (b - r) <= 0)
                if len(f):
                    f = f[-1]                                                     # the steepest, the regular one
                    w = (r - a[f]) / (b[f] - a[f]) if b[f] != a[f] else 0
                    out[q, j, k] = t[f, j] * (1 - w) + t[f + 1, j] * w
                    high[q, j, k] = np.degrees(th[f] * (1 - w) + th[f + 1] * w)
    return out, high

if __name__ == '__main__':
    r, m, H = np.array([500., 1500, 5000]), np.array([60., 150, 220]), 243.
    T, E = ladder_table(np.array([0, 300.]), np.array([1480, 1480.0001]), H, r, m)
    for a in range(3):
        for b in range(3):
            Z = np.array([H - m[b], H + m[b], 3 * H - m[b], 3 * H + m[b], 5 * H - m[b]]); d = np.hypot(r[a], Z) / 1480
            print(r[a], m[b], ((T[a, b, :5] - T[a, b, 0]) * 1e3).round(2), ((d - d[0]) * 1e3).round(2), E[a, b, :4].round(1), np.degrees(np.arctan2(Z, r[a])).round(1)[:4])
