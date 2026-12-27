"""DN-01 to 03. Run support, score or checks against the unmodified files in this revision."""
import csv
import gzip
import hashlib
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from dn_reference import reference

SETS = {"2017-2018": "season", "2019-2020": "heading"}
ORDER = ("input", "valid", "speed", "neighbour", "past", "outcome", "two")
SEC = 60


def read(season):
    minute = ROOT / "forecast" / (season + ".csv.gz")
    edges = ROOT / "adeon" / (SETS[season] + "-pairs.csv")
    digest = {name: value for value, name in
              (line.split() for line in (ROOT / "depth-choice/inputs.sha256").read_text().splitlines())}
    for path in (minute, edges):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest[path.name]:
            raise ValueError("Check source and LF line endings for " + path.name)
    with edges.open(encoding="utf-8") as f:
        pairs = {(r["recording"].removesuffix(".flac"), frozenset([int(r["whale_a"]), int(r["whale_b"])]))
                 for r in csv.DictReader(f)}
    dense = {}
    with gzip.open(minute, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            name, i, k = r["recording"], int(r["whale"]), int(r["minute"])
            assert (name, i, k) not in dense and "AMAR384" not in name
            dense[name, i, k] = r
    return dense, pairs


def available(r):
    return bool(r and r["depth"] and r["range"] and 250 < float(r["range"]) <= 3500)


def far(r, q):
    a, b = (round(100 * float(z["bearing"])) for z in (r, q))
    return abs((a-b+18000) % 36000 - 18000) >= 1500


def stamp(name):
    return datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")


def build(season, audit=False, verbose=False):
    raw, pairs = read(season)
    clocks = {r: stamp(r) for r, _, _ in raw}
    roster = defaultdict(list)
    files = defaultdict(set)
    max_minute = defaultdict(int)
    for (r, i, k), row in raw.items():
        max_minute[r] = max(k, max_minute[r])
        if available(row):
            roster[r, k].append(i)
            files[r.split(".")[0], row["site"], k].add(r)
    parent = {}

    def root(day):
        parent.setdefault(day, day)
        if parent[day] != day:
            parent[day] = root(parent[day])
        return parent[day]

    def join(x, y):
        a, b = sorted([root(x.date()), root(y.date())])
        parent[b] = a

    def add_file(r):
        join(clocks[r], clocks[r] + timedelta(seconds=SEC*(max_minute[r]+1)-1))

    count = Counter()
    keep = {}
    for (r, i, k), row in sorted(raw.items()):
        count["input"] += 1
        if not available(row):
            continue
        count["valid"] += 1
        if not row["rate"]:
            continue
        count["speed"] += 1
        here = [float(raw[r, j, k]["depth"]) for j in roster[r, k]
                if i != j and (r, frozenset([i, j])) in pairs and far(row, raw[r, j, k])]
        if not here:
            continue
        count["neighbour"] += 1
        early, late = {}, {}
        for s in sorted(files[r.split(".")[0], row["site"], k]):
            dt = (clocks[r]-clocks[s]).total_seconds()
            if 20*SEC <= abs(dt) <= 90*SEC:
                depths = [float(raw[s, j, k]["depth"]) for j in roster[s, k] if far(row, raw[s, j, k])]
                if depths:
                    pool = early if dt > 0 else late
                    pool[s] = fmean(depths)
        if not early:
            continue
        count["past"] += 1
        add_file(r)
        for s in [*early, *late]:
            join(clocks[r], clocks[s])
            add_file(s)
        previous = raw.get((r, i, k-1))
        measured = available(previous)
        now = float(row["depth"])
        target = [float(u["depth"]) for m in (k+2, k+3)
                  if (u := raw.get((r, i, m))) and u["depth"]]
        count["outcome"] += int(bool(target))
        count["two"] += int(len(target) == 2)
        keep[r, i, k] = dict(rec=r, track=i, k=k, own=now, rate=float(row["rate"]),
                             prior=int(measured), slope=now-float(previous["depth"]) if measured else 0.,
                             n=len(here), current=fmean(here), h=len(early), earlier=fmean(early.values()),
                             l=len(late), later=fmean(late.values()) if late else np.nan,
                             q=len(target), future=fmean(target) if target else np.nan)
    for (r, _, _), d in keep.items():
        d["date"] = str(root(clocks[r].date()))
    if audit:
        other = reference(ROOT, season)
        assert other.keys() == keep.keys(), (season, len(other), len(keep), sorted(set(other)^set(keep))[:2])
        for key, u in keep.items():
            values = [u[k] for k in ("n", "current", "h", "earlier", "l", "later", "own", "future", "q")]
            v = [np.nan if x is None else x for x in other[key]]
            np.testing.assert_allclose(values, v, atol=1e-8, rtol=0, equal_nan=True, err_msg=str(key))
    if not keep:
        raise ValueError("No matched targets")
    z = {k: np.array([d[k] for d in keep.values()]) for k in next(iter(keep.values()))}
    if verbose:
        print(season, " ".join(f"{k}={count[k]}" for k in ORDER))
        print("joined dates", sorted((str(x), str(root(x))) for x in parent if root(x) != x))
        print("outcome status | cases files tracks dates recorders")
        for label, a in (("all", z["q"] >= 0), ("seen", z["q"] > 0), ("missing", z["q"] == 0)):
            print(label, a.sum(), len(set(z["rec"][a])), len(set(zip(z["rec"][a], z["track"][a]))),
                  len(set(z["date"][a])), sorted(Counter(r.split(".")[0] for r in z["rec"][a]).items()))
        print("seen past recordings", sorted(Counter(z["h"][z["q"] > 0].tolist()).items()))
        print("seen current tracks", sorted(Counter(z["n"][z["q"] > 0].tolist()).items()))
        print("support", enough(z))
    return z


def enough(z):
    k = z["q"] > 0
    return bool(k.sum() >= 100 and len(set(z["rec"][k])) >= 20 and len(set(z["date"][k])) >= 8)


if __name__ == "__main__" and sys.argv[1] == "support":
    for name in SETS:
        build(name, audit=True, verbose=True)
    print("Four input hashes and two independent readers agree, including unmatched outcomes.")
