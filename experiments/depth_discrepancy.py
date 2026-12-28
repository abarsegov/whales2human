"""DIB. Diagnose the numerical consequences of replay on unchanged coordinates."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dia_gate import checks, compare, load_inputs, minus, printed, recover, selected_edges, signature
from depth_identity import daily, score

FIELDS = ("last_rate", "rate_before", "depth_m", "next_rate", "neighbours_rate", "neighbours_depth_m")


def key(r):
    return r["recording"], int(r["whale"]), int(r["second"])


def written(files):
    # Exercise the original CSV output path. Supply the already loaded files,
    # suppress report-only statistics and avoid accepting a pickle from disk.
    old = sys.argv, checks.vertical.load, checks.report
    try:
        with TemporaryDirectory() as d:
            path = Path(d)/"out.csv"
            sys.argv = ["depth_checks.py", "in-memory", "--rows", str(path)]
            checks.vertical.load = lambda _: files
            checks.report = checks.forecasts
            with redirect_stdout(StringIO()):
                checks.main()
            with path.open(newline="") as src:
                rows = list(csv.DictReader(src))
    finally:
        sys.argv, checks.vertical.load, checks.report = old
    table = {key(r): r for r in rows}
    assert len(table) == len(rows)
    return table


def rebuild(cal, cache, receipt):
    info, fixed, pairs = load_inputs(cal)
    with receipt.open(newline="", encoding="utf-8-sig") as src:
        log = list(csv.DictReader(src))
    assert list(info) == [r["recording"] for r in log]
    original = {k: row for k, row in fixed.items() if k[0] in info}
    files, clean, levels = [], set(), Counter()
    for r in log:
        name = r["recording"]
        fit, depth, m = info[name]
        dest = cache/(Path(name).stem+".npz")
        assert signature(dest) == (int(r["clicks"]), r["sha256_d_noise"])
        f = recover(dest, fit, depth)
        assert f is not None
        files.append(f)
        edges = selected_edges(name)
        got = compare(f, name, original, edges)
        assert got == tuple(int(r[k]) for k in ("edges", "rows", "edge_delta", "key_delta",
                                                  "field_errors", "fields"))
        if got[2] or got[3]:
            levels["structural"] += 1
        else:
            clean.add(name)
            levels["numeric-only" if got[4] else "exact"] += 1
    rebuilt = written(files)
    # Compare against the DIA path independently of serialisation and file grouping.
    for f in files:
        days, z = checks.forecasts([f], True)
        rows = {k: v for k, v in rebuilt.items() if k[0] == f["name"]}
        assert len(z) == len(rows)
        for day, x in zip(days, z):
            r = rows[f["name"], int(x[2]), int(x[1])]
            assert r["station_day"] == day and all(r[k] == v for k, v in printed(x).items())
    same = sorted(original.keys() & rebuilt.keys())
    assert all(original[q]["station_day"] == rebuilt[q]["station_day"] for q in same)
    assert len(same)*6 == sum(int(r["fields"]) for r in log)
    assert sum(original[q][k] != rebuilt[q][k] for q in same for k in FIELDS) == sum(
        int(r["field_errors"]) for r in log)
    matched = [q for q in pairs if q in rebuilt and minus(q) in rebuilt]
    print("Verified both writer paths. File counts", sorted(levels.items()))
    print("Published/rebuilt/common rows", len(original), len(rebuilt), len(same))
    print("Only published", sorted(original.keys()-rebuilt.keys()))
    print("Only rebuilt", sorted(rebuilt.keys()-original.keys()))
    print("Both endpoints in replay", len(matched), "of", len(pairs))
    data = [[*q, *(rebuilt[q][k] for k in FIELDS)] for q in sorted(rebuilt)]
    print("Replay fingerprint", sha256(repr(data).encode()).hexdigest())
    return original, rebuilt, same, matched, clean


def describe(a, b, common):
    print("Column, n, unequal text, numeric changes, median abs (all), median abs (changed), max,",
          ">1 printed unit, >1 m or 0.01 m/s. Worst key, original, replay.")
    for field in FIELDS:
        unit = Q("0.1") if field.endswith("_m") else Q("0.0001")
        substantial = Q(1) if field.endswith("_m") else Q("0.01")
        delta = {q: abs(Q(a[q][field])-Q(b[q][field])) for q in common}
        q = max(delta, key=delta.get)
        changed = [z for z in delta.values() if z]
        print(field, len(common), sum(a[k][field] != b[k][field] for k in common),
              len(changed), f"{float(median(delta.values())):.5f}",
              f"{float(median(changed or [0])):.5f}", f"{float(delta[q]):.4f}",
              sum(z > unit for z in changed), sum(z > substantial for z in changed))
        print(" ", q, a[q][field], b[q][field])




def forecasts(x, y, keys, dates):
    rows = {q: score(dict(x[q], next_rate=y[q]["next_rate"]), x[minus(q)]) for q in keys}
    tab = daily(rows, dates)
    assert sorted(tab) == sorted({dates[q] for q in keys})
    return np.array([[float(v) for v in tab[d]] for d in sorted(tab)])


def comparison(label, a, b, keys):
    print(label, "updates", len(keys), "files", len({q[0] for q in keys}))
    if not keys:
        return
    dates = {q: a[q]["station_day"][3:] for q in keys}
    calendar = sorted(set(dates.values()))
    print("Calendar days", len(calendar))
    old = forecasts(a, a, keys, dates)
    new = forecasts(b, b, keys, dates)
    inputs = forecasts(b, a, keys, dates)
    targets = forecasts(a, b, keys, dates)
    print("MSE F P H M original", *(f"{v:.9f}" for v in old.mean(axis=0)))
    print("MSE F P H M replay  ", *(f"{v:.9f}" for v in new.mean(axis=0)))
    draws = np.random.default_rng(42651789).integers(len(calendar), size=(20000, len(calendar)))
    for i, rival in ((1, "P"), (3, "M"), (2, "H")):
        u, v, w, z = [e[:, i]-e[:, 0] for e in (old, new, inputs, targets)]
        shift = v-u
        ratio = shift.mean()/old[:, i].mean()
        material = np.sign(u.mean()) != np.sign(v.mean()) or abs(ratio) >= .01
        print(rival+"-F", "original, replay, inputs only, outcome only",
              *(f"{x.mean():+.9f}" for x in (u, v, w, z)))
        print(" change", f"{shift.mean():+.9f}", "percent of original rival MSE",
              f"{100*ratio:+.5f}", "material", bool(material))
        for name, x in (("old", u), ("new", v), ("change", shift)):
            interval = np.percentile(x[draws].mean(axis=1), [2.5, 97.5])
            drop = (x.sum()-x)/(len(x)-1) if len(x) > 1 else np.array([np.nan])
            print(" ", name, "date + 0 -", *(int(np.sum(np.sign(x) == sign)) for sign in (1, 0, -1)),
                  "95%", *(f"{p:+.9f}" for p in interval),
                  "drop", f"{drop.min():+.9f}", f"{drop.max():+.9f}")
        print(" date sign changes", [d for d, x, y in zip(calendar, u, v) if np.sign(x) != np.sign(y)])
        if i == 1:
            for d, x, y, c in zip(calendar, u, v, shift):
                print("  ", d, f"{x:+.9f}", f"{y:+.9f}", f"{c:+.9f}")


def impact(a, b, eligible, consistent):
    comparison("All common coordinates", a, b, eligible)
    comparison("Same graph and key set", a, b, [q for q in eligible if q[0] in consistent])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode, calibration, detections, gate = sys.argv[1:]
    a, b, shared, eligible, consistent = rebuild(Path(calibration), Path(detections), Path(gate))
    if mode == "fields":
        describe(a, b, shared)
    elif mode == "impact":
        impact(a, b, eligible, consistent)
    else:
        raise ValueError(mode)
