"""FL247. Next-minute support at all eligible acoustic issues."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
import gzip
from hashlib import sha256
from io import StringIO
from math import atan2, cos, degrees, hypot, isfinite, log, radians, sin
from pathlib import Path
from statistics import median
import subprocess

import numpy as np

ARCHIVE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PINS = "35b3dcfb033bd487482f89b2e0e712b23238a5d0"
SITES = ("BACNH", "CBCH", "CQSH", "KEMFH")


def tracks():
    files = subprocess.check_output(["git", "cat-file", "blob", PINS]).decode().splitlines()
    index = [r.split() for r in files if r and not r.startswith("#")]
    assert len(index) == len({p for h, p in index}) == 31
    states, data = {}, defaultdict(dict)
    for sha, name in index:
        site = Path(name).name.split("-")[1]
        assert site in SITES
        raw = subprocess.check_output(["git", "show", ARCHIVE+":"+name])
        assert sha256(raw).hexdigest() == sha
        for r in csv.DictReader(StringIO(gzip.decompress(raw).decode())):
            key = site, r["stretch"], int(r["track"])
            assert states.setdefault(key, r["what"]) == r["what"]
            t = round(float(r["second"])*1000)
            if states[key] != "kept" or not 0 <= t < 600000:
                continue
            values = float(r["bearing"]), int(r["misfit"])
            assert isfinite(values[0])
            if data[key].setdefault(t, values) != values:
                data[key][t] = None
    result = defaultdict(dict)
    for (site, stamp, channel), rows in data.items():
        windows = [[] for _ in range(10)]
        for t, values in sorted(rows.items()):
            if values is not None:
                windows[t//60000].append((t, *values))
        result[site, stamp][channel] = windows
    return result


def thin(rows):
    marks, next_time = [], -1
    for row in rows:
        if row[0] >= next_time:
            marks.append(row)
            next_time = row[0]+120
    times = [v[0] for v in rows]
    j, replay = 0, []
    while j < len(times):
        replay.append(times[j])
        j = bisect_left(times, times[j]+120, j+1)
    assert replay == [v[0] for v in marks]
    return marks


def wrap(x):
    return (x+180) % 360-180


def angle(rows):
    z = sum(complex(cos(radians(b)), sin(radians(b))) for t, b, m in rows)
    if abs(z) <= len(rows)*1e-12:
        return None
    center = degrees(atan2(z.imag, z.real))
    y = [wrap(b-center) for t, b, m in rows]
    return wrap(center+median(y)), y


def history(rows):
    fit = angle(rows)
    if fit is None:
        return
    direction, y = fit
    t = np.array([t for t, b, m in rows], float)
    t = (t-t.mean())/60000
    slope = float(t@(np.array(y)-np.mean(y))/(t@t))
    e = np.array(y)-slope*t
    inconsistency = abs(float(np.median(e[::2])-np.median(e[1::2])))
    return direction, inconsistency, abs(slope), median(abs(v[2]) for v in rows), log(len(rows))


def overlap(left, right):
    a, b = [np.array([v[0] for v in seq], dtype=np.int64) for seq in (left, right)]
    dt = b[:, None]-a[None, :]
    indices = (dt[np.abs(dt) <= 8000]+10)//20+400
    peak = np.convolve(np.bincount(indices, minlength=801), [1, 1, 1]).max()
    return 5*peak >= 2*min(len(a), len(b))


@dataclass
class Issue:
    site: str
    stamp: str
    target: int
    cut: int
    donor: int
    x: tuple
    cues: tuple
    n: int
    y: float | None
    run: str = ""


def issue(block, thins, site, stamp, target, j):
    before = [j-2, j-1]
    u = [thins[target][a] for a in before]
    if min(map(len, u)) < 12:
        return
    h = [history(v) for v in u]
    if None in h:
        return
    mask = set()
    for a in before:
        for t, b, m in block[target][a]:
            mask.update(range(t-20, t+21))
    best = None
    for donor in sorted(block):
        if donor == target:
            continue
        candidate = [thins[donor][a] for a in before]
        kept = [[v for v in seq if v[0] not in mask] for seq in candidate]
        strength = min(map(len, kept))
        if strength < 12 or (best is not None and strength <= best[0]):
            continue
        angles = [angle(seq) for seq in kept]
        if None in angles or min(abs(wrap(p[0]-b[0])) for p, b in zip(h, angles)) < 15:
            continue
        if any(overlap(x, y) for x, y in zip(u, candidate)):
            continue
        best = strength, donor, kept, angles
    if best is None:
        return
    _, donor, kept, angles = best
    x = [z for f in h for z in f[1:]]
    for a, b in zip(h, angles):
        for d in [a[0], b[0]]:
            x += [sin(radians(d)), cos(radians(d))]
    x += [log(len(seq)) for seq in kept]+[int(site == s) for s in SITES]
    cues = tuple(median(abs(v[2]) for v in seq) for seq in kept)
    future = thins[target][j]
    out = history(future) if len(future) >= 12 else None
    if len(future) >= 12:
        assert out is not None
    return Issue(site, stamp, target, j, donor, tuple(x), cues, len(future),
                 None if out is None else out[1])


def roster():
    issues = []
    for (site, stamp), block in sorted(tracks().items()):
        reduced = {k: [thin(v) for v in bins] for k, bins in block.items()}
        for j in (2, 4, 6, 8):
            for k in sorted(block):
                item = issue(block, reduced, site, stamp, k, j)
                if item:
                    issues.append(item)
    runs, last = {}, None
    for s in sorted({r.stamp[:8] for r in issues}):
        day = date(int(s[:4]), int(s[4:6]), int(s[6:]))
        if last is None or (day-last).days > 1:
            group = s
        runs[s] = group
        last = day
    for r in issues:
        r.run = runs[r.stamp[:8]]
    return issues


def fit(train, test, cols, label):
    sizes = Counter(r.run for r in train)
    w = np.array([1/sizes[r.run] for r in train])
    xy = np.array([r.x+tuple(r.cues[i] for i in cols) for r in train+test])
    n = len(train)
    mu = np.average(xy[:n], weights=w, axis=0)
    scale = np.sqrt(np.average((xy[:n]-mu)**2, weights=w, axis=0))
    usable = (np.ptp(xy[:n], axis=0) != 0) & (scale > 0)
    X = (xy[:, usable]-mu[usable])/scale[usable]
    y = np.array([label(r) for r in train], float)
    avg = np.average(y, weights=w)
    z = X[:n]*np.sqrt(w[:, None])
    u = (y-avg)*np.sqrt(w)
    identity = np.eye(z.shape[1])
    b = np.linalg.solve(z.T@z+identity, z.T@u)
    aug = np.linalg.lstsq(np.vstack([z, identity]), np.r_[u, np.zeros(len(b))], rcond=None)[0]
    assert np.max(np.abs(b-aug)) < 1e-10
    return avg+X[n:]@b, float(b[-1]) if usable[-1] else 0.


def folds(rows):
    for run in sorted({r.run for r in rows}):
        yield [r for r in rows if r.run != run], [r for r in rows if r.run == run]


def parent(rows):
    seen = [r for r in rows if r.y is not None]
    count = len(rows), len(seen), len({r.run for r in seen})
    print("issues measured original_runs", *count)
    assert count == (953, 835, 30)
    losses, signs = [], Counter()
    for train, test in folds(seen):
        b, _ = fit(train, test, (), lambda r: r.y)
        p, slope = fit(train, test, (1,), lambda r: r.y)
        signs[int(np.sign(slope))] += 1
        f = b if slope < 0 else p
        assert np.max(abs(np.maximum(0, b)-np.maximum(0, f))) < 1e-10
        losses.append(np.mean(np.abs(np.maximum(0, b)-[r.y for r in test])))
    print("original MAE %.9f, unconstrained slopes negative zero positive" % np.mean(losses),
          signs[-1], signs[0], signs[1])
    assert abs(np.mean(losses)-.100838) <= .00000051


def missing(r):
    return int(r.n < 12)


def aggregate(rows, losses):
    groups = defaultdict(list)
    for r, v in zip(rows, losses, strict=True):
        groups[r.run].append(v)
    return np.array([np.mean(v, axis=0) for _, v in sorted(groups.items())])


def fmt(v):
    return " ".join("%.9f" % x for x in v)


def panel(name, data):
    rows, costs, slopes = [], [], []
    for train, test in folds(data):
        pred = []
        for cols in ((), (0,), (1,), (0, 1)):
            y, slope = fit(train, test, cols, missing)
            pred.append(np.clip(y, 0, 1))
        slopes.append(slope)
        costs.extend((np.stack(pred, axis=1)-np.array([missing(r) for r in test])[:, None])**2)
        rows.extend(test)
    runs = aggregate(rows, costs)
    gain = runs[:, 1]-runs[:, 3]
    omit = (gain.sum()-gain)/(len(gain)-1)
    print(name, "issues missing runs loss_runs", len(rows), sum(map(missing, rows)),
          len(runs), len({r.run for r in rows if missing(r)}))
    print(name, "H O R OR", fmt(np.mean(runs, axis=0)))
    print(name, "O-OR min_omit max_omit median_slope", fmt([gain.mean(), min(omit),
          max(omit), median(slopes)]), "runs_won", int(sum(gain > 0)))
    for site in SITES:
        idx = [i for i, r in enumerate(rows) if r.site == site]
        if not idx:
            continue
        site_rows = [rows[i] for i in idx]
        site_errors = aggregate(site_rows, [costs[i] for i in idx])
        print(name, site, len(idx), sum(map(missing, site_rows)), fmt(np.mean(site_errors, axis=0)))


def main():
    rows = roster()
    parent(rows)
    panel("all", rows)
    first = {}
    for r in rows:
        first.setdefault((r.site, r.stamp, r.target), r)
    panel("first", list(first.values()))


if __name__ == "__main__":
    main()
