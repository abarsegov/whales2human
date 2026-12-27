"""Reconstruct the two pulse-specific T-2331 comparisons and keep forecast minutes paired."""
import csv
import gzip
import math
import sys
from collections import Counter
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import phm_verify as independent

FILES = {"2022": ("sides-", "aeon1"), "2023": ("", "aeon1-nec"), "2024": ("last-", "aeon1-nec")}


def rows(path):
    with (gzip.open if path.endswith(".gz") else open)(ROOT / path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def key(r):
    return r["recording"], int(float(r["whale"]))


def bearing(r):
    return r["recording"], round(float(r["bearing"]), 1)


@lru_cache(None)
def parse(s):
    p = [tuple(map(float, x.split("/"))) for x in s.split()]
    valid = [(x, y) for x, y in p if 4.3 < x < 9]
    if not valid or valid[0][1] < max(12, 2 * valid[1][1] if len(valid) > 1 else 0):
        return p, None
    return p, valid[0]


def relation(s, t):
    p, a = parse(s)
    q, b = parse(t)
    val = 0
    if a and b:
        delta = abs(a[0] - b[0])
        if delta < .1:
            val = 1
        elif delta > .3:
            def weak(peaks, main, rival):
                return any(abs(x - rival[0]) < .12 and y >= max(4, .15 * main[1]) for x, y in peaks)
            if not (weak(p, a, b) or weak(q, b, a)):
                val = -1
    assert val == independent.classify(s, t)
    return val


def average(v):
    valid = v[np.isfinite(v)]
    return valid.mean() if len(valid) else np.nan


def timeseries(year):
    records = list(rows(f"leaders/whales-northeast-{year}.csv.gz"))
    pos = {key(r): i for i, r in enumerate(records)}
    assert len(pos) == len(records)
    half = np.full((len(records), 60), np.nan)
    for r in rows(f"leaders/series-northeast-{year}.csv.gz"):
        m = int(r["bin"])
        if int(r["n"]) >= 5 and m < 60:
            half[pos[key(r)], m] = np.log(float(r["interval"]))
    pairs = half.reshape(len(records), 30, 2)
    n = np.isfinite(pairs).sum(2)
    v = np.where(n, np.nansum(pairs, 2) / np.maximum(1, n), np.nan)
    sites, hours = [], []
    for r in records:
        unit, when = r["recording"].split(".")[:2]
        sites.append(r["station_day"][:-8] + unit)
        dt = datetime.strptime(when[:15], "%Y%m%dT%H%M%S")
        hours.append((dt - datetime(2017, 1, 1)).total_seconds() / 3600)
    site, hour = np.array(sites), np.array(hours)
    raw = np.array([average(a) for a in v])
    for i, t in enumerate(hour):
        use = (site == site[i]) & (hour < t - 1e-6) & (hour >= t - 720) & np.isfinite(raw)
        v[i] = np.clip(v[i] - raw[use].mean(), -.7, .7) if use.sum() >= 5 else np.nan
    return records, site, hour, v


def minutes(v):
    for m in range(1, 28):
        last = average(v[max(0, m-2):m])
        future = average(v[m+1:m+3])
        if not np.isfinite(last + future):
            continue
        h = v[max(0, m-4):m]
        times = np.flatnonzero(np.isfinite(h))
        slope = 0.
        if len(times) > 1:
            t = times - times.mean()
            slope = (t @ h[times]) / (t @ t)
        feats = [v[m-1], v[m-2] if m >= 2 else 0, average(v[:m]), slope, last]
        yield m, future, np.nan_to_num(feats)


def make(year, part=None, exact=False):
    prefix, station = FILES[year]
    peaks = {key(r): r["peaks"] for r in rows(f"who/{year}-peaks.csv")}
    links, info = {}, Counter()
    for r in rows(f"aeon/{prefix}pace.csv"):
        if r["station_day"][:-8] == station:
            info["collisions"] += bearing(r) in links
            links[bearing(r)] = key(r)
    records, site, hour, v = timeseries(year)
    stamps = seconds(records, hour) if exact else None
    whole = np.array([average(x) for x in v])
    choices = [links.get(bearing(r)) for r in records]
    info["different_ids"] = sum(k is not None and k != key(r) for k, r in zip(choices, records))
    info["no_link"] = choices.count(None)
    if part is not None:
        choices = list(map(key, records))
    out = {}
    for i, r in enumerate(records):
        if not np.isfinite(whole[i]):
            continue
        lag = hour[i] - hour
        window = in_range(stamps[i] - stamps) if exact else (lag >= 20/60) & (lag <= 1.5)
        keep = (site == site[i]) & window & np.isfinite(whole)
        js = np.flatnonzero(keep)
        if not len(js):
            continue
        end, target = (-1, peaks.get(choices[i], "")) if part is None else part.get((year, key(r)), (math.inf, ""))
        if not math.isfinite(end):
            continue
        earlier = [(records[j]["recording"], whole[j], relation(target, peaks.get(choices[j], ""))) for j in js]
        rec, animal = key(r)
        for m, y, x in minutes(v[i]):
            if end + 1 <= 60*m:
                out[year, rec, animal, m] = (site[i] + rec.split(".")[1][:8], y, x, earlier)
    return out, info


def panel(data, need="MD", shared=False):
    result = {}
    for k, (day, y, x, earlier) in data.items():
        pools = [{rec for rec, v, g in earlier if g == sign} for sign in (1, -1)]
        common = pools[0] & pools[1]
        vals = [[v for rec, v, g in earlier if g == sign and (not shared or rec in common)] for sign in (1, -1)]
        if all(vals["MD".index(l)] for l in need):
            result[k] = (day, y, x, *(np.mean(a) if a else np.nan for a in vals))
    return result


def inputs(sample):
    k = list(sample)
    day, y, x, match, distinct = map(np.array, zip(*sample.values()))
    yr, rec = np.array([s[0] for s in k]), np.array([s[1] for s in k])
    counts = Counter(rec)
    w = np.array([1 / counts[r] for r in rec])
    return yr, rec, day, w, y, x, match, distinct


def predict(z, extra):
    yr, rec, day, w, y, own, match, distinct = z
    x = np.column_stack([own] + [{"M": match, "D": distinct}[s] for s in extra])
    assert np.isfinite(x).all()
    guess = np.empty_like(y)
    for s in FILES:
        train = yr != s
        xtw = x[train].T * w[train]
        coef = np.linalg.solve(xtw @ x[train] + 1e-6*np.eye(x.shape[1]), xtw @ y[train])
        guess[~train] = x[~train] @ coef
    other = independent.check(y, x, yr, rec)
    assert np.max(np.abs(other - guess)) < 1e-8
    return guess


def gains(z, extra, base):
    yr, rec, day, w, y = z[:5]
    diff = w*((y - base)**2 - (y - extra)**2)
    den = w*y**2
    group = np.unique(day, return_inverse=True)[1]
    dx, scale = np.bincount(group, diff), np.bincount(group, den)
    draw = np.random.default_rng(0).integers(len(dx), size=(4000, len(dx)))
    v = 100 * dx[draw].sum(1) / scale[draw].sum(1)
    return (100 * dx.sum() / scale.sum(), *np.percentile(v, [2.5, 97.5])), diff, den, dx, scale


def support(sample):
    c = Counter(year for year, rec in {(k[0], k[1]) for k in sample})
    return len(sample), len({v[0] for v in sample.values()}), [c[s] for s in FILES]


def anchor(data, info):
    print("bearing join", sorted(info.items()))
    for name, expected in [("M", (2103, 186, "2.4 0.4 4.4")), ("D", (2337, 176, "0.5 -0.3 1.5"))]:
        rows = panel(data, name)
        z = inputs(rows)
        stat = gains(z, predict(z, name), predict(z, ""))[0]
        n, d, counts = support(rows)
        result = n, d, " ".join(f"{v:.1f}" for v in stat)
        print("native", name, n, d, counts, "gain and interval", *(f"{v:.6f}" for v in stat))
        assert result == expected, (result, expected)
    joint = panel(data)
    assert joint.keys() == panel(data, "M").keys() & panel(data, "D").keys()
    print("common minutes, recorder-days, recordings by season", *support(joint))


def paired(title, sample):
    n, d, by = support(sample)
    print(title, "minutes", n, "recorder-days", d, "recordings", by)
    if d < 30 or min(by) < 5:
        print("  insufficient support")
        return
    z = inputs(sample)
    guesses = {m: predict(z, m) for m in ["", "M", "D", "MD"]}
    for new, old in [("M", ""), ("D", ""), ("MD", ""), ("MD", "M"), ("M", "D")]:
        stats, diff, den, dx, scale = gains(z, guesses[new], guesses[old])
        deletions = 100*(dx.sum() - dx) / (scale.sum() - scale)
        seasons = [100*diff[z[0] == s].sum()/den[z[0] == s].sum() for s in FILES]
        print(" ", new, "vs", old or "O", *(f"{v:+.6f}" for v in stats),
              "by_season", *(f"{v:+.4f}" for v in seasons),
              "drop_days", *(f"{v:+.4f}" for v in (min(deletions), max(deletions))))
    print("  contrast_gate", bool(stats[0] >= 2 and stats[1] > 0 and min(seasons) > 0 and min(deletions) > 0))


def transition(before, after):
    out = Counter()
    assert after.keys() <= before.keys()
    for k in after:
        x, y = before[k][-1], after[k][-1]
        assert len(x) == len(y)
        for (rec, a, b), (s, c, d) in zip(x, y):
            assert (rec, a) == (s, c)
            if b != d:
                out["switch" if b and d else "gained" if d else "lost"] += 1
    return sorted(out.items())


def challenges(data):
    paired("common_earlier_recording", panel(data, shared=True))
    current = {(r["season"], key(r)): (int(r["to"]), r["peaks"])
               for r in rows("turned/parts.csv.gz")
               if r["season"] in FILES and r["split"] == "time" and r["part"] == "0"}
    full, early = {}, {}
    for year in FILES:
        whole = {(year, key(r)): (-1, r["peaks"]) for r in rows(f"who/{year}-peaks.csv")}
        for r in rows(f"leaders/whales-northeast-{year}.csv.gz"):
            whole.setdefault((year, key(r)), (-1, ""))
        full.update(make(year, whole)[0])
        early.update(make(year, current)[0])
    assert full.keys() == data.keys()
    print("integer-join candidate-minute changes", transition(data, full))
    for need in ("M", "D", "MD"):
        a, b = panel(data, need), panel(full, need)
        changed = sum(not np.allclose(a[k][-2:], b[k][-2:], equal_nan=True) for k in a.keys() & b.keys())
        print(need, "integer lost/gained/value_changes", len(a.keys()-b.keys()), len(b.keys()-a.keys()), changed)
    available = {k: full[k] for k in early}
    print("prefix window available", len(available), "of", len(full), "before peak requirements")
    print("prefix vs integer full candidate-minute changes", transition(available, early))
    for need in ("M", "D", "MD"):
        a, b = panel(available, need), panel(early, need)
        print(need, "full_with_prefix / prefix / retained / lost / gained", len(a), len(b),
              len(a.keys() & b.keys()), len(a.keys()-b.keys()), len(b.keys()-a.keys()))
    paired("whole_given_prefix_time", panel(available))
    paired("prefix", panel(early))


def in_range(lag_seconds):
    return (lag_seconds >= 1200) & (lag_seconds <= 5400)


def seconds(records, hour):
    from calendar import timegm
    from time import strptime

    epoch = timegm((2017, 1, 1, 0, 0, 0))
    t = np.array([timegm(strptime(r["recording"].split(".")[1][:15], "%Y%m%dT%H%M%S"))
                  for r in records]) - epoch
    assert np.array_equal(np.rint(hour * 3600).astype(int), t)
    return t


def clock():
    assert in_range(np.array([1199, 1200, 1201, 5399, 5400, 5401])).tolist() == [
        False, True, True, True, True, False]
    # A recording pair contributes once per start-time combination for the file counts.
    files = {}
    tracks = Counter()
    for y in FILES:
        records, site, hour, v = timeseries(y)
        t = seconds(records, hour)
        valid = np.isfinite(v).any(1)
        names = [r["recording"] for r in records]
        for i in np.flatnonzero(valid):
            if next(minutes(v[i]), None) is None:
                continue
            dt = t[i] - t
            lag = hour[i] - hour
            old = (lag >= 20/60) & (lag <= 1.5)
            new = in_range(dt)
            keep = (site == site[i]) & valid & (dt >= 1199) & (dt <= 5401)
            assert not np.any(keep & (old != new) & (dt != 1200) & (dt != 5400))
            for j in np.flatnonzero(keep):
                tag = (int(dt[j]), bool(old[j]), bool(new[j]))
                k = (y, names[i], names[j])
                assert files.setdefault(k, tag) == tag
                tracks[tag] += 1
    f = Counter(files.values())
    print("seconds float_in exact_in file_pairs track_pairs")
    for d in (1199, 1200, 1201, 5399, 5400, 5401):
        found = [key for key in sorted(f) if key[0] == d]
        if not found:
            print(d, "-", "-", 0, 0)
        for key in found:
            print(*key, f[key], tracks[key])
    for status in (1, 2):
        print(("float", "integer")[status - 1], "files tracks",
              sum(n for k, n in f.items() if k[status]), sum(n for k, n in tracks.items() if k[status]))
    print("changed files tracks", sum(n for k, n in f.items() if k[1] != k[2]),
          sum(n for k, n in tracks.items() if k[1] != k[2]))
    for y in FILES:
        print(y, "exactly 1200 s files and omitted",
              sum(k[0] == y and tag[0] == 1200 for k, tag in files.items()),
              sum(k[0] == y and tag[0] == 1200 and not tag[1] for k, tag in files.items()))


def rescore(original):
    integer, early = {}, {}
    current = {(r["season"], key(r)): (int(r["to"]), r["peaks"])
               for r in rows("turned/parts.csv.gz")
               if r["season"] in FILES and r["split"] == "time" and r["part"] == "0"}
    for y in FILES:
        integer.update(make(y, exact=True)[0])
        early.update(make(y, current, exact=True)[0])
    for label in ("M", "D", "MD"):
        old, new = panel(original, label), panel(integer, label)
        common = new.keys() & old.keys()
        changed = sum(any(abs(a - b) > 1e-12 for a, b in zip(old[k][-2:], new[k][-2:])) for k in common)
        assert not old.keys() - new.keys()
        print(label, "kept added lost changed_mean", len(common), len(new)-len(common), len(old)-len(common), changed)
        if label == "MD":
            continue
        stats = []
        for name, sample in [("float", old), ("seconds", new)]:
            z = inputs(sample)
            score = gains(z, predict(z, label), predict(z, ""))[0]
            print(" ", name, *support(sample), "gain and interval", *(f"{s:+.6f}" for s in score))
            stats.append(score)
        a, b = stats
        hit = abs(a[0]-b[0]) >= .5 or (a[1] <= 0 <= a[2]) != (b[1] <= 0 <= b[2])
        print("  material", bool(hit))
    paired("exact_joint", panel(integer))
    paired("exact_common_earlier_recording", panel(integer, shared=True))
    paired("exact_prefix", panel(early))


if __name__ == "__main__":
    mode, = sys.argv[1:]
    data, audit = {}, Counter()
    for y in FILES:
        sample, counts = make(y)
        data.update(sample)
        audit.update(counts)
    if mode == "anchor":
        anchor(data, audit)
    elif mode == "paired":
        paired("identical", panel(data))
    elif mode == "checks":
        challenges(data)
    elif mode == "clock":
        clock()
    elif mode == "seconds":
        rescore(data)
    else:
        raise SystemExit('unknown mode')
