"""FL33. Bounds from paired file coverage. Never join local track numbers."""
import csv
import gzip
import io
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import TREE, HERE, tables, read, assemble, sample, digest

R = ("BLE2018-384", "BLE2019-705")


def stamp(file):
    return datetime.strptime(file, "%Y%m%dT%H%M%SZ")


def pairs():
    spec = TREE + ":experiments/two-landers/table.csv.gz"
    oid = subprocess.check_output(["git","rev-parse",spec], cwd=HERE, text=True).strip()
    assert oid == "818f080d34e4746f2ad9660d9c18bc3f7f86780a"
    raw = subprocess.check_output(["git","show",spec],cwd=HERE)
    records = list(csv.DictReader(io.StringIO(gzip.decompress(raw).decode("utf8"))))
    assert len(records) == 824 and len({x["whale"] for x in records}) == 235
    assert all(r["recording_384"].startswith("AMAR384.") and
               r["recording_705"].startswith("AMAR705.") for r in records)
    p = sorted({(r["recording_384"].split(".")[1],r["recording_705"].split(".")[1])
                for r in records})
    assert len(p) == 98 and len({a[:8] for a,_ in p}) == 12
    return p


def overlap(t, gap, side, length, prior):
    # Other-clock issue times range over the OPEN interval (middle-2,middle+2).
    middle = t + (gap-51)*(1 if side == 0 else -1)
    lo, hi = middle-2, middle+2
    possible = length-60 >= prior and hi > prior and lo < length-60
    certain = lo >= prior and hi <= length-60
    # Every breakpoint in s is integral. Exact half seconds cover interiors
    # and integer offsets cover every possible interior endpoint.
    checked = []
    for s2 in range(99,106):
        other = 2*(t-gap)+s2 if side else 2*(t+gap)-s2
        checked.append(2*prior <= other and other + 120 <= 2*length)
    assert (possible,certain) == (any(checked),all(checked))
    return possible,certain


def main():
    data = tables()
    files = pairs()
    lengths = {(rec,r["recording"]): int(r["seconds"]) for rec in R
               for r in read(data,"recordings/"+rec)}
    mapping = defaultdict(list)
    gaps = []
    for a, b in files:
        gap = int((stamp(a)-stamp(b)).total_seconds())
        assert 0 < gap < 540
        gaps.append(gap)
        for i, file in enumerate((a,b)):
            key = R[i], file
            other = R[1-i], (b,a)[i]
            assert key in lengths and other in lengths
            mapping[key].append(((a,b),gap,i,lengths[other]))
    print("paired files",len(files),"384 starts",len(set(a for a,b in files)),
          "705 starts",len(set(b for a,b in files)),"gap seconds",min(gaps),max(gaps))
    rows,_ = assemble(data)
    scored = sample(rows,1)
    assert digest(scored) == "c56cb00af17ed47fc9be2f7cc729bed9e351d93d4bb1ac90ff87a3f7b35caaf5"
    lag = [r for r in scored if r["lag"]]
    missing = [r for r in sample(rows,1,True,False) if r["y"] is None]
    assert [len(x) for x in (scored,lag,missing)] == [1898,308,525]
    print("cohort origin condition rows distinct-files dates blocks paired-files")
    for label, group in (("scored",scored),("earlier",lag),("missing",missing)):
        for origin in ("both",*R):
            assigned = defaultdict(list)
            for r in group:
                if origin != "both" and r["rec"] != origin:
                    continue
                t = 60*(r["m"]+1)
                key = r["rec"],r["file"]
                assert t+60 <= lengths[key]
                assigned["all"].append((r,None))
                for pair,gap,i,duration in mapping.get(key,()):
                    assigned["published"].append((r,pair))
                    for h in (0,120):
                        tests = overlap(t,gap,i,duration,h)
                        for mode,ok in zip(("some","every"),tests):
                            if ok:
                                assigned[str(60+h)+"s-"+mode].append((r,pair))
            for condition in ("all","published","60s-some","60s-every","180s-some","180s-every"):
                cases = assigned[condition]
                keys = {(r["rec"],r["file"],r["m"],r["b"]) for r,_ in cases}
                sources = {(r["rec"],r["file"]) for r,_ in cases}
                days = {r["day"] for r,_ in cases}
                blocks = sorted({r["block"] for r,_ in cases})
                targets = {pair for _,pair in cases if pair}
                print(label,origin,condition,len(keys),len(sources),len(days),len(blocks),
                      len(targets) if condition != "all" else "-")
                if origin == "both" and condition == "60s-some":
                    print("  blocks", *blocks)


if __name__ == "__main__":
    main()
