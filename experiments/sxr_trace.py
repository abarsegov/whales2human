"""After the forecast seal, independently locate the losses before issuance."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys


def links(old, new, limit):
    candidates = []
    for i, x in enumerate(old):
        a = set(x["ids"])
        assert max(a) < limit
        for j, y in enumerate(new):
            b = {k for k in y["ids"] if k < limit}
            n = len(a & b)
            if n >= 30 and n/len(a) >= .6 and n/len(b) >= .6:
                candidates.append((i, j))
    return {i:j for i,j in candidates if sum(i == u or j == v for u,v in candidates) == 1}


def peers(x, focal):
    result = set()
    for pair in x["graph"]:
        if focal in pair:
            k, = set(pair)-{focal}
            if "v" in x["tracks"][k]:
                result.add(k)
    return sorted(result)


def trace(coverage, folder, predictions):
    counts = defaultdict(Counter)
    forecasts = json.loads(predictions.read_bytes())
    sealed = {tuple(r["key"]):r for r in forecasts}
    found = set()
    with coverage.open(newline="") as fp:
        for row in csv.DictReader(fp):
            f = row["recording"]
            c = counts[f.split(".")[0]]
            for t in (240, 300, 360):
                if not row["native_frames"] or int(row["native_frames"]) < (t+120)*16000:
                    continue
                c["times"] += 1
                a, b = [json.loads((folder/f"{f}.{q}.json").read_bytes()) for q in (t-120, t)]
                x, y = a["tracks"], b["tracks"]
                c["current"] += len(y)
                c["two"] += len(y) >= 2
                for i, j in links(x, y, (t-126)*16000).items():
                    c["linked"] += 1
                    complete = ("v" in x[i], "v" in y[j], "previous" in y[j])
                    c["rate-mask-"+"".join(str(int(z)) for z in complete)] += 1
                    if all(complete):
                        prev, now = peers(a, i), peers(b, j)
                        c["old-peer"] += bool(prev)
                        c["new-peer"] += bool(now)
                        if prev and now:
                            c["both"] += 1
                            key = f, j, t
                            r = sealed[key]
                            assert (r["earlier"], r["old_set"], r["new_set"]) == (i, prev, now)
                            found.add(key)
    assert len(found) == len(forecasts) and found == set(sealed)
    print("Array times times-with-two current linked old-peer new-peer both")
    counts["all"] = sum(counts.values(), Counter())
    for k, c in sorted(counts.items()):
        print(k, *(c[n] for n in ("times","two","current","linked","old-peer","new-peer","both")))
    print("Speed availability among linked tracks in order: old, latest, preceding")
    for mask, n in sorted(counts["all"].items()):
        if mask.startswith("rate-mask-"):
            print(mask[-3:], n)
    for f, j, t in sorted(found):
        r = sealed[f, j, t]
        print(f, t, "focal", r["earlier"], j, "peers", r["old_set"], r["new_set"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    trace(*map(Path, sys.argv[1:]))
