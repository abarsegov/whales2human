"""HS-01. python -I hawaii_selection.py /path/to/T1539/experiments"""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from math import exp, log1p
from pathlib import Path
import sys

import numpy as np

PINS = {
    "array_codas.py": "e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f",
    "hawaii_coda_effect_clicks.py": "0a387377021dd41a616d3fc394a633cb93804eb5167ce9610159b168931952e1",
    "hawaii_codas.py": "67e400156ea3275e772af5e6848960acf30674052a1ee757999bd127b0ede4e0",
    "hawaii-coda-effect-clicks.txt": "3851cb7e8315a95fc26818d81e75218a1eb765d272f47a72d2602bb289952b93",
    "hawaii-coda-effect-detections.csv": "85209eb8d27aaa40946683d54ae32dab389302ac045e5b0bece9205d348ee071",
    "hawaii-coda-effect-minutes.txt": "e7cd5d1b4913829ff6911e5fbbcd09ca23a1dd3fcd77494aa85945004c92f156",
    "hawaii-codas-encounters.csv": "eab3b6e9d7036b249976301294306b77fd3765792a59cb72f627be4533fb0ec6",
    "hawaii-codas-minutes.csv": "f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8",
    "hawaii-codas.csv": "1bb15368f266b4dee2a23009fc4eba2723c31e5c9d32276ac1fecde34a0bbea8",
    "hawaii-codas.md5": "8d35bd7fc231087d44e7a054ca3c4f17e8a9d6168844dfa42e1a6bc22d25fbb8",
}


def read(root):
    for name, pin in PINS.items():
        if sha256((root/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != pin:
            raise ValueError(name)

    def table(name):
        with (root/name).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    codas = table("hawaii-codas.csv")
    groups = {r["encounter"]: r for r in table("hawaii-codas-encounters.csv")}
    meta = {f'{r["date"]}-{r["detection"]}':r for r in table("hawaii-coda-effect-detections.csv")}
    minutes = defaultdict(list)
    for m in table("hawaii-codas-minutes.csv"):
        minutes[m["encounter"]].append(m)
    source = defaultdict(dict)
    for line in (root/"hawaii-coda-effect-minutes.txt").read_text().splitlines():
        digest, f, dets = line.split()
        for d in dets.split(","):
            source[d][Path(f).stem] = (digest, f)
    tracks = defaultdict(dict)
    for line in (root/"hawaii-codas.md5").read_text().splitlines():
        digest, f, key = line.split()
        tracks[key][Path(f).stem] = (digest, f)
    clicks = {}
    for line in (root/"hawaii-coda-effect-clicks.txt").read_text().splitlines():
        name, digest, *packed = line.split()
        arr = np.array([v.split("/") for v in packed], dtype="<i4").reshape(-1,2)
        arr[:,0] = arr[:,0].cumsum()
        if sha256(arr.tobytes()).hexdigest() != digest or meta[name]["table_sha256"] != digest:
            raise ValueError("click table " + name)
        assert name not in clicks
        clicks[name] = (arr / (1e5, 1e4)).T
    assert len(groups) == 50 and sum(map(len,minutes.values())) == 2915
    print("pinned click tables", len(clicks), "minutes", sum(map(len,minutes.values())))
    return codas, groups, meta, minutes, source, tracks, clicks


def when(stem):
    return datetime.strptime("".join(stem.split("_")[1:3]), "%Y%m%d%H%M%S")


def wire(r):
    return r["pair"], int(r["far"]), float(r["ratio"])


def prepare(data):
    _, groups, meta, minutes, source, tracks, clicks = data
    cache, coverage = {}, Counter()
    for key in groups:
        if len(key) == 10:
            continue
        if key not in clicks:
            coverage["no table"] += 1
            continue
        m, g = meta[key], groups[key]
        raw = source[m["cruise"]+"-"+m["detection"]]
        if wire(m) != wire(g) or raw != tracks[key]:
            coverage["manifest or wiring"] += 1
            continue
        mins = sorted(minutes[key], key=lambda x:when(x["file"]))
        stems = [z["file"] for z in mins]
        if stems != sorted(raw, key=when):
            coverage["minutes"] += 1
            continue
        starts = [(when(f)-when(stems[0])).total_seconds() for f in stems]
        t, d = clicks[key]
        cache[key] = []
        coverage["eligible tables"] += 1
        for i, minute in enumerate(mins):
            status = "ok"
            offset = starts[i]
            if float(minute["seconds"]) != 60:
                status = "short"
            elif ((i and offset-starts[i-1] < 60)
                  or (i+1 < len(starts) and starts[i+1]-offset < 60)):
                status = "ambiguous minute"
            elif i and offset-starts[i-1] == 60 and float(mins[i-1]["seconds"]) < 60:
                status = "prior cut"
            in_file = (t >= offset) & (t < offset + 60)
            if status == "ok" and int(minute["clicks"]) != in_file.sum():
                status = "count disagreement"
            cache[key].append((float(minute["start"]), status, t[in_file]-offset, d[in_file],
                               int(minute["clicks_other_species"])))
    print("encounters", dict(coverage))
    return cache


def score(sharp, sd, n):
    return 1/(1+exp(2.16 - .336*sharp + .804*log1p(n) + .818*log1p(100*sd)))


def change(p, n, future):
    factor = ((1+n)/(1+n-future))**.804
    return p*factor/(1-p+p*factor)


def check(row, tables):
    a, b = float(row["start"]), float(row["end"])
    key = row["encounter"]
    if key not in tables:
        return "no aligned table"
    found = [z for z in tables[key] if z[0]+3.0002 < a and b < z[0]+56.9998]
    if len(found) != 1:
        return "edge or gap"
    base, flag, t, d, high = found[0]
    if flag != "ok":
        return flag
    a -= base
    b -= base
    delay = float(row["delay_ms"])
    near = abs(d-delay) < .999
    if not all(np.any(near & (abs(t-u) < .0002)) for u in (a,b)):
        return "endpoints"
    # Lower bounds from the low-frequency stream, excluding rounding zones.
    previous = int(np.sum(near & (t > a-2.9998) & (t < a-.0002)))
    following = int(np.sum(near & (t > b+.0002) & (t < b+2.9998)))
    short = int(np.sum(near & (t > b+.0002) & (t < b+1.9998)))
    n = int(row["near"])
    assert previous + following <= n, (key, row["start"], n, previous, following)
    prob = float(row["likely"])
    lower, upper = max(0., prob-.005), min(1., prob+.005)
    sharp, sd = float(row["sharp_db"]), float(row["delay_sd_ms"])
    slo = score(sharp-.05, sd+.0005, n)
    shi = score(sharp+.05, max(0,sd-.0005), n)
    assert slo <= upper+1e-10 and shi >= lower-1e-10, (key, prob, slo, shi)
    # Conservative lower bound from published probability alone. Check its
    # consistency against the full score equation for rounded covariates.
    low = change(lower,n,following)
    assert abs(change(slo,n,following) - score(sharp-.05,sd+.0005,n-following)) < 1e-10
    assert low <= score(sharp+.05,max(0,sd-.0005),n-following)+1e-10
    return dict(previous=previous, following=following, short=short, high=high, n=n,
                below=prob<.50, up=low>.4950000001, strict=low>.5000000001,
                possible=change(upper,n,n-previous)>=.495-1e-10,
                two=change(lower,n,short)>.4950000001, low=low,
                eq=score(sharp-.05,sd+.0005,n-following)>.4950000001)


def summarize(label, cases):
    negative = [r for r in cases if r["below"]]
    changed = [r for r in negative if r["up"]]
    print(label, "eligible", len(cases), "below", len(negative), "future seen",
          sum(r["following"] > 0 for r in cases), "promotions", len(changed),
          "to possible", sum(r["possible"] for r in negative), "fields",
          len({r["field"] for r in changed}), "above .5", sum(r["strict"] for r in changed),
          "2s", sum(r["two"] for r in changed), "both bounds", sum(r["eq"] for r in changed))


def main(root):
    data = read(root)
    codas, _, meta = data[:3]
    numbered = [r for r in codas if len(r["encounter"]) > 10]
    likely = [r for r in numbered if float(r["likely"]) >= .5]
    counts = (len(codas), sum(float(r["likely"]) >= .5 for r in codas),
              len(likely), sum("endfire" not in r["flags"] for r in likely))
    print("baseline", counts, "numbered", len(numbered))
    assert counts == (2802,881,166,105)
    tables = prepare(data)
    rows = []
    why = Counter()
    for r in numbered:
        if "endfire" in r["flags"]:
            why["endfire"] += 1
            continue
        result = check(r, tables)
        if isinstance(result,str):
            why[result] += 1
            continue
        why["kept"] += 1
        source = meta[r["encounter"]]
        rows.append(dict(result, field=source["encounter"], part=source["by_encounter"],
                         key=r["encounter"], start=r["start"], flag=r["flags"], p=r["likely"]))
    print("flow", dict(why))
    assert sum(why.values()) == len(numbered)
    summarize("all numbered except endfire", rows)
    for part in sorted({r["part"] for r in rows}):
        local = [r for r in rows if r["part"] == part]
        summarize(part, local)
        summarize(part+" unflagged", [r for r in local if not r["flag"]])
        summarize(part+" no high", [r for r in local if not r["high"]])
    print("certified rows: encounter start field partition p total previous future first2 lower flags")
    for r in rows:
        if r["below"] and r["up"]:
            print(r["key"], r["start"], r["field"], r["part"], r["p"], r["n"], r["previous"],
                  r["following"], r["short"], "%.6f" % r["low"], r["flag"] or "-")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
