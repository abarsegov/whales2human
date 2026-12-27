"""Earlier search pace by angle. Reproduce T-2331, then change the lag comparison only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_hour as P
from phm_verify import check

DEV = ("adeon-2018-2020", "northeast-2022")
TEST = ("escarpment-2017", "adeon-other", "northeast-2023", "northeast-2024", "gulf")
BANDS = [(0, 181), (0, 15), (15, 45), (45, 90), (90, 181)]
PUBLISHED = [
    "22851 487 2.5 1.2 3.8 0.8 4.1", "18642 431 3.9 2.6 5.3 2.2 5.8",
    "14021 323 1.6 0.2 2.9 -0.2 3.3", "7884 207 1.0 -1.7 3.5 -2.6 4.0",
    "6630 184 -0.3 -0.9 0.2 -1.0 0.3"]


def table(name):
    w = {(r["recording"], r["whale"]): r for r in P.rows(f"leaders/whales-{name}.csv.gz")}
    idx = {k: i for i, k in enumerate(w)}
    secs = []
    site = []
    for rec, animal in w:
        unit, t = rec.split(".")[:2]
        date = f"{t[:4]}-{t[4:6]}-{t[6:8]}T{t[9:11]}:{t[11:13]}:{t[13:15]}"
        secs.append(int((np.datetime64(date) - np.datetime64("2017-01-01")) / np.timedelta64(1, "s")))
        site.append(w[rec, animal]["station_day"][:-8] + unit)
    hour = np.array(secs) / 3600
    site = np.array(site)
    data = np.full((len(w), 60), np.nan)
    for row in P.rows(f"leaders/series-{name}.csv.gz"):
        k = int(row["bin"])
        if k < 60 and int(row["n"]) >= 5:
            data[idx[row["recording"], row["whale"]], k] = np.log(float(row["interval"]))
    u = data.reshape(len(w), 30, 2)
    n = np.isfinite(u).sum(2)
    minutes = np.where(n, np.nansum(u, 2) / np.maximum(1, n), np.nan)
    raw = np.array(list(map(P.average, minutes)))
    for i, t in enumerate(hour):
        take = (site == site[i]) & (hour < t-1e-6) & (hour >= t-720) & np.isfinite(raw)
        minutes[i] -= raw[take].mean() if take.sum() >= 5 else np.nan
    return list(w), np.array([float(x["bearing"]) for x in w.values()]), site, np.array(secs), hour, minutes.clip(-.7, .7)


def assemble(exact):
    ans = [{} for _ in BANDS]
    for name in DEV + TEST:
        keys, degrees, site, seconds, hour, v = table(name)
        whole = np.array(list(map(P.average, v)))
        for i in np.flatnonzero(np.isfinite(whole)):
            delta = hour[i] - hour
            ok = (delta >= 20 / 60) & (delta <= 1.5)
            if exact:
                elapsed = seconds[i] - seconds
                correct = P.in_range(elapsed)
                assert np.all((correct == ok) | np.isin(elapsed, [1200, 5400]))
                ok = correct
            earlier = np.flatnonzero(ok & (site[i] == site) & np.isfinite(whole))
            if not len(earlier):
                continue
            history = list(P.minutes(v[i]))
            rec, animal = keys[i]
            day = site[i] + rec.split(".")[1][:8]
            angle = np.abs((degrees[earlier] - degrees[i] + 180) % 360 - 180)
            for dest, (a, b) in zip(ans, BANDS):
                use = earlier[(angle >= a) & (angle < b)]
                if len(use):
                    old = whole[use].mean()
                    for m, y, past in history:
                        dest[name, rec, animal, m] = day, y, past, old
    return ans


def estimate(sample):
    yset = np.array([k[0] for k in sample])
    rec = np.array([k[1] for k in sample])
    day, y, past, old = map(np.array, zip(*sample.values()))
    held = np.isin(yset, TEST)
    _, ix, count = np.unique(rec, return_inverse=True, return_counts=True)
    weights = 1. / count[ix]
    err = []
    for x in (past, np.column_stack([past, old])):
        compare = check(y, x, yset, rec)
        guess = np.zeros(len(y))
        for name in TEST:
            t = yset != name
            a = (x[t] * weights[t, None]).T
            beta = np.linalg.solve(a @ x[t] + 1e-6*np.eye(x.shape[1]), a @ y[t])
            guess[~t] = x[~t] @ beta
        assert np.max(abs(guess[held] - compare[held])) < 1e-8
        err.append((guess[held] - y[held])**2)
    group = np.unique(day[held], return_inverse=True)[1]
    diff = np.bincount(group, weights[held]*(err[0] - err[1]))
    den = np.bincount(group, weights[held]*y[held]**2)
    r = np.random.default_rng(0).integers(len(diff), size=(4000, len(diff)))
    vals = 100 * diff[r].sum(1) / den[r].sum(1)
    return (int(held.sum()), len(diff)), np.r_[100*diff.sum()/den.sum(), np.percentile(vals, [2.5, 97.5, .5, 99.5])]


def print_rows(data, verify):
    estimates = []
    print("bearing_degrees minutes days pp lo95 hi95 lo99 hi99")
    for (a, b), sample, expected in zip(BANDS, data, PUBLISHED):
        counts, metrics = estimate(sample)
        estimates.append(metrics)
        print(f"{a}-{min(180,b)}", *counts, *(f"{v:+.6f}" for v in metrics))
        if verify:
            actual = " ".join([*map(str, counts), *(f"{v:.1f}" for v in metrics)])
            assert actual == expected, (actual, expected)
    return estimates


def compare(old):
    exact = assemble(True)
    previous = [estimate(d)[1] for d in old]
    current = print_rows(exact, False)
    print("degrees added lost altered_earlier_mean change_pp material")
    for band, a, b, p, q in zip(BANDS, old, exact, previous, current):
        left = {k for k in a if k[0] in TEST}
        right = {k for k in b if k[0] in TEST}
        changed = sum(abs(a[k][-1]-b[k][-1]) > 1e-12 for k in left & right)
        material = abs(q[0]-p[0]) >= .5 or ((p[1] <= 0 <= p[2]) != (q[1] <= 0 <= q[2]))
        print(f"{band[0]}-{min(180, band[1])}", len(right-left), len(left-right), changed,
              f"{q[0]-p[0]:+.6f}", bool(material))


if __name__ == "__main__":
    mode, = sys.argv[1:]
    old = assemble(False)
    if mode == "original":
        print_rows(old, True)
    elif mode == "seconds":
        compare(old)
    else:
        raise SystemExit("expected original or seconds")
