"""RNG29. Reconstruct the #4654 cohort from the two frozen Git revisions."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from math import cos, dist, isfinite, radians, sin
from typing import NamedTuple
import csv
import gzip
import io
import subprocess
import sys

SOURCE = "88082edaae8bec698a3e16959898439d24224b44"
PLAN = "17a427defdd6b1d084c02b253203027dbef7eb91"
MANIFEST = "24c71f393fcaa7dbcb194f0b253cedf865a3e3c4a6e760820c4eb2c32dfc9d3e"
SITES = ("BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705")
EPS = 1e-9
# Published derived differences (period order, ordinal/run, two inward
# signs in metres, two signed approaches in metres) from #4654 results.txt.
EXPECTED = [
    [4,32,18,8,239.403,-117.533],
    [6,32,56,70,-177.125,137.286],
    [8,32,34,44,70.887,-78.076],
    [14,32,54,22,115.074,-86.228],
    [33,42,62,24,-17.933,-19.837],
    [38,47,14,2,23.717,-66.74],
    [51,87,44,68,-11.521,111.851],
    [2,114,56,42,46.458,-11.123],
    [8,122,22,22,-32.989,229.94],
    [12,122,26,10,78.303,-18.161],
    [21,126,28,14,40.159,-3.443],
    [26,128,26,76,-17.249,221.915],
    [27,129,38,2,34.643,-45.077],
]


def read(repo):
    paths = ["days.csv"] + [f"{name}/{s}.csv.gz"
                            for name in ("whales", "recordings", "minutes") for s in SITES]
    names = [PLAN+":experiments/outer-depth/inputs.txt"]
    names += [SOURCE+":experiments/whale-minutes/"+p for p in paths]
    src = io.BytesIO(subprocess.check_output(["git","-C",repo,"cat-file","--batch"],
                                             input="".join(s+"\n" for s in names).encode()))
    def blob():
        _, kind, n = src.readline().split()
        assert kind == b"blob"
        val = src.read(int(n))
        assert src.read(1) == b"\n"
        return val
    expected = blob().decode().split()
    blobs = {k:blob() for k in paths}
    blobs["days.csv"] = blobs["days.csv"].replace(b"\r\n", b"\n")
    checks = [sha256(b).hexdigest() for b in blobs.values()]
    assert sorted(checks) == sorted(expected) and len(checks) == 13
    assert sha256("".join(f"{v}  {k}\n" for k,v in zip(paths,checks)).encode()).hexdigest() == MANIFEST
    def rows(s, table):
        raw = gzip.decompress(blobs[f"{table}/{s}.csv.gz"]) if s else blobs["days.csv"]
        return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    return rows


def num(row, k):
    return float(row.get(k) or "nan")


def usable(r):
    return (num(r,"steady") >= 60 and 0.5 <= num(r,"uneven") < 10 and
            not (num(r,"interval") >= 1.4 and num(r,"low") >= 0.9))


def position(r):
    return tuple(num(r,k) for k in ("range","bearing","depth"))


def xyz(p):
    radius, a, z = p
    return radius*cos(radians(a)), radius*sin(radians(a)), z


class Case(NamedTuple):
    period: str
    run: int
    ordinal: int
    center: tuple
    paths: tuple
    inward: tuple
    change: tuple


def pick(candidates, stop):
    # Find the first usable consecutive pair independently for each trio.
    all_trios = []
    for ids in combinations(sorted(candidates), 3):
        a, b, c = (candidates[i] for i in ids)
        times = a.keys() & b.keys() & c.keys()
        for m in sorted(t for t in times if 1 <= t < stop-1 and t-1 in times):
            if len({num(r[m],"depth") for r in (a,b,c)}) != 3:
                continue
            gaps = []
            for j in (m-1,m):
                ang = sorted(Decimal(r[j]["bearing"]) for r in (a,b,c))
                gaps.extend([ang[1]-ang[0],ang[2]-ang[1],360+ang[0]-ang[2]])
            if min(gaps) >= 20:
                all_trios.append((m,-min(gaps),ids))
                break
    if all_trios:
        m,_,ids = min(all_trios)
        return m, sorted(ids,key=lambda i:num(candidates[i][m],"depth"))


def episodes(repo):
    rows = read(repo)
    calendar = {}
    for r in rows(None,""):
        if r["recorder"] in SITES:
            key = r["recorder"],r["day"]
            assert key not in calendar
            calendar[key] = r["kind"]
    runs = defaultdict(list)
    run, prev = 0, -1
    for stamp in sorted({d for s,d in calendar}):
        day = datetime.strptime(stamp,"%Y%m%d").toordinal()
        run += int(day-prev > 1)
        runs[run].append(stamp)
        prev = day
    start = min(d for s,d in calendar if s == SITES[-1])
    end = max(d for s,d in calendar if s != SITES[-1])
    panel = {}
    for run,dates in runs.items():
        if dates[-1] < start or dates[0] > end:
            for d in dates:
                panel[d] = ("early" if dates[-1] < start else "late",run)
    chosen = []
    for site in SITES:
        files, tracks, minutes = {}, {}, {}
        for r in rows(site,"recordings"):
            f = r["recording"]
            assert f not in files
            files[f] = r
        for r in rows(site,"whales"):
            f = r["recording"]
            key = f,int(r["whale"])
            assert f in files and (site,f[:8]) in calendar and key not in tracks
            tracks[key] = usable(r)
        pool = defaultdict(lambda:defaultdict(dict))
        for r in rows(site,"minutes"):
            f, i, t = r["recording"],int(r["whale"]),int(r["minute"])
            assert (f,i,t) not in minutes
            minutes[f,i,t] = r
            if (tracks[f,i] and num(r,"interval") > 0
                    and all(isfinite(num(r,k)) for k in ("bearing","depth"))):
                pool[f][i][t] = r
        for f,r in files.items():
            if not (num(r,"whales") >= 3 and num(r,"fit") >= 70 and f[:8] in panel
                    and calendar[site,f[:8]] != "other"):
                continue
            selection = pick(pool[f], int(Decimal(r["seconds"]) // 60))
            if selection is None:
                continue
            period, run = panel[f[:8]]
            m, (u,mid,v) = selection
            center = position(minutes[f,mid,m])
            paths = tuple(tuple(position(minutes.get((f,i,t),{})) for t in (m,m+1))
                          for i in (u,v))
            chosen.append((period,f,site,run,center,paths))
    counts = Counter()
    for period,f,site,run,center,paths in sorted(chosen):
        counts[period] += 1
        valid = all(r >= 0 and isfinite(r) and -180 <= a <= 180 and 0 <= z <= 1500
                    for r,a,z in [center]+[x for path in paths for x in path])
        signs = tuple(s*(b[2]-a[2]) for (a,b),s in zip(paths,(1,-1)))
        assert valid == all(isfinite(v) for v in signs)
        delta = tuple(dist(xyz(a),xyz(center))-dist(xyz(b),xyz(center)) for a,b in paths)
        yield Case(period,run,counts[period],center,paths,signs,delta if valid else ())


def validated(repo, report=False):
    cases = list(episodes(repo))
    selected = []
    observed = []
    for period, target in [("early",(56,43,11,9,2,7,10,24)),("late",(38,31,6,13,7,6,4,14))]:
        group = [c for c in cases if c.period == period]
        full = [c for c in group if c.change]
        vertical = [c for c in full if min(c.inward)>0]
        selected.extend(vertical)
        tally = Counter((min(c.inward)>0,min(c.change)>EPS) for c in full)
        counts = (len(group),len(full),len({c.run for c in full}),len(vertical),
                  tally[True,True],tally[True,False],tally[False,True],tally[False,False])
        assert counts == target, counts
        if report:
            print(period, "issued complete runs inward both vertical-only spatial-only neither", *counts)
        for c in vertical:
            if min(c.change) < -EPS:
                observed.append([c.ordinal,c.run,*c.inward,*(round(x,3) for x in c.change)])
    assert observed == EXPECTED, observed
    if report:
        print("13 input hashes and manifest verified")
        print("13 strict episode keys, depth moves and both distance changes verified at 0.001 m")
    return selected


if __name__ == "__main__":
    validated(sys.argv[1], True)
