"""Remeasure the focal outcome of T-1789 with a second acoustic pipeline."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import date
from functools import lru_cache
import gzip
from hashlib import sha1, sha256
from math import atan2, cos, degrees, fsum, isclose, isfinite, radians, sin
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import fmean, median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dwi_verify import verify_links, verify_gain

PINS = {
    "adeon/corrected/heading-windows.csv": "97998e1b4e8e4c86c78e5efb654b013186f14687",
    "adeon/corrected/vertical-forecasts.csv": "0599dcf3f82261d59ea4ca84c8390833a647dc83",
    "adeon/from-sound/tables/base/whales.csv": "c30cd0c6ed7edbd77f5e67a83bdf9b8e3407f1df",
    "adeon/from-sound/tables/base/windows.csv.gz": "b6af8716748e7d7be9315477da0347615e73c3ff",
    "adeon/from-sound/tables/h900/whales.csv": "8034387b6f34e35fb0da1feb047529665f17bbc7",
    "adeon/from-sound/tables/h900/windows.csv.gz": "de0cb5470a90ffccb4ae569c5a8ee0146ba0e76a",
    "adeon/test-files.csv": "79462a9c3fbdcf90aa913ee648c6447fda8c65cd",
    "depth-refresh/score.py": "4c2d6e5a913d5ff0c43c67dc240266076a4c754b"
}
GEOS = ("base", "h900")
TURNS = (0, 90, 180, 270)
FORECAST = "adeon/corrected/vertical-forecasts.csv"
ORIGINAL = "adeon/corrected/heading-windows.csv"


def records(path):
    reader = gzip.open if path.endswith(".gz") else open
    with reader(HERE/path, "rt", newline="", encoding="utf8") as fp:
        yield from csv.DictReader(fp)


def key(r):
    return r["recording"], int(r["whale"]), int(r["second"])


def old(q):
    return q[0], q[1], q[2]-120


def day(q):
    return q[0].split(".")[1][:8]


@lru_cache(None)
def ordinal(s):
    return date.fromisoformat(s).toordinal()


def name(stamp):
    return "AMAR705."+stamp+".flac"


def windows(which):
    if which == "original":
        return ORIGINAL
    return "adeon/from-sound/tables/"+which+"/windows.csv.gz"


def angles(which):
    data = defaultdict(lambda: defaultdict(dict))
    ids = set()
    if which != "original":
        for r in records("adeon/from-sound/tables/"+which+"/whales.csv"):
            f, j = name(r["recording"]), int(r["whale"])
            assert (f, j) not in ids
            ids.add((f, j))
            data[f][j] = {}
    seen = set()
    for r in records(windows(which)):
        f = r["recording"] if which=="original" else name(r["recording"])
        i, k = int(r["whale"]), int(r["window"])
        assert which=="original" or (f, i) in ids
        assert (f, i, k) not in seen
        seen.add((f, i, k))
        x = float(r["bearing"] or "nan")
        if isfinite(x):
            data[f][i][k] = x
    return dict(data)


def wrap(x):
    return (x+180)%360-180


def offsets(first, second):
    out = []
    for f in sorted(first.keys() & second.keys()):
        for x in first[f].values():
            for y in second[f].values():
                ks = sorted(x.keys() & y.keys())
                if len(ks) < 3:
                    continue
                for sign in (1, -1):
                    z = [y[k]-sign*x[k] for k in ks]
                    a = degrees(atan2(fsum(map(sin,z)), fsum(map(cos,z))))
                    out.append((ordinal(day((f,))), sign, wrap(a)))
    return out


def frame(training, held):
    best = None
    for sign in (1,-1):
        x = sorted(a for d,s,a in training if s==sign and abs(d-ordinal(held))>1)
        assert x
        triple = [v+shift for shift in (-360,0,360) for v in x]
        def hits(g):
            return bisect_left(triple,g+3)-bisect_right(triple,g-3)
        g = max((k/2 for k in range(-360,360)), key=hits)
        n = hits(g)
        assert n > 0 and n == sum(abs(wrap(a-g))<3 for a in x)
        adjusted = wrap(g+median(wrap(a-g) for a in x if abs(wrap(a-g))<4))
        if best is None or n>best[0]:
            best = (n, sign, adjusted)
    return best


def link(first, second, t, sign, yaw):
    edges = []
    for i,x in first.items():
        for j,y in second.items():
            dist = [abs(wrap(degrees(y[k]-sign*x[k])-yaw)) for k in sorted(x.keys() & y.keys())
                    if 30*(k+1) <= t-6]
            if len(dist)>=2 and median(dist)<=6:
                edges.append((i,j))
    a = Counter(i for i,j in edges)
    b = Counter(j for i,j in edges)
    unique = {i:j for i,j in edges if a[i]==b[j]==1}
    assert unique == verify_links(first, second, t, sign, radians(yaw))
    return unique, a


def associations(preview=False):
    for path,pin in PINS.items():
        raw = (HERE/path).read_bytes()
        assert sha1(b"blob %d\0" % len(raw)+raw).hexdigest()==pin, path
    files = {r["file"].split("/")[-1] for r in records("adeon/test-files.csv")}
    keys = [key(r) for r in records(FORECAST)]
    assert len(set(keys)) == len(keys) == 629 and all(q[0] in files for q in keys)
    index = set(keys)
    cases = sorted(q for q in keys if old(q) in index)
    dates = sorted(set(map(day, cases)))
    assert len(cases)==257 and len(dates)==13 and all(q[2]%60==0 for q in cases)
    orig = angles("original")
    all_links, hashes = {}, {}
    if preview:
        print("Git pins",len(PINS),"updates/files/dates",len(cases),len({q[0] for q in cases}),len(dates))
    for label in GEOS:
        second = angles(label)
        assert set(second) <= files
        training = offsets(orig, second)
        settings = {d:frame(training,d) for d in dates}
        if preview:
            print(label,"date signs",sorted(Counter(x[1] for x in settings.values()).items()),
                  "yaw degrees",*(f"{fn(x[2] for x in settings.values()):.4f}" for fn in (min,max)))
        receipt = []
        for shift in TURNS:
            result, statuses = {}, Counter()
            for q in cases:
                f,i,t = q
                _, s, yaw = settings[day(q)]
                uniq, counts = link(orig.get(f,{}), second.get(f,{}),t,s,yaw+shift)
                if i in uniq:
                    status = "unique"
                    result[q] = uniq[i]
                elif f not in second:
                    status = "file missing"
                elif counts[i]:
                    status = "ambiguous"
                else:
                    status = "no candidate"
                statuses[status] += 1
                receipt.append((shift,q,status,result.get(q)))
            all_links[label,shift] = result
            if preview:
                print(label, shift, "links/files/dates",len(result),len({q[0] for q in result}),
                      len(set(map(day,result))),"others",*(statuses[k] for k in ("file missing","no candidate","ambiguous")))
                if not shift:
                    print("missing dates", sorted(set(dates)-set(map(day,result))))
        hashes[label] = sha256(repr(receipt).encode()).hexdigest()
        if preview:
            print(label, "locked", hashes[label])
    return cases, all_links, hashes


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode = sys.argv[1]
    cases, links, hashes = associations(mode=="links")
