"""OTV-01. Count other-deployment opportunities and catalog overlap before forecasting."""
import csv
import math
import os
import sys
import json
import runpy
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
from scipy.io import loadmat

OTHER = {"106b", "114a", "119b", "078b", "078c", "090b", "091b", "100a"}


class View(NamedTuple):
    tag: str
    day: int
    tick: int
    lag: tuple
    bank: np.ndarray
    table: np.ndarray
    y: np.ndarray


def inputs(root, folder, oor):
    root, folder = Path(root), Path(folder)
    manifest = oor.check(root/"experiments/heard-call.sha256",
                         "04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3")
    config = oor.check(root/"tools/s06.py",
                       "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225")
    catalog = oor.check(root/"tools/coda-pairs.csv",
                        "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    cache = json.loads(folder.read_text()) if folder.is_file() else None
    sensors = {}
    for item in manifest.read_text().splitlines():
        digest, name = item.split()
        if name.startswith("S19A/"):
            name = "s.csv"
        file = Path(cache[name]) if cache else folder/name
        oor.check(file, digest)
        if name == "s.csv":
            calls = file
        else:
            sensors[Path(name).name[:9]] = file
    files, bounds, starts, original = oor.sources(root, folder)
    assert calls == original and len(sensors) == 22 and files.items() <= sensors.items()
    assert {t[5:] for t in sensors.keys()-files.keys()} == OTHER
    return files, sensors, bounds, starts, calls, catalog, runpy.run_path(str(config))["END"]


def segments(tag, bounds, ends, length):
    start, stop = bounds[tag]
    stop = min(stop, ends.get(tag, stop))
    if tag.endswith("078c"):
        stop = min(stop, 16346)
    edges = [start*10, min(stop*10, length)]
    if tag.endswith("091a"):
        edges.insert(1, 64320)
    return list(zip(edges, edges[1:]))


def extract(tag, path, starts, bounds, ends, oor, ome):
    key = tag[5:]
    day = int(tag[2:4])*1000 + int(key[:3])
    mat = loadmat(path, variable_names=["A", "M", "fs"], squeeze_me=True)
    rate = float(mat["fs"])
    assert rate == 10.
    data = np.column_stack([mat["A"], mat["M"]])
    valid = np.isfinite(data).all(axis=1)
    k = oor.offsets(rate, .5)
    counts, rows, anchors = Counter(), [], []
    for left, right in segments(tag, bounds, ends, len(data)):
        for t, q in oor.schedule(starts[key], rate, left, right, valid):
            counts["issued"] += 1
            if t-605 < left or not valid[t-605:t-5].all():
                counts["history"] += 1
                continue
            if t+k.max() >= right or not valid[t+k].all():
                counts["target"] += 1
                continue
            prefix = data[:t]
            bank = ome.fixed(oor, prefix, t, rate)
            lag = (t-q[0], t-q[-1])
            table = ome.at_lags(oor, prefix, t, rate)
            assert np.max(abs(bank-ome.ome_check.bank(prefix, rate))) < 1e-9
            direct = oor.predictors(prefix, t, q, rate, True)
            assert np.max(abs(table[np.array(lag)-60].transpose(1, 0, 2)-direct[:, 3:5])) < 1e-9
            y = oor.harmonic(data[t+k], k, rate, True)
            rows.append(View(tag, day, t, lag, bank, table, y))
            anchors.append(q+(t,))
    assert len(rows) == counts["issued"]-counts["history"]-counts["target"]
    return counts, rows, anchors


def overlap(calls, catalog, original, issued):
    # Keys use local sensor ticks. Only the catalog connects distinct clocks.
    with calls.open() as f:
        labels = {i: (r["Tag"][2:], math.floor(10*F(r["TsTo"])), r["Focal"])
                  for i, r in enumerate(csv.DictReader(f), 2)}
    linked, actual = set(), set()
    with catalog.open() as f:
        for r in csv.DictReader(f):
            if r["table"] != "S19A":
                continue
            i, j = int(r["line"]), int(r["other_line"])
            assert labels[i][0] == r["tag"][2:] and labels[j][0] == r["other_tag"][2:]
            for a, b in ((i, j), (j, i)):
                tag, t, role = labels[a]
                other, u, other_role = labels[b]
                if tag in OTHER and role == "0.0" and other in original:
                    linked.add((tag, t))
                    if other_role == "0.0" and (other, u) in issued:
                        actual.add((tag, t))
    return linked, actual


def load(root, folder, verbose=False):
    sys.path.insert(0, str(Path(root)/"experiments"))
    import onset_order as oor
    import onset_memory as ome
    files, sensors, bounds, starts, calls, catalog, ends = inputs(root, folder, oor)
    fitted_dates = tuple(oor.folds(oor.load(root, folder)))
    groups = sorted(t for t in sensors if t[5:] in OTHER)
    readings = {t: extract(t, sensors[t], starts, bounds, ends, oor, ome) for t in groups}
    original = {tag[5:] for tag in files if tag[5:8] in {name[:3] for name in OTHER}}
    original_ticks = set()
    for tag in files:
        if tag[5:] in original:
            _, rows, _ = extract(tag, files[tag], starts, bounds, {t: oor.END[t[5:]] for t in files}, oor, ome)
            original_ticks.update((tag[5:], r.tick) for r in rows)
    linked, actual = overlap(calls, catalog, original, original_ticks)
    combined, flags = [], []
    if verbose:
        print("tag issues bad_history bad_target usable current endpoints any_five current_to_issue scored")
    for tag, (counts, rows, anchors) in readings.items():
        key = tag[5:]
        matches = []
        for q in anchors:
            marks = [(key, i) in linked for i in q]
            matches.append((marks[4], marks[0] or marks[3], any(marks), (key, q[4]) in actual))
        day = int(tag[2:4])*1000+int(key[:3])
        if verbose:
            totals = [sum(v[j] for v in matches) for j in range(4)]
            print(key, counts["issued"], counts["history"], counts["target"], len(rows),
                  *totals, int(day in fitted_dates))
        if day in fitted_dates:
            combined.extend(rows)
            flags.extend(matches)
    counts = Counter(oor.GROUP[r.day % 1000] for r in combined)
    if verbose:
        print("held", len(combined), "group counts", sorted(counts.items()))
        print("links held", *(sum(v[j] for v in flags) for j in range(4)))
        print("adequate", len(combined) >= 50 and sum(v >= 5 for v in counts.values()) >= 3)
    return combined, np.asarray(flags, dtype=bool)


def panel(rows):
    import onset_order as oor
    import onset_memory as ome
    day = np.array([r.day for r in rows])
    group = np.array([oor.GROUP[r.day % 1000] for r in rows])
    d = ome.Panel(day, group, tuple(sorted(set(day))), np.full(len(day), 10.),
                  np.array([r.lag for r in rows]), np.stack([r.bank for r in rows]),
                  [r.table for r in rows], np.stack([r.y for r in rows]))
    return d, np.array([r.tag for r in rows])


if __name__ == "__main__":
    assert __debug__
    load(*sys.argv[1:], verbose=True)
