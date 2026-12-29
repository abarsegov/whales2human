"""Compare two preselected source locators across releases. Print derived counts only."""

import csv
from decimal import Decimal
from hashlib import file_digest
from io import TextIOWrapper
import math
import gzip
from pathlib import Path
from statistics import median
import sys
from zipfile import ZipFile

MARKS = {2389: "sw05_199c", 11933: "sw17_182b"}
REFERENCE = {"sw05_199c": (241, 77), "sw17_182b": (75, 73)}
ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
LIMIT = Decimal("0.001")


def verify(path, digest):
    with open(path, "rb") as f:
        if file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("source hash mismatch")


def usable(row):
    return all(row[k] not in ("NA", "") for k in ("sfromtot", "duration"))


def interval(row):
    return Decimal(row["sfromtot"]), Decimal(row["duration"])


def compare(name, target, archive):
    tag = target["ind"]
    if not any(r["ind"] == tag for r in archive):
        print(name, "tag not represented")
        return
    start, length = interval(target)
    diffs = [(abs(a-start), abs(d-length)) for a, d in
             (interval(r) for r in archive if r["ind"] == tag and usable(r)
              and r.get("label", "BUZZ") == "BUZZ") if abs(a-start) <= Decimal("0.5")]
    print(name, "nearby, within 1 ms, exact",
          len(diffs), sum(max(pair) <= LIMIT for pair in diffs), diffs.count((0, 0)))


def load_clicks(path):
    readings = {tag: {} for tag in REFERENCE}
    keys = {('"' + tag + '"').encode(): tag for tag in REFERENCE}
    with open(path, "rb") as file:
        next(file)
        for line in file:
            if b"199c" not in line and b"182b" not in line:
                continue
            _, t, k, z = line.split()[:4]
            if k in keys and t != b"NA":
                readings[keys[k]].setdefault(float(t), float(z) if z != b"NA" else math.nan)
    return {k: sorted(rows.items()) for k, rows in readings.items()}


def runs(points):
    # A forward scan with inclusive endpoints.
    fast = []
    first = 0
    for i in range(1, len(points)+1):
        if i == len(points) or points[i][0] - points[i-1][0] >= .1:
            if i-1-first >= 10:
                if fast and points[first][0] - points[fast[-1][1]][0] <= 1:
                    first = fast.pop()[0]
                fast.append((first, i-1))
            first = i
    deep = []
    for a, b in fast:
        z = [d for _, d in points[a:b+1] if math.isfinite(d)]
        if z and median(z) >= 100:
            deep.append((points[a][0], points[b][0]))
    return deep


def reverse_check(points):
    # Enumerate maximal runs from right to left, using only sorted distinct points.
    time = [x[0] for x in points]
    i = len(time)-1
    pieces = []
    while i >= 0:
        r = i
        while i and time[i]-time[i-1] < .1:
            i -= 1
        if r-i >= 10:
            if pieces and time[pieces[-1][0]] <= time[r]+1:
                r = pieces.pop()[1]
            pieces.append((i, r))
        i -= 1
    keep = []
    for lo, hi in reversed(pieces):
        z = sorted(points[j][1] for j in range(lo, hi+1) if math.isfinite(points[j][1]))
        if z and z[(len(z)-1)//2]+z[len(z)//2] >= 200:
            keep.append((time[lo], time[hi]))
    return keep


def hits(seq, row, shift=0, pad=1):
    a = float(row["sfromtot"]) + shift
    b = a + float(row["duration"])
    return sum(s <= b+pad and e >= a-pad for s, e in seq)


def main(btab, regular, clicks):
    verify(AUDIT, "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d")
    verify(btab, "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5")
    verify(regular, "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d")
    verify(clicks, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    with gzip.open(AUDIT, "rt", encoding="utf-8") as file:
        selected = {i: row for i, row in enumerate(csv.DictReader(file), 1) if i in MARKS}
    if {k: v["ind"] for k, v in selected.items() if v["label"] == "BUZZ"} != MARKS:
        raise ValueError("locator check failed")
    with ZipFile(btab) as z:
        name, = (x for x in z.namelist() if x.endswith("btab.csv") and "__MACOSX" not in x)
        with TextIOWrapper(z.open(name), "utf-8") as f:
            labels = [r for r in csv.DictReader(f) if r["ind"] in REFERENCE]
    with open(regular, encoding="utf-8-sig", newline="") as f:
        other = [r for r in csv.DictReader(f) if r["ind"] in REFERENCE]
    points = load_clicks(clicks)
    retained, deep = {}, {}
    for tag, data in points.items():
        seq = runs(data)
        if seq != reverse_check(data):
            raise ValueError("run mismatch")
        deep[tag] = [r for r in labels if r["ind"] == tag and usable(r)
                     and r["depth_mean"] not in ("NA", "") and float(r["depth_mean"]) >= 100]
        counts = len(deep[tag]), sum(hits(seq, r) > 0 for r in deep[tag])
        print("coverage check, intervals and hits", tag, *counts)
        if counts != REFERENCE[tag]:
            raise ValueError("whole-list control failed")
        retained[tag] = seq
    print("hashes, coverage and two-way run reconstruction passed")
    for n, target in selected.items():
        tag = target["ind"]
        print("source locator", n, tag)
        compare("S101B", target, labels)
        compare("S101B-deep", target, deep[tag])
        compare("S299R", target, other)
        start, length = map(float, interval(target))
        seq = retained[tag]
        offsets = [k for k in range(-300, 301, 30) if k and
                   points[tag][0][0] <= start+k-1 and start+length+k+1 <= points[tag][-1][0]]
        control = sum(hits(seq, target, k) > 0 for k in offsets)
        print("S429C runs, original and padded", hits(seq, target, pad=0), hits(seq, target))
        print("S429C shifted hits and trials", control, len(offsets))


if __name__ == "__main__":
    main(*sys.argv[1:])
