"""Retrospective audit of 2024 pooled Pacific bearing drift. No raw audio."""
import csv
from collections import defaultdict
from contextlib import redirect_stdout
from datetime import datetime
from hashlib import sha1
import gzip
from io import StringIO
from itertools import combinations
import math
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cqa_verify import check


def load(path):
    data = path.read_bytes()
    assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == "a77dee877873bebf82db2849c674b95dc36cfcc4"
    traces = defaultdict(list)
    for row in csv.DictReader(StringIO(gzip.decompress(data).decode())):
        rec = row["recording"]
        assert rec.split(".")[1][:8] == row["day"][-8:]
        traces[rec, int(row["whale"])].append((float(row["second"]), float(row["bearing"])))
    files = defaultdict(dict)
    for (rec, i), points in traces.items():
        files[rec][i] = np.array(points)
    return files


def date(rec):
    return datetime.strptime(rec.split(".")[1][:15], "%Y%m%dT%H%M%S")


def site(rec):
    return rec.split(".")[0]


def wrap(x):
    return (x + 180) % 360 - 180


def rate(trace):
    t, b = trace.T
    t = (t - t.mean()) / 60
    z = b - b.mean()
    den = t @ t
    slope = t @ z / den
    residual = z - slope * t
    variance = max(.0025, residual @ residual / (len(trace) - 2))
    return np.clip(slope * np.sqrt(den / (2 * variance)), -3, 3), slope


def chains(files):
    names = {}
    cache = defaultdict(list)
    for rec in sorted(files):
        recent = [u for u in cache[site(rec)] if (date(rec) - date(u[0])).total_seconds() <= 7200]
        angles = {i: trace[:, 1].mean() for i, trace in files[rec].items()}
        candidates = sorted((abs(wrap(a - b)), i, j)
                            for i, a in angles.items() for j, (_, b, _) in enumerate(recent))
        used = set()
        for difference, i, j in candidates:
            if difference <= 30 and j not in used and (rec, i) not in names:
                names[rec, i] = recent[j][2]
                used.add(j)
        cache[site(rec)] = [v for j, v in enumerate(recent) if j not in used]
        for i, angle in angles.items():
            key = names.setdefault((rec, i), (rec, i))
            cache[site(rec)].append((rec, angle, key))
    return names


def grouped(files):
    by_day, names = defaultdict(list), chains(files)
    for rec, traces in files.items():
        for i, j in combinations(sorted(traces), 2):
            a, b = traces[i], traces[j]
            start, stop = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
            if stop - start < 120:
                continue
            p, q = [x[(x[:, 0] >= start) & (x[:, 0] <= stop)] for x in (a, b)]
            if min(len(p), len(q)) < 4:
                continue
            gap = wrap(q[:, 1].mean() - p[:, 1].mean())
            if abs(gap) < 12:
                continue
            value = math.cos(math.radians(gap)) * rate(p)[0] * rate(q)[0]
            by_day[site(rec), date(rec).date()].append(
                (rec, i, j, names[rec, i], names[rec, j], value))
    runs, last = [], None
    for s, day in sorted(by_day):
        if last is None or s != last[0] or (day - last[1]).days > 1:
            runs.append([])
        runs[-1].extend(by_day[s, day])
        last = s, day
    return runs


def series(runs):
    values = np.zeros((len(runs), 2, 2))
    for k, group in enumerate(runs):
        for rec, *_, value in group:
            half = int(date(rec).month >= 7)
            values[k, half] += (value, abs(value))
    return values


def parent_check(path):
    # Audio-only compilation is unavailable in some installations. Fail on
    # any call of a compiled audio routine. No replacement numerical result.
    def unavailable(*args, **kwargs):
        raise RuntimeError("unexpected audio call")
    sys.modules["numba"] = SimpleNamespace(njit=lambda **kwargs: lambda fn: unavailable)
    sys.path.insert(0, str(path.resolve().parent))
    import together
    import recount
    import after
    for name, fn, expected in [
            ("together", lambda: together.score(together.read(path)),
             ["all pairs: +0.21", "0.16%", "430 pairs, 46 runs of dates"]),
            ("recount", lambda: recount.main(path),
             ["score +0.212", "0.25%", "430 pairs of 287 whales in 46 runs"]),
            ("after", lambda: after.main(path),
             ["January to June", "July to December", "+0.27 (", "+0.04 (",
              "315 pairs  31 runs", "115 pairs  16 runs"])]:
        stream = StringIO()
        with redirect_stdout(stream):
            fn()
        result = stream.getvalue()
        for token in expected:
            if token not in result:
                raise ValueError(name, token)
        print("source", name, "checks passed")


def recount_panel(runs, path):
    rng = np.random.default_rng(2)
    total, denom, n, pairs = 0., 0., 0, 0
    turns = np.zeros(10000)
    for run in runs:
        keys = sorted({w for row in run for w in row[3:5]})
        index = {k: j for j, k in enumerate(keys)}
        signs = rng.choice([-1., 1.], size=(10000, len(keys)))
        pairs += len(run)
        n += len(keys)
        for _, _, _, a, b, value in run:
            turns += value * signs[:, index[a]] * signs[:, index[b]]
            total += value
            denom += abs(value)
    hit = int(np.sum(turns >= total - 1e-9))
    print("pairs names runs", pairs, n, len(runs))
    print("score %.9f, tail %d/10000" % (total / denom, hit))
    assert (pairs, n, len(runs), hit, round(total / denom, 3)) == (430, 287, 46, 16, .212)
    dates = [(site(row[0]), date(row[0]).date()) for run in runs for row in run]
    print("pooled dates", min(d for _, d in dates), max(d for _, d in dates))
    print("place-first date extrema in source recount", min(dates)[1], max(dates)[1])
    parent_check(path)



def interval(name, x):
    print("%s %.8f to %.8f" % (name, np.min(x), np.max(x)))


def current(runs, files):
    weights, heard, primary, n = [], [], [], 0
    for run in runs:
        if site(run[0][0]) != "CQSH":
            continue
        keys = sorted({(rec, i) for rec, left, right, *_ in run for i in (left, right)})
        n += len(keys)
        tracks = [files[rec][i] for rec, i in keys]
        rad = np.deg2rad([93 + t[:, 1].mean() for t in tracks])
        design = np.column_stack([np.cos(rad), -np.sin(rad)])
        z, slope = np.array([rate(t) for t in tracks]).T
        p, _, rank, _ = np.linalg.lstsq(design, z, rcond=None)
        assert rank == 2 and np.all(np.isfinite(p))
        weights.append(len(keys) * np.linalg.norm(p))
        heard.append(len(keys) * np.median(abs(slope)))
        primary.append(sum(abs(row[-1]) for row in run))
    print("CQSH runs and paired track occurrences", len(weights), n)
    assert (len(weights), n) == (16, 165)
    w, h, pair = [np.array(x) / sum(x) for x in (weights, heard, primary)]
    assert np.all(w > 0) and np.all(h >= 0) and max(h) < 1
    masks = ((np.arange(2**16)[:, None] >> np.arange(16)) & 1).astype(float)
    share = masks @ w
    valid = (share >= .465 - 1e-12) & (share <= .475 + 1e-12)
    flags, near = masks[valid], share[valid]
    assert len(flags)
    deleted = (near[:, None] - flags * w) / (1 - w)
    candidates = (flags == 0) & (deleted > .5 + 1e-10)
    k = candidates.sum(axis=1)
    slack = np.minimum.reduce([candidates @ (y - .5*(1-h)) - y for y in (.625, .635)])
    guars = int((slack > 1e-9).sum())
    result = (len(flags), int(k.min()), int(k.max()), guars)
    assert result == check(weights, heard)
    print("subsets, min and max crossing deletions, subsets with joint guarantee", *result)
    interval("near share after deleting any run", deleted)
    interval("largest near share after one deletion per subset", deleted.max(axis=1))
    interval("size contradiction margin across subsets", slack)
    interval("using primary pair weights", flags @ pair)
    interval("using equal runs", flags.mean(axis=1))
    interval("size crossover km", np.array([.625, .635]) * 6)
    print("all subsets force some deletion passing both gates", guars == len(flags))

def season(runs):
    z = series(runs)
    present = z[..., 1] > 0
    dates = [date(row[0]) for g in runs for row in g]
    counts = [sum(t.month <= 6 for t in dates), sum(t.month > 6 for t in dates)]
    places = np.array([site(g[0][0]) for g in runs])
    common = [s for s in np.unique(places) if present[places == s].any(axis=0).all()]
    print("half pairs", *counts, "half runs", *present.sum(axis=0),
          "straddling", int(present.all(axis=1).sum()), "sites with both halves", len(common))
    assert counts == [315, 115] and tuple(present.sum(axis=0)) == (31, 16)
    n = len(z)
    draws = np.random.default_rng(7503).exponential(size=(20000, n))
    weights = np.vstack((np.ones(n), 1 - np.eye(n), draws))

    def half_scores(mask):
        x = (weights[:, mask] @ z[mask].reshape(-1, 4)).reshape(-1, 2, 2)
        return np.divide(x[..., 0], x[..., 1], out=np.full_like(x[..., 0], np.nan),
                         where=x[..., 1] > 0)

    def report(label, scores):
        gap = scores[:, 0] - scores[:, 1]
        loo = gap[1:n+1]
        lo, hi = np.quantile(gap[n+1:], [.025, .975])
        print(label, "first %.8f second %.8f gap %.8f" % (*scores[0], gap[0]))
        print("exponential interval %.8f %.8f" % (lo, hi))
        valid = np.isfinite(loo)
        print("omissions losing support", int((~valid).sum()))
        if valid.any():
            interval("defined omission gaps", loo[valid])
        return lo > 0 and valid.all() and np.all(loo > 0)

    pooled = half_scores(np.ones(n, dtype=bool))
    assert tuple(np.round(pooled[0], 2)) == (.27, .04)
    pooled_ok = report("pooled", pooled)
    place_ok = False
    if common:
        balanced = np.mean([half_scores(places == s) for s in common], axis=0)
        place_ok = report("equal common sites", balanced)
    print("seasonal stability gate", bool(len(common) >= 2 and pooled_ok and place_ok))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    mode, path = sys.argv[1], Path(sys.argv[2])
    files = load(path)
    runs = grouped(files)
    if mode == "panel":
        recount_panel(runs, path)
    elif mode == "current":
        current(runs, files)
    elif mode == "season":
        season(runs)
    else:
        raise ValueError("choose panel, current or season")
