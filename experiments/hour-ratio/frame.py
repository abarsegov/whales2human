"""Reconstruct the pilot membership, coverage and published counts from the tables."""
import csv
import gzip
import hashlib
import io
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUTS = """b502355acc0b3231861f04d2683c0fb4759122d116285d76d97c0a387f09f693  experiments/slow-audience/2023-around.csv
c810d492cb227a1ab563a370ca8c2e90f7947df3eb05d785d908dd9e8bab7d73  experiments/slow-audience/2024-around.csv
173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b  experiments/slow-listeners/2023-bouts.csv
65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31  experiments/slow-listeners/2024-bouts.csv
fbfa02d1a1974b3473dbc789e16ffdf706f8f204e8388588cf2dc9c6f11a4358  experiments/whale-minutes/hours/2023.csv.gz
69dab2e80a7ef4a7646b196cd433ebbe07ccede7349c7b7611420e7995e5cb11  experiments/whale-minutes/hours/2024.csv.gz"""
PILOT = "992c87b61a545fe0c2008e9b79d38953e636334f"


def checked_csv(path, expected):
    data = path.read_bytes()
    if path.suffix == ".csv":
        data = data.replace(b"\r\n", b"\n")
    if expected == PILOT:
        assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest() == PILOT
    else:
        assert hashlib.sha256(data).hexdigest() == expected, path.name
    if path.suffix == ".gz":
        data = gzip.decompress(data)
    return list(csv.DictReader(io.StringIO(data.decode("utf8"))))


def hour(s):
    d = datetime.strptime(s[:11],"%Y%m%dT%H").replace(tzinfo=timezone.utc)
    return int(d.timestamp())//3600


def frame(pilot, verbose=False):
    sources = {}
    for line in INPUTS.splitlines():
        h, name = line.split()
        sources[Path(name).name] = checked_csv(ROOT/name,h)
    cells = {}
    for z in checked_csv(pilot,PILOT):
        group = z.pop("season"), z.pop("stratum")
        assert group not in cells
        cells[group] = {name:int(v) for name,v in z.items()}
    assert len(cells)==10
    days, weeks, calls, uses = set(),set(),set(),Counter()
    result = {}
    for year,recorder in [("2023","AMAR700"),("2024","AMAR370")]:
        inventory = {hour(z["hour"]):(int(z["recordings"]),int(z["listened"]))
                     for z in sources[year+".csv.gz"]}
        heard, focal = defaultdict(dict), defaultdict(list)
        for z in sources[year+"-around.csv"]:
            d,t = z["recording"].split(".")
            h = hour(t)
            assert d==recorder and t not in heard[h]
            heard[h][t] = [float(v) for v in z["bearings"].split()]
        for z in sources[year+"-bouts.csv"]:
            d,t = z["recording"].split(".")
            assert d==recorder and t in heard[hour(t)]
            focal[hour(t)].append(float(z["bearing"]))
        stats = Counter(focals=len(focal),weeks=len({v//168 for v in focal}))
        gaps = defaultdict(list)
        for h, angles in focal.items():
            for offset in range(-3,4):
                if not offset:
                    continue
                s = h + offset
                side = "after" if offset>0 else "before"
                if s in heard:
                    assert inventory[s] == (3,3) and len(heard[s])==3
                    for bearings in heard[s].values():
                        for b in bearings:
                            stats[side] += int(min(min((b-a)%360,(a-b)%360) for a in angles)>60)
                else:
                    assert inventory[s] == (3,0)
                    stats["missing_"+side] += 1
                    gaps[s].append((h,side))
        result[year] = stats
        pools = defaultdict(list)
        for s, links in gaps.items():
            sides = {side for h,side in links}
            role = "both" if len(sides)>1 else links[0][1]+("-single" if len(links)==1 else "-repeat")
            token = f"T2122-pilot-20261227-v1|{year}|{s}".encode()
            pools[role].append((hashlib.sha256(token).digest(),s))
        assert len(pools)==5
        for role, pool in pools.items():
            row = cells[year,role]
            n = 8 if role=="both" else (14 if role.endswith("single") else 6)
            assert (len(pool),n)==(row["N"],row["n"])
            for _,s in sorted(pool)[:n]:
                days.add(s//24)
                for h,side in gaps[s]:
                    weeks.add((year,h//168))
                    calls.add((year,h))
                    uses[side] += 1
        if verbose:
            print(year,"distinct missing hours",len(gaps),dict(sorted(stats.items())))
    total = result["2023"]+result["2024"]
    assert [total[k] for k in ("focals","weeks","before","after","missing_before","missing_after")]==[428,56,3193,3105,687,689]
    assert (len(days),len(calls),len(weeks),uses["before"],uses["after"])==(74,117,38,69,73)
    sums = sum((Counter(r) for r in cells.values()),Counter())
    assert (sums["N"],sums["n"],sums["eligible"])==(1005,96,75)
    if verbose:
        print("dates",len(days),"focals",len(calls),"weeks",len(weeks),"uses",uses["before"],uses["after"])
        print("pilot input",sums["eligible"],"eligible of",sums["n"],"sampled from",sums["N"])
    return cells, result


if __name__ == "__main__":
    frame(Path(sys.argv[1]),True)
