"""FL30. Assemble the exact T-4784 risk sets from immutable Git objects."""
import csv
import gzip
import hashlib
import io
import math
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
TREE = "5fe5c07a9e9255d59b8215a760015a361a9e8531"
LIMIT = math.cos(math.radians(15))
FIELDS = ("interval", "clicks", "loud", "height")


def tables():
    hashes = (HERE / "inputs.txt").read_text(encoding="utf8").splitlines()
    assert len(hashes) == 14
    tables = {}
    for line in hashes:
        digest, name = line.split()
        raw = subprocess.check_output(["git", "show", TREE + ":" + name], cwd=HERE)
        assert hashlib.sha256(raw).hexdigest() == digest, name
        if name.endswith(".gz"):
            raw = gzip.decompress(raw)
        tables[name.split("whale-minutes/")[1].split(".csv")[0]] = raw
    return tables


def read(data, key):
    return csv.DictReader(io.StringIO(data[key].decode("utf-8-sig")))


def direction(row):
    h, a = (math.radians(float(row[k])) for k in ("height", "bearing"))
    return math.cos(h)*math.cos(a), math.cos(h)*math.sin(a), math.sin(h)


def valid(row):
    return row and int(row["clicks"]) >= 15 and all(row[k] for k in ("interval", "loud", "height", "bearing"))


def dep(row):
    return int(row["depth"]) if row and row["depth"] else None


def decisions(history, first, m, start):
    t = 60*(m+1)
    angle = math.tau*((start+t) % 86400)/86400
    here = {i: r for i, r in history.get(m, {}).items()
            if i in first and first[i]+150 <= t and valid(r)}
    vec = {i: direction(r) for i, r in here.items()}
    issues, eligible = [], 0
    for i in sorted(here):
        prev, cur = history.get(m-1, {}).get(i), here[i]
        if not valid(prev):
            continue
        eligible += 1
        others = tuple(j for j in sorted(here) if j != i and dep(here[j]) is not None and
                       math.fsum(x*y for x, y in zip(vec[i], vec[j])) <= LIMIT)
        if not others:
            continue
        d, last = dep(cur), dep(prev)
        x = None
        if d is not None:
            x = (d, d-last if last is not None else 0, int(last is None),
                 *(float(r[k]) for r in (prev, cur) for k in FIELDS),
                 len(others), math.sin(angle), math.cos(angle))
        issues.append((i, others, x, fmean(dep(here[j]) for j in others)))
    return eligible, issues


def assemble(data, checks=False):
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in read(data, "days")}
    rows, counts = [], [Counter(), Counter()]
    for rec in sorted(x["recorder"] for x in read(data, "recorders") if x["recorder"].startswith("BLE")):
        first, files = defaultdict(dict), {r["recording"]: r for r in read(data, "recordings/"+rec)}
        for w in read(data, "whales/"+rec):
            if int(w["steady"]) >= 60 and .5 <= float(w["uneven"] or -1) < 10:
                first[w["recording"]][int(w["whale"])] = int(w["first"])
        minutes = defaultdict(lambda: defaultdict(dict))
        for r in read(data, "minutes/"+rec):
            ids = minutes[r["recording"]][int(r["minute"])]
            assert int(r["whale"]) not in ids
            ids[int(r["whale"])] = r
        for file in sorted(minutes):
            info = files[file]
            side = int(file >= "2019")
            c = counts[side]
            c["files"] += 1
            if float(info["fit"] or -1) < 70 or kinds[rec, file[:8]] == "other":
                c["excluded"] += 1
                continue
            col = minutes[file]
            time = datetime.strptime(file, "%Y%m%dT%H%M%SZ")
            sec = time.hour*3600 + time.minute*60 + time.second
            donors = defaultdict(list)
            for m in range(1, int(info["seconds"])//60-1):
                n, batch = decisions(col, first[file], m, sec)
                if checks:
                    prefix = {k: v for k, v in col.items() if k <= m}
                    assert (n, batch) == decisions(prefix, first[file], m, sec)
                    prefix[m+1] = {i: dict(r, depth="1499", clicks="999", height="-87")
                                   for i, r in col.get(m, {}).items()}
                    assert (n, batch) == decisions(prefix, first[file], m, sec)
                    c["prefix"] += 1
                c["histories"] += n
                c["no_peer"] += n-len(batch)
                for i, peers, x, a in batch:
                    trail = donors[i, peers]
                    lag = next(((k, u) for k, u in reversed(trail) if k <= m-2), None)
                    trail.append((m, a))
                    y = dep(col.get(m+1, {}).get(i))
                    rows.append(dict(rec=rec, file=file, day=time.toordinal(), m=m,
                                     b=i, peers=peers, x=x, a=a, lag=lag, y=y, side=side))
    for side in range(2):
        subset = [r for r in rows if r["side"] == side]
        days = sorted({r["day"] for r in subset})
        last, blocks = 0, {}
        for d in days:
            if d > last+1:
                name = datetime.fromordinal(d).strftime("%Y%m%d")
            blocks[d], last = name, d
        for r in subset:
            r["block"] = blocks[r["day"]]
        assert (len(subset), sum(r["y"] is not None for r in subset)) == [(2034,1115),(3583,2085)][side]
    return rows, counts


def sample(rows, side, known=True, observed=True):
    return [r for r in rows if r["side"] == side and
            (not known or r["x"] is not None) and (not observed or r["y"] is not None)]


def digest(rows):
    h = hashlib.sha256()
    for r in rows:
        key = [r["rec"], r["file"], r["m"], r["b"], ",".join(map(str,r["peers"]))]
        h.update(("|".join(map(str,key)) + "\n").encode())
    return h.hexdigest()


def support(rows):
    return (len(rows), len({(r["rec"],r["file"],r["b"]) for r in rows}),
            len({(r["rec"],r["file"]) for r in rows}),
            len({r["day"] for r in rows}), len({r["block"] for r in rows}))


def main():
    rows, counts = assemble(tables(), checks=True)
    print("verified", 14, "Git objects", TREE)
    print("rows tracks files days blocks")
    for side, c in enumerate(counts):
        print("split", side, dict(c))
        for label, subset in [
            ("issued", sample(rows,side,False,False)), ("parent-scored", sample(rows,side,False)),
            ("current", sample(rows,side,True,False)), ("scored", sample(rows,side)),
            ("lag-scored", [r for r in sample(rows,side) if r["lag"]])]:
            print(label, *support(subset), digest(subset))
    test = sample(rows, 1)
    files = defaultdict(list)
    for r in test:
        files[r["rec"],r["file"]].append((r["y"]-r["x"][0])**2)
    base = math.sqrt(fmean(fmean(v) for v in files.values()))
    assert len(test) == 1898 and round(base, 2) == 43.03
    print("repeat current", format(base,".8f"))


if __name__ == "__main__":
    main()
