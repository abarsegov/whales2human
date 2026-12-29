"""ID29-01. Independent count and linkage without a caller field in the key."""
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
import hashlib
from pathlib import Path
import re
import sys

import openpyxl

HASH = {
    "catalogue": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "workbook": "832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc",
    "tags": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def pinned(path, key):
    path = Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH[key]:
        raise ValueError(f"Wrong {key} file")
    return path


def csv_rows(path, key):
    with pinned(path, key).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def day(s):
    if isinstance(s, datetime):
        return s.date()
    if isinstance(s, date):
        return s
    if isinstance(s, (int, float)):
        return date(1899, 12, 30) + timedelta(days=int(s))
    return datetime.strptime(s.replace("-", "/"), "%d/%m/%Y").date()


def workbook(d):
    book = openpyxl.load_workbook(pinned(d/"Gero.xlsx", "workbook"),
                                  read_only=True, data_only=True)
    assert len(book.sheetnames) == 1
    stream = book.active.values
    cols = next(stream)
    rows = [dict(zip(cols, r)) for r in stream]
    book.close()
    return rows


def signature(row, duration=True):
    length = "Length" if "Length" in row else "Duration"
    fields = ([length] if duration else []) + [f"ICI{i}" for i in range(1, 10)]
    return (day(row["Date"]), int(row["nClicks"]),
            *(round(Decimal(str(row[k])), 4) for k in fields))


def groups(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[key(row)].append(row)
    return out


def pair(a, b, key):
    left, right = groups(a, key), groups(b, key)
    for x in a:
        k = key(x)
        if k not in right:
            yield x, None, "absent"
        elif len(left[k]) != 1 or len(right[k]) != 1:
            yield x, None, "ambiguous"
        else:
            yield x, right[k][0], "unique"


def census(counts):
    return " ".join(f"{k}:{v}" for k, v in sorted(counts.items())) or "-"


def unusual(s):
    return s != "0" and re.fullmatch("[0-9]{4}", s) is None


def run(d):
    cat = csv_rows(d/"DominicaCodas.csv", "catalogue")
    hist = workbook(d)
    assert len(cat) == 8719 and len(hist) == 4116
    assert all(r["IDN"] == r["IDN"].strip() and r["IDN"] for r in cat)
    ids = Counter(r["IDN"] for r in cat)
    odd = sorted(v for v in ids if unusual(v))
    normal = [v for v in ids if v != "0" and v not in odd]
    print("S01 rows, zero, four digits, distinct four digits, other",
          len(cat), ids["0"], sum(ids[v] for v in normal), len(normal),
          sum(ids[v] for v in odd))
    print("all unusual by year", census(Counter(day(r["Date"]).year for r in cat
                                                if r["IDN"] in odd)))
    print("S24G explicit zero and blank", sum(str(r["WhaleID"]) == "0" for r in hist),
          sum(r["WhaleID"] in ("", None) for r in hist))
    pairs = list(pair(cat, hist, signature))
    print("S01 to S24G", census(Counter(k for _, _, k in pairs)))
    print("S24G to S01", census(Counter(k for _, _, k in pair(hist, cat, signature))))
    counts, missing, gained = Counter(), Counter(), Counter()
    for a, b, status in pairs:
        if status != "unique":
            continue
        x, y = a["IDN"], str(b["WhaleID"])
        if x == y:
            counts["both-zero" if x == "0" else "same-nonzero"] += 1
        elif x == "0":
            counts["S24G-only"] += 1
            gained[y] += 1
        elif y == "0":
            counts["S01-only"] += 1
            missing[x] += 1
        else:
            counts["different-nonzero"] += 1
    print("identity comparison", census(counts))
    print("labels only in S24G", census(gained))
    print("labels only in S01", census(missing))
    for v in odd:
        rows = [(a, b, k) for a, b, k in pairs if a["IDN"] == v]
        print(v, len(rows), "units", census(Counter(a["Unit"] for a, _, _ in rows)),
              "years", census(Counter(day(a["Date"]).year for a, _, _ in rows)),
              "types", census(Counter(a["CodaType"] for a, _, _ in rows)),
              "S24G", census(Counter(str(b["WhaleID"]) if b else k for _, b, k in rows)))
    for v in ("5987", "59871", "6070/6068"):
        rows = [r for r in hist if str(r["WhaleID"]) == v]
        print("S24G", v, "units", census(Counter(str(r["Unit"]) for r in rows)),
              "typed/noise", census(Counter("noise" if r["CodaName"] == "NOISE"
                                             else "typed" for r in rows)))
    for v in ("59871", "6070/6068"):
        unit, = {r["Unit"] for r in hist if str(r["WhaleID"]) == v}
        typed = Counter(str(r["WhaleID"]) for r in hist if r["Unit"] == unit
                        and r["CodaName"] != "NOISE" and str(r["WhaleID"]) != "0")
        print("S24G typed counts in unit of", v, census(typed))
        if v == "59871":
            for label in sorted(typed):
                rr = [r for r in hist if r["Unit"] == unit and str(r["WhaleID"]) == label]
                print("S24G type profile", label, census(Counter(str(r["CodaName"]) for r in rr)))
    assert counts["different-nonzero"] == 0


if __name__ == "__main__":
    run(Path(sys.argv[1]))
