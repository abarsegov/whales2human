"""Bound the score using counts only. Python 3.12, standard library."""
import hashlib
import json
import sys
from fractions import Fraction as F
from math import ceil
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = F(1, 200)
FULL, LATE = "0_10000000", "70200_10000000"
SPANS = (FULL, LATE, "0_54000", "54000_70200")
ORIGINS = ("nominal", "field", "minus_one", "plus_one")


def load(directory):
    snapshots = {}
    for line in (HERE/"inputs.txt").read_text(encoding="ascii").splitlines():
        digest, name = line.split()
        raw = (directory/name).read_bytes()
        git_blob = f"blob {len(raw)}".encode() + bytes([0]) + raw
        assert hashlib.sha1(git_blob).hexdigest() == digest
        snapshots[name] = json.loads(raw)
    a = snapshots["expected/deadlines.json"]
    b = snapshots["expected/forecast.json"]["nominal"]["one_bad"]
    c = snapshots["order-certificate.json"]
    assert len(snapshots) == 3
    row = a["nominal"][FULL]
    assert row["n"] == b["n"] == c["decisions"] == 2503
    assert row["oracle"]["pairs"] == len(c["choices"]) == 44
    assert row["receiver"] == b["counts"]["recipient"] == 13
    assert row["triggers"] == sum(b["counts"].values()) == 88
    assert b["multiple"] == 0
    for name in ORIGINS:
        panels = a[name]
        assert set(panels) == set(SPANS)
        for field in ("n", "triggers", "receiver"):
            assert panels[FULL][field] == sum(panels[k][field] for k in SPANS[1:])
    return a


def slots(panels, key):
    full = panels[FULL]["oracle"]["pairs"]
    late = panels[LATE]
    panel = panels[key]
    if "oracle" in panel:
        possible = panel["oracle"]["pairs"]
    else:
        if (late["triggers"] == 2*late["oracle"]["pairs"] and
                late["oracle"]["collisions"] == panels[FULL]["oracle"]["collisions"] == 0):
            full -= late["oracle"]["pairs"]
        possible = min(full, panel["triggers"])
    assert 0 <= panel["receiver"] <= possible <= panel["triggers"] <= panel["n"]
    return possible, min(panel["triggers"], 2*possible)


def root(k, power):
    lo, hi = F(1), F(k)
    for _ in range(100):
        mid = (lo + hi)/2
        if mid**power <= k:
            lo = mid
        else:
            hi = mid
    assert lo**power <= k <= hi**power
    return lo, hi


def maxima(k):
    # Monotone functions of cube root and square root respectively.
    real = tuple((x-1)*(x+1)**3/(x*x+x+1)**2 for x in root(k, 3))
    conditional = tuple(((x-1)/(x+1))**2 for x in root(k, 2))
    return real, conditional


def required(n, bound):
    lo, hi = bound
    count = ceil(n*GOAL/lo)
    assert (count-1)*hi < n*GOAL <= count*lo
    assert (count+1)*lo > n*GOAL
    return count


def status(n, m, bound):
    lo, hi = bound
    if m*hi < n*GOAL:
        return "short"
    assert m*lo >= n*GOAL
    return "room"


def factor(n, m):
    assert m > n*GOAL
    lo, hi = F(1), F(2)
    while status(n, m, maxima(hi)[0]) == "short":
        lo, hi = hi, hi*2
    while hi-lo >= F(1, 10**9):
        mid = (lo+hi)/2
        if status(n, m, maxima(mid)[0]) == "short":
            lo = mid
        else:
            hi = mid
    assert m*maxima(lo)[0][1] < n*GOAL <= m*maxima(hi)[0][0]
    return lo, hi


def decimal(x, places=9, upper=True):
    scale = 10**places
    u = ceil(x*scale) if upper else (x*scale)//1
    return f"{u//scale}.{u%scale:0{places}d}"


def main():
    data = load(Path(sys.argv[1]))
    real, expected = maxima(2)
    print("three pinned summaries. nominal full n, count and alarms verified")
    for label, (lo,hi) in zip(("realized", "conditional"), (real, expected)):
        print(label, "per alarm", decimal(lo,12,False), decimal(hi,12))
        print(label, "minimum fraction", decimal(GOAL/hi,12,False), decimal(GOAL/lo,12))
    print("origin span n observed possible both need_real need_mean upper_observed upper_real status upper_mean status upper_both status")
    for name in ORIGINS:
        for key in SPANS:
            panel = data[name][key]
            n, fired = panel["n"], panel["receiver"]
            m, both = slots(data[name], key)
            print(name,key,n,fired,m,both,required(n,real),required(n,expected),
                  decimal(real[1]*fired/n),decimal(real[1]*m/n),status(n,m,real),
                  decimal(expected[1]*m/n), status(n,m,expected),
                  decimal(real[1]*both/n),status(n,both,real))
    for key in (FULL, LATE):
        n = data["nominal"][key]["n"]
        m, _ = slots(data["nominal"],key)
        lo, hi = factor(n,m)
        print("minimum odds cap under ideal outcomes",key,decimal(lo,9,False),decimal(hi,9))


if __name__ == "__main__":
    main()
