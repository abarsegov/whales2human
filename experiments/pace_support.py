"""Check the cutoff support for T-1469 using its published pick tables."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DIGESTS = {
    "buoys": "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457",
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "rows": "134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399",
}
STATIONS = "ABCD"
SCREENS = {
    "primary": (100, 2, 1, 10, False),
    "faster": (50, 2, 1, 10, False),
    "wider": (100, 5, 3, 20, False),
    "early": (100, 2, 1, 10, True),
}


def read(kind):
    raw = (ROOT / f"s09-3of4-pace-{kind}.tsv").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == DIGESTS[kind]
    return list(csv.DictReader(raw.decode("utf8").splitlines(), delimiter="\t"))


def key(row):
    return tuple(row[col] for col in ("wave", "date", "file", "seg_start", "ref"))


def load_data():
    all_rows, clicks, buoys = map(read, ("rows", "clicks", "buoys"))
    kept = []
    for row in all_rows:
        x, y = (float(row["dcausal_" + s + "_s"]) for s in ("trf", "lbfgs"))
        ok = max(x, y) <= 4 and abs(x - y) <= 0.5
        assert int(row["causal_verified"]) == ok
        if ok:
            kept.append(row)
    assert len(all_rows) == 202 and len(kept) == 140
    return kept, clicks, buoys


def index_clicks(clicks):
    groups = defaultdict(list)
    for i, c in enumerate(clicks, 1):
        time = F(c["t_rel_s"]) * 10**6
        marks = {}
        for s in STATIONS:
            delay = c[f"tau_{s}_ms"]
            if delay:
                marks[s] = round(time + 1000 * F(delay))
        assert len(marks) == 4 - int(c["is_3of4"])
        assert time == marks[c["ref"]]
        groups[key(c), c["tid"]].append((int(time), i, marks))
    for group in groups.values():
        group.sort()
    return groups


def feature(track, start):
    t = np.array([a / 1e6 for a, _, _ in track])
    d = np.diff(t)
    good = (t[:-1] >= start - 2) & (t[1:] >= start) & (t[1:] < start + 10)
    values = d[good & (d >= 0.25) & (d <= 2)]
    assert len(values) >= 3
    return np.log(np.median(values))


def vectors(rows):
    return (np.array([r["date"] for r in rows]),
            np.array([[float(r[k]) for k in ("b2", "db_prev", "da")] for r in rows]),
            np.array([float(r["y"]) for r in rows]))


def weights(dates):
    counts = Counter(dates)
    return np.array([min(1, 10 / counts[d]) for d in dates], dtype=float)


def predict(rows, verify=False):
    dates, x, y = vectors(rows)
    p = np.empty((len(rows), 2))
    slopes = {}
    for d in sorted(set(dates)):
        test = dates == d
        train = ~test
        w = weights(dates[train])
        w *= len(w) / w.sum()
        mu = np.average(x[train], axis=0, weights=w)
        sd = np.sqrt(np.average((x[train] - mu)**2, axis=0, weights=w))
        z = (x - mu) / np.maximum(sd, 1e-8)
        for j in range(2):
            design = np.column_stack((np.ones(len(rows)), z[:, :j+2]))
            xtw = design[train].T * w
            penalty = np.diag([0] + [20] * (j + 2))
            beta = np.linalg.solve(xtw @ design[train] + penalty, xtw @ y[train])
            p[test, j] = design[test] @ beta
        slopes[str(d)] = beta[-1] / max(sd[-1], 1e-8)
    if verify:
        p0, p1, other = verifier().fit(rows)
        np.testing.assert_allclose(p, np.column_stack((p0, p1)), atol=1e-11, rtol=0)
        assert set(slopes) == set(other)
        for d, value in slopes.items():
            assert abs(value - other[d]) < 1e-11
    return p, slopes


def loss(rows, predictions):
    d, _, y = vectors(rows)
    errors = y[:, None] - np.column_stack((np.zeros(len(y)), predictions))
    return np.average(errors**2, weights=weights(d), axis=0)


def describe(rows, p):
    a, b, c = loss(rows, p)
    return f"n={len(rows)} persistence={a:.9f} M0={b:.9f} M1={c:.9f} gain={b-c:+.9f}"


def anchor(rows, clicks, buoys):
    groups = index_clicks(clicks)
    worst, last, late = 0., [], 0
    for r in rows:
        a, b = [groups[key(r), r["tid_" + t]] for t in "ab"]
        t0 = int(r["t0_rel"])
        a1, a2 = (feature(a, t0 + t) for t in (-20, -10))
        b1, b2, b3 = (feature(b, t0 + t) for t in (-20, -10, 4))
        rebuilt = dict(a1=a1, a2=a2, b1=b1, b2=b2, b3=b3, y=b3-b2,
                       db_prev=b2-b1, da=np.clip(a2-a1, -0.5, 0.5))
        worst = max(worst, *(abs(float(r[k]) - v) for k, v in rebuilt.items()))
        clock = t0 * 10**6
        latest = max(max(m.values()) - clock for t, _, m in a + b
                     if clock - 22_000_000 <= t < clock)
        last.append(latest)
        late += latest + 1000 > 600_000
    assert worst < 1e-8
    assert Counter(r["date"] for r in rows) == {
        "2023-12-24": 23, "2023-12-29": 96, "2024-01-04": 17, "2024-01-11": 4}
    p, slopes = predict(rows)
    np.testing.assert_allclose(loss(rows, p)[1:], [0.065394786, 0.064887982],
                               rtol=0, atol=1e-8)
    print("T-1469 inputs verified (LF SHA-256). 202 rows, 140 meet both delay tests.")
    print(f"click rows={len(clicks)} buoy snapshots={len(buoys)} max feature error={worst:.3g}")
    print(f"latest history pick minus t0 (us)={max(last)} late windows (+1 ms)={late}")
    print(describe(rows, p))
    for d, value in slopes.items():
        print(d, sum(r["date"] == d for r in rows), f"slope={value:+.8f}")


def verifier():
    sys.path.insert(0, str(ROOT))
    import psh_verify
    return psh_verify


def forbidden(snapshot, T, radius, err, speed):
    """Integer microseconds strictly between both time bounds."""
    c = F(14691, 10)
    result = {}
    for s in STATIONS:
        h = abs(F(snapshot[s + "_z"]))
        lower = 2000 * err + 2_000_000 * (h + radius) / c
        upper = 1000 * T * (1 - speed / c) - lower
        result[s] = range(lower.__floor__() + 1, upper.__ceil__())
    return result


def classify(r, grouped, snapshot, T, radius, err, speed, early):
    clock = int(r["t0_rel"]) * 1_000_000
    limit = clock + 600_000 - 1000 * err
    cutoff = limit - (600_000 if early else 0)
    tracks = []
    ready = True
    for side in "ab":
        history = []
        for t, i, picks in grouped[key(r), r["tid_" + side]]:
            if clock - 22_000_000 <= t < clock:
                ready &= max(picks.values()) <= limit
                if t >= clock - 20_000_000:
                    history.append((i, {s: u for s, u in picks.items() if u <= cutoff}))
        tracks.append(history)
    gaps = forbidden(snapshot, T, radius, err, speed)

    def conflicts(pairs):
        for (i, left), (j, right) in pairs:
            for s in left.keys() & right.keys():
                if abs(left[s] - right[s]) in gaps[s]:
                    yield i, j, s

    within = any(any(conflicts(combinations(group, 2))) for group in tracks)
    hits = list(conflicts(product(*tracks)))
    double = any(i != a and j != b and s != t
                 for (i, j, s), (a, b, t) in combinations(hits, 2))
    pairs = {tuple(sorted((i, j))) for i, j, _ in hits}
    return (bool(hits), double, within, ready), pairs


def masks(rows, clicks, buoys, setting):
    groups = index_clicks(clicks)
    snapshots = {(key(r), r["t0_rel"]): r for r in buoys}
    assert len(snapshots) == len(buoys)
    args = SCREENS[setting]
    flags, pairs = zip(*(classify(r, groups, snapshots[key(r), r["t0_rel"]], *args)
                         for r in rows))
    independent = verifier().screen(rows, clicks, buoys, *args)
    np.testing.assert_array_equal(flags, independent)
    any_hit, double, within, ready = np.asarray(flags, bool).T
    keep = ready & double & ~within
    return keep, any_hit, double, within, ready, pairs


def screen(rows, clicks, buoys):
    print("All counts are windows. Distinct pairs are unordered click row IDs.")
    dates = vectors(rows)[0]
    for setting in SCREENS:
        keep, one, double, within, ready, pairs = masks(rows, clicks, buoys, setting)
        freq = Counter(pair for i in np.flatnonzero(keep) for pair in pairs[i])
        print(f"{setting} any={one.sum()} double={double.sum()} within={within.sum()} "
              f"available={ready.sum()} kept={keep.sum()}")
        print("  by date", " ".join(f"{d}={sum(keep & (dates == d))}/{sum(dates == d)}"
                                    for d in sorted(set(dates))))
        print(f"  kept pair uses={sum(freq.values())} distinct={len(freq)} "
              f"repeated={sum(n > 1 for n in freq.values())} max uses={max(freq.values(), default=0)}")
        if setting == "primary":
            print("  primary retained rows (1-based among 140):",
                  ",".join(str(i+1) for i in np.flatnonzero(keep)))
    print("Agreement with independent screen on all four flags per row and setting.")


def detail(label, rows, p, slopes):
    print(label, describe(rows, p))
    d = vectors(rows)[0]
    omit = []
    for date in sorted(set(d)):
        ix = np.flatnonzero(d == date)
        other = np.flatnonzero(d != date)
        _, m0, m1 = loss([rows[i] for i in other], p[other])
        omit.append(m0-m1)
        print(f"  {date}", describe([rows[i] for i in ix], p[ix]),
              f"slope={slopes[date]:+.8f} omitted_gain={m0-m1:+.9f}")
    return min(omit)


def forecast(rows, clicks, buoys):
    keep = masks(rows, clicks, buoys, "primary")[0]
    target = [rows[i] for i in np.flatnonzero(keep)]
    days = len(set(r["date"] for r in target))
    if len(target) < 30 or days < 3:
        print(f"STOP at support: {len(target)} windows, {days} dates.")
        return
    predictions, slopes = predict(rows, verify=True)
    p = predictions[keep]
    print("All", describe(rows, predictions))
    worst = detail("Fixed", target, p, slopes)
    if not keep.all():
        other = [rows[i] for i in np.flatnonzero(~keep)]
        print("Excluded", describe(other, predictions[~keep]))
    new, coefs = predict(target, verify=True)
    detail("Refit", target, new, coefs)
    _, old0, old1 = loss(target, p)
    _, new0, new1 = loss(target, new)
    print("Fixed >=0.0005 / positive omissions / positive refit / all refit slopes positive:",
          old0-old1 >= 0.0005, worst > 0, new0 > new1, min(coefs.values()) > 0)
    print("Independent held-date predictions and slopes agree within 1e-11.")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("anchor", "screen", "forecast"):
        raise SystemExit("choose anchor, screen or forecast")
    globals()[sys.argv[1]](*load_data())
