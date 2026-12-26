"""Independent, standard-library-only numerical check for TC-03.

The input is deliberately small and private: one row per forecast, with
columns listed in FIELDS below.  This verifier does not
write data and never prints rows.  ``b`` is the known depth, ``c`` is an
optional check depth, and ``line +/- radius`` is the interval used when c is
unavailable.  A supplied c is treated as fixed.
"""

import csv
import math
import sys
from collections import defaultdict


FIELDS = ("t", "flag", "projected", "already", "original",
          "b0", "b1", "c0", "c1", "line0", "line1")


def number(value):
    if value is None or not str(value).strip():
        return None
    x = float(value)
    return x if math.isfinite(x) else None


def gaps(r, i, radius):
    b, c, line = (r[name + str(i)] for name in ("b", "c", "line"))
    if c is not None:
        return [abs(b-c)]
    if line is None:
        return [0., 1.e9]  # arbitrarily large relative to this record
    left, right = line-radius, line+radius
    return [abs(b-x) for x in (left, right, min(right, max(b, left)))]


def loss(p, y):
    return (p-y)**2


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python tc_check.py PRIVATE.csv RADIUS_M")
    filename, radius_text = sys.argv[1], sys.argv[2]
    radius = float(radius_text)
    if not math.isfinite(radius) or radius < 0:
        raise SystemExit("radius must be a finite non-negative number")

    rows = []
    with open(filename, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or any(f not in reader.fieldnames for f in FIELDS):
            raise SystemExit("CSV must contain: " + ",".join(FIELDS))
        for raw in reader:
            row = {k: raw[k] for k in FIELDS}
            for k in ("t", "flag", "projected", "already", "original"):
                row[k] = int(raw[k])
            for k in ("b0", "b1", "c0", "c1", "line0", "line1"):
                row[k] = number(raw[k])
            if row["flag"] not in (0, 1) or row["projected"] not in (0, 1):
                raise SystemExit("flag and projected must be binary")
            rows.append(row)
    rows.sort(key=lambda r: r["t"])
    if not rows:
        raise SystemExit("empty CSV")

    # Permutation expectations are constructed on all rows, then reused by
    # subgroup summaries, so no subgroup can alter its null probabilities.
    blocks = defaultdict(list)
    for i, row in enumerate(rows):
        blocks[row["t"] // 6000].append(i)  # t is deciseconds; 600 s = 6000
    endpoints = {}
    for row in rows:
        for i in (0, 1):
            t = row["t"] + i*1200
            xyz = tuple(row[k+str(i)] for k in ("b","c","line"))
            assert endpoints.setdefault(t, xyz) == xyz
    for name, selected in (("all", rows), ("already", [r for r in rows if r["already"]]),
                           ("other", [r for r in rows if not r["already"]])):
        out = []
        for row in selected:
            ps = 0.25 + 0.5*row["projected"]
            pred = ps + 0.05*row["flag"]
            alts = [ps + 0.05*rows[j]["flag"] for j in blocks[row["t"]//6000]]
            outcomes = {int(x >= y+10) for x in gaps(row, 0, radius)
                        for y in gaps(row, 1, radius)}
            vals = [(y, int(row["original"] != y), loss(ps,y)-loss(pred,y),
                     sum(loss(p,y) for p in alts)/len(alts)-loss(pred,y)) for y in outcomes]
            out.append([f(col) for col in zip(*vals) for f in (min,max)])
        sums = [sum(col) for col in zip(*out)]
        print(f"radius {radius:g}", name, len(selected), *sums[:4],
              *(f"{x/len(selected):.10f}" for x in sums[4:]))


if __name__ == "__main__":
    main()
