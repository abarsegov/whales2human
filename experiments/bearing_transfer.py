"""Clock coverage in the three ADEON releases. Bearings never enter the calculation."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from datetime import datetime
from hashlib import sha1
from itertools import combinations
from pathlib import Path
import csv
import gzip
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bbx_verify

BLOBS = {
    "first-test": "eec602cc6c5ac3a8b53b588ed0e46319c96ed49f",
    "development": "2d814b8e48700c99ebddaec6bda2293b51e7f242",
    "test": "4d0ee2a3acdeef408c13baa8f5dc3d4c71b097d5",
}


def read(folder, name):
    path = folder / ("far-" + name + ".csv.gz")
    raw = path.read_bytes()
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == BLOBS[name]
    table, ids = {}, {}
    with gzip.open(path, "rt", encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            if int(row["tilt"]):
                continue
            station, stamp = row["station_day"][:-8], row["station_day"][-8:]
            rec = row["recording"]
            instrument, clock = rec.split(".")[:2]
            dt = datetime.strptime(clock[:15], "%Y%m%dT%H%M%S")
            assert station and stamp == dt.strftime("%Y%m%d")
            key = (station, instrument, dt)
            assert ids.setdefault(key, rec) == rec
            track = table.setdefault(key, {}).setdefault(int(row["whale"]), [])
            track.append(float(row["second"]))
    assert table
    for tracks in table.values():
        for t in tracks.values():
            assert t == sorted(t) and t[0] >= 30
    return table


def calendar(data):
    print("release / files / stations / dates / station-dates / tracks / station runs / beyond 570 s")
    sets = {}
    for name, table in data.items():
        days = {(s, dt.date()) for s, _, dt in table}
        sets[name] = days
        runs = sum((s, d.fromordinal(d.toordinal()-1)) not in days for s, d in days)
        print(name, len(table), len({s for s, _ in days}), len({d for _, d in days}),
              len(days), sum(len(t) for t in table.values()), runs,
              sum(any(t[-1] > 570 for t in tracks.values()) for tracks in table.values()))
    for a, b in combinations(data, 2):
        print(a, b, "shared clocks and station-dates", len(data[a].keys() & data[b].keys()),
              len(sets[a] & sets[b]))


def eligible(tracks):
    possible, early = 0, 0
    for i, a in tracks.items():
        k = bisect_left(a, a[0]+60)
        early += int(a[0] <= 90 and len(a)-k >= 4 and a[-1]-a[k] >= 120)
        if a[-1] < 450:
            continue
        for j, b in tracks.items():
            if j == i:
                continue
            lo, hi = max(a[0], b[0]), min(a[-1], b[-1])
            if hi-lo >= 120 and all(bisect_right(t, hi)-bisect_left(t, lo) >= 4 for t in (a, b)):
                possible += 1
                break
    return possible, early


def compare(data):
    pool, provenance = {}, defaultdict(set)
    for name, files in data.items():
        for key, tracks in files.items():
            assert pool.setdefault(key, tracks) == tracks
            provenance[key].add(name)
    sizes = {key: eligible(rows) for key, rows in pool.items()}
    possible = {}
    ordered = sorted(pool)
    for index, a in enumerate(ordered):
        for k in range(index+1, len(ordered)):
            b = ordered[k]
            if a[:2] != b[:2] or (b[2] - a[2]).total_seconds() > 1200:
                break
            possible[a, b] = min(sizes[a][0], sizes[b][1])
    assert bbx_verify.verify(pool) == possible
    print("distinct files", len(pool), "possible focal nominations", sum(a for a, b in sizes.values()))
    print("stratum / horizon / edges / optimistic rows / contributing sites / source station-days")
    for tag in (*data, "cross-only", "union"):
        for label, lower, upper in [("600", 600, 600), ("540-660", 540, 660), ("1-1200", 1, 1200)]:
            valid = {}
            for (a, b), capacity in possible.items():
                joint = provenance[a].intersection(provenance[b])
                accept = tag == "union" or tag in joint or (tag == "cross-only" and not joint)
                if accept and lower <= (b[2] - a[2]).total_seconds() <= upper:
                    valid[a, b] = capacity
            dates = {(a[0], a[2].date()) for (a, b), n in valid.items() if n}
            print(tag, label, len(valid), sum(valid.values()), len({s for s, d in dates}), len(dates))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    mode, folder = sys.argv[1:]
    data = {x: read(Path(folder), x) for x in BLOBS}
    if mode == "calendar":
        calendar(data)
    elif mode == "support":
        compare(data)
    else:
        raise ValueError("choose calendar or support")
