"""Conditional distance agreement in #4255. Usage: range_matching.py MODE INPUT_DIR."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rrw_verify import check

BLOBS = {"recordings": "0c2ff85ae04a681a96f16c76a9d17ff440b3600b",
         "minutes": "ead357cb0bad45f7287a05cabb2ad3668cd15eb4"}


def read(folder, name):
    raw = (Path(folder) / (name + ".csv")).read_bytes()
    digest = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    if digest != BLOBS[name]:
        raise ValueError("wrong source bytes for " + name)
    return list(csv.DictReader(raw.decode("utf-8").splitlines()))


def limits(m, h):
    def dist(d):
        t = F(3, 2) * d
        return (4 * h * min(430, F(4, 5) * h) - t * t) / (2 * t)

    center, width, guard = m + 1, F(4051, 1000), F(501, 1000)
    assert h > 0 and center > width
    return (max(F(0), dist(center + width) - guard), dist(center - width) + guard,
            F(round(dist(center))))


def panel(folder):
    recordings = {}
    for r in read(folder, "recordings"):
        key = r["recorder"], r["stamp"]
        if r["error"] or key[0][:3] not in ("BLE", "SAV", "WIL"):
            continue
        n = int(r["lines_twice"])
        if n >= 5 and 5 * int(r["turned_twice"]) <= n:
            assert key not in recordings
            recordings[key] = F(r["depth"])
    seen = set()
    minutes, tracks = defaultdict(list), defaultdict(list)
    for r in read(folder, "minutes"):
        rec = r["recorder"], r["stamp"]
        if rec not in recordings:
            continue
        window = (*rec, F(r["mid"]))
        whale = r["whale"]
        assert (window, whale) not in seen
        seen.add((window, whale))
        ref = F(r["range"])
        x = F(r["alone"] or 0)
        chosen = None
        if x > 0:
            lo, hi, proxy = limits(F(r["ms"]), recordings[rec])
            assert lo <= x <= hi and ref > 0
            chosen = lo, hi, x, ref, proxy
            tracks[(*rec, whale)].append(chosen)
        minutes[window].append((ref, chosen))
    keys = sorted(tracks)
    data = [tuple(median(col) for col in zip(*tracks[k])) for k in keys]
    for lo, hi, x, y, _ in data:
        assert lo <= x <= hi and y > 0
    days = list(dict.fromkeys((r, t[:8]) for r, t, _ in keys))
    assert (len(keys), len({k[:2] for k in keys}), len(days)) == (155, 58, 49)
    return keys, days, data, minutes


def samples(keys, days):
    n = len(days)
    picks = np.random.default_rng(0).integers(n, size=(10000, n))
    counts = np.array([np.bincount(row, minlength=n) for row in picks])
    ix = np.array([days.index((r, t[:8])) for r, t, _ in keys])
    weights = np.vstack([np.ones(n), counts, 1 - np.eye(n)])
    return weights[:, ix], counts, ix


def ranks(keys, data, weights, with_bound):
    """Weighted sign sums equal twice the centred midranks before scaling."""
    cross, nx, ny, worst, cap = np.zeros((5, len(weights)))
    for site in sorted({k[0] for k in keys}):
        idx = [i for i, k in enumerate(keys) if k[0] == site]
        w = weights[:, idx]
        n = w.sum(axis=1)
        scale = 2 * (n[:, None] + 1)
        # Exact comparisons for the interval edges and ties.
        lo, hi, x, y, proxy = (np.array(c, dtype=object)
                              for c in zip(*(data[i] for i in idx)))
        sx = np.sign(np.subtract.outer(x if with_bound else proxy,
                                       x if with_bound else proxy)).astype(float)
        sy = np.sign(np.subtract.outer(y, y)).astype(float)
        rx, ry = (w @ sx.T) / scale, (w @ sy.T) / scale
        cross += (w * rx * ry).sum(axis=1)
        nx += (w * rx * rx).sum(axis=1)
        ny += (w * ry * ry).sum(axis=1)
        if with_bound:
            forced = np.greater.outer(lo, hi)
            pessimistic = np.where(forced, 1, np.where(forced.T, -1, -sy))
            worst += (w * (w @ pessimistic.T) / scale * ry).sum(axis=1)
            cap += n * (n - 1) / (12 * (n + 1))
    corr = cross / np.maximum(np.sqrt(nx * ny), 1e-12)
    lower = np.full(len(corr), -1.)
    valid = (worst > 0) & (cap * ny > 0)
    lower[valid] = worst[valid] / np.sqrt(cap[valid] * ny[valid])
    assert np.all(corr >= lower - 1e-12)
    return corr, lower


def summary(values):
    return [values[0], *np.quantile(values[1:10001], [.025, .975])]


def line(label, values):
    print(label, " ".join(f"{v:.8f}" for v in values))


def anchor(keys, data, minutes, w):
    corr, lower = ranks(keys, data, w, True)
    for b in (0, 1, 2, 10000):
        expanded = [(k[0], *row[:4]) for k, row, times in zip(keys, data, w[b])
                    for _ in range(int(times))]
        a, bound = check(expanded)
        assert abs(a - corr[b]) < 1e-12 and abs(bound - lower[b]) < 1e-12
    ratios = np.array([float(x) / 1000 / (float(y) / 1000) for _, _, x, y, _ in data])
    mid = np.array([np.median(np.repeat(ratios, row.astype(int))) for row in w[:10001]])
    within = np.mean((ratios >= 2 / 3) & (ratios <= 1.5))
    printed = [f"{v:.2f}" for v in summary(corr) + summary(mid)] + [f"{100*within:.0f}"]
    print("printed", *printed)
    assert printed == ["0.67", "0.49", "0.77", "1.00", "0.84", "1.24", "57"]
    print("track-recordings 155 recordings 58 recorder-days 49")
    print("eligible track-minutes", sum(map(len, minutes.values())),
          "selected and contained", sum(z is not None for v in minutes.values() for _, z in v))
    print("independent rank and floor checks passed on original and draws 1, 2, 10000")
    line("rank", summary(corr))
    line("median ratio", summary(mid))


def bounds(keys, data, w, counts, days_ix):
    _, lower = ranks(keys, data, w, True)
    a = median(lo / y for lo, _, _, y, _ in data)
    b = median(hi / y for _, hi, _, y, _ in data)
    gate = (min(summary(lower)[:2]) > 1e-8 and
            a > F(2, 3) + 1e-8 and b < F(3, 2) - 1e-8)
    line("floor and draw percentiles", summary(lower))
    line("floor range omitting a day", [lower[10001:].min(), lower[10001:].max()])
    line("panel median ratio bounds", [float(a), float(b)])
    print("both gates guaranteed", gate)
    proxy, _ = ranks(keys, data, w, False)
    line("reference-only rank and draw percentiles", summary(proxy))
    print("reference-only median ratio", f"{float(median(p/y for _, _, _, y, p in data)):.8f}")
    if min(z[-1] for z in data) <= 0:
        print("nonpositive proxy median, skip logs")
        return
    err = np.array([(abs(math.log(x / y)), abs(math.log(p / y)))
                    for _, _, x, y, p in data])
    day = np.array([err[days_ix == i].mean(axis=0) for i in range(counts.shape[1])])
    diff = day[:, 0] - day[:, 1]
    delta = (counts @ diff) / len(diff)
    line("day-balanced absolute log error actual proxy", day.mean(axis=0))
    line("difference and draw percentiles", [diff.mean(), *np.quantile(delta, [.025, .975])])


def simultaneous(minutes):
    pairs, covered, windows, matches = 0, 0, set(), set()
    ties = 0
    bins = defaultdict(lambda: [0, 0, 0, 0])

    def score(a, b):
        return 1 if a < b else .5 if a == b else 0

    for key, rows in minutes.items():
        for (y, a), (z, b) in combinations(rows, 2):
            if y == z:
                ties += 1
                continue
            pairs += 1
            windows.add(key)
            if a is None or b is None:
                continue
            if y > z:
                a, b = b, a
            matches.add(key)
            covered += 1
            label = ("forced correct" if a[1] < b[0] else
                     "forced reversed" if b[1] < a[0] else "overlap")
            entry = bins[label]
            entry[0] += 1
            entry[1] += score(a[2], b[2])
            entry[2] += score(a[4], b[4])
            entry[3] += int(a[2] == b[2])

    for name, count, group in [("all", pairs, windows), ("both selected", covered, matches)]:
        print(name, count, "windows", len(group), "recordings", len({k[:2] for k in group}),
              "days", len({(k[0], k[1][:8]) for k in group}))
    print("equal reference pairs excluded", ties)
    print("class / pairs / actual credit / proxy credit / actual ties")
    for label in ("forced correct", "forced reversed", "overlap"):
        print(label, *bins[label])
    earned = sum(v[1] for v in bins.values())
    if covered:
        line("coverage actual proxy", [covered / pairs, earned / covered,
                                       sum(v[2] for v in bins.values()) / covered])
    if pairs:
        line("all-pair accuracy bounds", [earned / pairs, (earned + pairs - covered) / pairs])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    mode, folder = sys.argv[1:]
    keys, days, data, minutes = panel(folder)
    w, counts, days_ix = samples(keys, days)
    if mode == "anchor":
        anchor(keys, data, minutes, w)
    elif mode == "bounds":
        bounds(keys, data, w, counts, days_ix)
    elif mode == "simultaneous":
        simultaneous(minutes)
    else:
        raise ValueError("expected anchor, bounds or simultaneous")
