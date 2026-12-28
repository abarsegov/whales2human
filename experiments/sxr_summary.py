"""Reconcile the exact 16 kHz header roster and site/date coverage."""
from collections import Counter
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sxr_inventory import candidates, blocks, date


def census(cal, first, rest):
    rec = candidates(cal)
    rows = []
    for filename in [first, rest]:
        with open(filename, newline="") as fp:
            rows.extend(csv.DictReader(fp))
    assert [r["recording"] for r in rows] == list(rec)
    frames = {}
    for r in rows:
        assert int(r["rate"]) == 16000 and int(r["channels"]) == 4
        n = int(r["frames"])
        assert n > 0 and sum(n >= t*16000 for t in (360,420,480)) == int(r["cutoffs"])
        frames[r["recording"]] = n
    print("Deployment files duration-seconds(n) long-files long-dates long-blocks cutoffs bytes-for-long")
    for k in sorted({v["dep"] for v in rec.values()})+["all"]:
        names = [f for f in frames if k == "all" or rec[f]["dep"] == k]
        eligible = [f for f in names if frames[f] >= 360*16000]
        histogram = sorted(Counter(round(frames[f]/16000) for f in names).items())
        print(k, len(names), histogram, len(eligible), *blocks(map(date, eligible)),
              sum((frames[f] >= t*16000) for f in eligible for t in (360,420,480)),
              sum(int(rec[f]["parts"][0]["size"]) for f in eligible))
    return {f:n for f,n in frames.items() if n >= 360*16000}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    census(*sys.argv[1:])
