"""Clayoquot current aggregates and repeated-measurement checks."""
import csv
from collections import Counter, defaultdict
from datetime import timezone
from hashlib import sha1
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacific_current as pc
from dne_verify import check


def totals(files, runs, path):
    blob = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob %d\0" % len(blob) + blob).hexdigest() == "ba4d65e51f002895ecc42325c3262d045c35d1f2"
    lines = [line.split() for line in blob.decode().splitlines() if line.startswith("2024")]
    assert len(lines) == len(runs) == 16
    prepared = []
    n = 0
    for run, line in zip(runs, lines):
        keys = sorted({(rec, k) for rec, i, j, *_ in run for k in (i, j)})
        assert len(keys) == int(line[1])
        assert min(pc.date(rec) for rec, _ in keys).strftime("%Y%m%d") == line[0]
        n += len(keys)
        tracks = [files[rec][k] for rec, k in keys]
        t = np.radians([93 + t[:, 1].mean() for t in tracks])
        z, b = np.array([pc.rate(x) for x in tracks]).T
        design = np.column_stack([np.cos(t), -np.sin(t)])
        mag = np.linalg.norm(np.linalg.lstsq(design, z, rcond=None)[0])
        assert abs(mag * len(keys) - float(line[4])) <= .000501
        assert abs(np.median(abs(b)) * len(keys) - float(line[6])) <= .000501
        assert line[3] in ("near", "-")
        prepared.append((int(line[3] == "near"), *line[4:7]))
    assert n == 165
    print("16 runs, 165 tracks, matching first dates, direction weights and heard masses")
    intervals = check(prepared)
    print("full near and size intervals", *(f"{v:.8f}" for v in intervals[0]))
    assert intervals[0][1] <= .5
    switches, unresolved = [], 0
    for line, (low, high, small, large) in zip(lines, intervals[1:]):
        if low > .5 and small >= .5:
            switches.append(line[0])
            print("switch", line[0], *(f"{v:.8f}" for v in (low, high, small, large)))
        elif not (high <= .5 or large < .5):
            unresolved += 1
    print("joint switches", len(switches), "undecided", unresolved)
    print("minimum omitted-panel size lower bound %.8f" % min(r[2] for r in intervals[1:]))


def regressions(files, runs):
    rows = []
    for run in runs:
        for rec, i, j, ni, nj, _ in run:
            a, b = files[rec][i], files[rec][j]
            start, end = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
            for idx, name in [(j, nj), (i, ni)]:
                track = files[rec][idx]
                which = np.flatnonzero((track[:, 0] >= start) & (track[:, 0] <= end))
                sec, bearing = track[which].T
                centered = (sec - sec.mean()) / 60
                drift = centered @ bearing / (centered @ centered)
                resid = bearing - bearing.mean() - centered * drift
                error = np.sqrt(2 * max(resid @ resid / (len(sec) - 2), .0025) /
                                (centered @ centered))
                key = (rec, idx, tuple(which))
                angle = np.radians(93 + bearing.mean())
                rows.append((key, name, angle, error, drift, centered / np.linalg.norm(centered)))
    return rows


def likeness(c, z):
    v = np.clip(z, -3, 3)
    y = c * v[..., ::2] * v[..., 1::2]
    return y.sum(axis=-1) / abs(y).sum(axis=-1)


def geometry(rows, show=False):
    first, names, regressions_by_track = {}, {}, defaultdict(set)
    for i, (key, name, angle, error, drift, _) in enumerate(rows):
        j = first.setdefault(key, i)
        assert rows[j][1:5] == (name, angle, error, drift)
        names.setdefault(name, len(names))
        regressions_by_track[key[:2]].add(key[2])
    a, e, d = np.array([row[2:5] for row in rows]).T
    c = np.cos(a[::2] - a[1::2])
    observed = likeness(c, d / e)
    assert (len(rows), len(names), round(float(observed), 2)) == (262, 76, .25)
    indices = np.array([first[row[0]] for row in rows])
    if show:
        mult = Counter(row[0] for row in rows)
        partial = sum(bool(set(x).intersection(y)) for group in regressions_by_track.values()
                      for x, y in combinations(group, 2))
        touched = sum(any(mult[r[0]] > 1 for r in rows[i:i+2]) for i in range(0, len(rows), 2))
        print("131 pairs, 76 linked names, 262 slope appearances, score %.8f" % observed)
        print("track occurrences", len(regressions_by_track), "distinct regressions", len(first))
        print("repeated keys", sum(v > 1 for v in mult.values()), "extra copies", len(rows)-len(first))
        print("pairs touched", touched, "distinct overlapping regression pairs", partial)
        print("multiplicity and count", sorted(Counter(mult.values()).items()))
    return c, a, e, d, observed, indices, np.array([names[row[1]] for row in rows])


def compare(rows, local=None):
    c, a, error, drift, observed, first, names = geometry(rows)
    side = np.zeros(len(rows))
    if local is not None:
        with open(local, newline="") as stream:
            water = {int(t): (float(u), float(v)) for t, u, v in csv.reader(stream)}
        for j, row in enumerate(rows):
            hour = int(pc.date(row[0][0]).replace(tzinfo=timezone.utc).timestamp() // 3600)
            u, v = water[hour]
            side[j] = u * np.cos(a[j]) - v * np.sin(a[j])
        assert np.all(np.isfinite(side))
    rng = np.random.default_rng(7701)
    way = rng.uniform(0, 2*np.pi, size=(4000, 1+names.max()))
    # Speed 1 m/s. Range chosen using all noiseless simulated transverse speeds.
    transverse = side + np.sin(way[:, names] - a)
    observed_median = np.median(abs(drift))
    km = np.degrees(np.median(abs(transverse))) * 60 / observed_median / 1000
    predicted = np.degrees(transverse) * 60 / (km * 1000) / error
    assert np.allclose(predicted[:, first], predicted)
    random = rng.normal(size=predicted.shape)
    shared = random[:, first]
    points, point_noise = {}, np.zeros_like(random)
    for j, (key, *_, coeff) in enumerate(rows):
        assert abs(coeff @ coeff - 1) < 1e-12
        for i, val in zip(key[2], coeff):
            k = key[:2] + (i,)
            if k not in points:
                points[k] = rng.normal(size=len(random))
            point_noise[:, j] += val * points[k]
    assert np.array_equal(point_noise, point_noise[:, first])
    dupe = np.flatnonzero(first != np.arange(len(rows)))
    print("current", "local" if local is not None else "zero", "speed 1 m/s, 4000 worlds")
    print("range km %.6f observed median abs drift %.6f" % (km, observed_median))
    print("method / low median high / tail / copy sign disagreement / median abs noisy drift")
    for name, eps in [("fresh", random), ("once", shared), ("points", point_noise)]:
        z = predicted + eps
        score = likeness(c, z)
        hit = (score >= observed).astype(float)
        signs = np.sign(z[:, dupe]) != np.sign(z[:, first[dupe]])
        lo, m, hi = np.percentile(score, [2.5, 50, 97.5])
        print(name, *(f"{v:.6f}" for v in (lo, m, hi, hit.mean(),
              signs.mean() if len(dupe) else np.nan, np.median(abs(z * error)))))
        if name == "fresh":
            base, median = hit, m
        else:
            diff = hit - base
            se = diff.std(ddof=1) / np.sqrt(len(diff))
            notable = abs(m - median) >= .02 or (abs(diff.mean()) >= .02 and
                                                 abs(diff.mean()) > 2*se)
            print("paired tail difference %.6f SE %.6f notable %s" % (diff.mean(), se, notable))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    mode, path, runs_txt, *extra = sys.argv[1:]
    files = {rec: v for rec, v in pc.load(Path(path)).items() if pc.site(rec) == "CQSH"}
    runs = pc.grouped(files)
    if mode == "totals":
        totals(files, runs, Path(runs_txt))
    elif mode == "repeats":
        geometry(regressions(files, runs), True)
    elif mode == "simulate":
        compare(regressions(files, runs))
    elif mode == "local":
        local, = extra
        compare(regressions(files, runs), local)
    else:
        raise ValueError("choose totals, repeats, simulate or local")
