"""Independent FL65 scored-row recount from the frozen input and prefix APIs."""
import math
from collections import defaultdict

import numpy as np

import inputs
from fl65_prefix import prefix


def recount(args):
    paths, dates, rows, bad = inputs.data(args)
    parent = {d: d for d in set(dates.values())}

    def root(d):
        while parent[d] != d:
            parent[d] = parent[parent[d]]
            d = parent[d]
        return d

    seen = {}
    for tag in sorted(rows):
        for r in rows[tag]:
            name = r.name.strip()
            if not name or name.upper().startswith("UNID"):
                continue
            d = dates[tag]
            if name in seen:
                a, b = root(d), root(seen[name])
                parent[max(a, b)] = min(a, b)
            else:
                seen[name] = d
    blocks = {d: root(d) for d in parent}
    records = {}
    steps = {"sw15_091a": 6432, "sw15_078c": 16346}
    for tag in sorted(paths):
        p, fs, end = inputs.pressure(paths[tag])
        p = p.copy()
        for a, b in inputs.s06.FAULTS.get(inputs.s06.tag_of(paths[tag]), []):
            lo = max(0, round(a * fs) - round(fs))
            hi = round(b * fs) + round(fs) + 1
            p[lo:hi] = np.nan
        full_tag = inputs.s06.tag_of(paths[tag])
        if full_tag == "sw14_106a":
            end = min(end, 30625)
        step = steps.get(full_tag, math.inf)
        ordered = sorted(rows[tag], key=lambda r: (r.end, r.uid))
        by_uid = {r.uid: r for r in ordered}
        for uid, t in prefix(ordered, bad, p, fs, end, step):
            if t + 30 > end or t < step <= t + 30:
                continue
            future = math.floor((t + 30) * fs)
            if future >= len(p) or not math.isfinite(p[future]):
                continue
            newest = by_uid[uid]
            assert newest.name.strip() and not newest.name.strip().upper().startswith("UNID")
            history = [r for r in ordered if newest.end - 30 < r.end < newest.end]
            assert history
            depth = np.array([p[math.floor(s * fs)] for s in range(t - 30, t + 1)])
            x = np.array([depth[-1], depth[-1] - depth[-6],
                          depth[-1] - depth[-16], depth[-1] - depth[0],
                          np.ptp(depth), np.abs(np.diff(depth)).sum(),
                          t - newest.end, newest.duration, newest.n,
                          newest.end - history[-1].end,
                          sum(r.end > newest.end - 5 for r in history),
                          len(history), sum(r.role == 1 for r in history),
                          sum(r.role == 0 for r in history),
                          int(history[-1].role == 0)], dtype=float)
            z = int(newest.role == 0)
            y = float(p[future] - depth[-1])
            clean = not any(r.uid in bad for r in history)
            records[(tag, t)] = (uid, blocks[dates[tag]], x, z, y, clean)

    keys = sorted(records)
    result = {}
    for block in sorted({records[k][1] for k in keys}):
        train = [k for k in keys if records[k][1] != block]
        test = [k for k in keys if records[k][1] == block]
        if not train:
            for k in test:
                uid, b, x, z, y, clean = records[k]
                result[k] = (uid, b, x, z, y, float("nan"), float("nan"), clean)
            continue
        counts = defaultdict(int)
        for tag, _ in train:
            counts[dates[tag]] += 1
        w = np.array([1 / counts[dates[tag]] for tag, _ in train], float)
        w /= w.sum()
        y_train = np.array([records[k][4] for k in train])
        ybar = w @ y_train
        predictions = []
        for full in (False, True):
            def vector(k):
                v = records[k]
                return np.r_[v[2], v[3]] if full else v[2]
            a = np.array([vector(k) for k in train])
            b = np.array([vector(k) for k in test])
            mean = w @ a
            sd = np.sqrt(w @ ((a - mean) ** 2))
            active = sd > 1e-10
            a = (a[:, active] - mean[active]) / sd[active]
            b = (b[:, active] - mean[active]) / sd[active]
            # Solve an augmented least-squares system, independently of the
            # normal-equation ridge calculation.
            design = np.vstack((np.sqrt(w)[:, None] * a,
                                np.sqrt(.25) * np.eye(a.shape[1])))
            target = np.r_[np.sqrt(w) * (y_train - ybar), np.zeros(a.shape[1])]
            coef = np.linalg.lstsq(design, target, rcond=None)[0]
            predictions.append(ybar + b @ coef)
        for i, k in enumerate(test):
            uid, b, x, z, y, clean = records[k]
            result[k] = (uid, b, x, z, y, float(predictions[0][i]),
                         float(predictions[1][i]), clean)
    return result
