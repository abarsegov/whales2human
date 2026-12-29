"""Rebuild the two derived-column encodings in W03, 50 ms only."""
import csv
import hashlib
import io
from fractions import Fraction as F
from pathlib import Path
import subprocess

TREE = "17a427defdd6b1d084c02b253203027dbef7eb91"
DIGEST = "72b11eed24a749b91aa6f5bf2cf1fbfd6a1a18118c57215a18b3b3ea4113f6a4"
D, Q, H = 250, 50, 25


def data():
    raw = subprocess.check_output(["git", "show", TREE+":experiments/paired-starts.csv"],
                                  cwd=Path(__file__).resolve().parent)
    assert hashlib.sha256(raw).hexdigest() == DIGEST
    rows = []
    for r in csv.DictReader(io.StringIO(raw.decode("utf8"))):
        b, margin = F(r["lag_ms"]), F(r["margin_ms"])
        a = b-margin
        y = int(r["both_split"])
        assert y == (b <= D < a)
        rows.append((r["date"], r["earlier"]+"/"+r["later"], b, a, y))
    assert len(rows) == 19 and sum(r[-1] for r in rows) == 3
    assert len(set(r[:2] for r in rows)) == len(rows)
    return rows


def rounded(v):
    return Q*((v+H)//Q)


def separate(b, second, events):
    # This intentionally models separately rounded derived columns.
    l, u = b-H, b+H
    if events:
        possible = l <= D and second+H > D
        certain = u <= D and second-H > D
    else:
        possible = l <= D and min(u,D)-(second-H) > D
        certain = u <= D and l-(second+H) >= D
    return True if certain else None if possible else False


def rebuild(rows, show=False):
    for events in (True,False):
        counts = []
        for date, loc, b, a, y in rows:
            r = rounded(b)
            s = rounded(a if events else b-a)
            point = r <= D < (s if events else r-s)
            cert = separate(r,s,events)
            assert cert is None or cert == y
            counts.append((date,loc,cert,point != y))
        for omit in ["all"] + sorted(set(row[0] for row in rows)):
            group = [r for r in counts if r[0] != omit]
            definite = sum(r[2] is not None for r in group)
            wrong = sum(r[3] for r in group)
            if omit == "all":
                assert (definite,wrong) == ((16,2) if events else (17,1))
                if show:
                    print("abstain",*[r[1] for r in group if r[2] is None],
                          "errors",*[r[1] for r in group if r[3]])
            if omit == "2018-05-20":
                assert (len(group),definite) == (13,11)
            if show:
                print("events" if events else "lag-margin", "omit",omit,
                      "n",len(group),"definite",definite,"point errors",wrong)


if __name__ == "__main__":
    rows = data()
    print("verified", DIGEST, "exact decisions", len(rows))
    rebuild(rows, True)
