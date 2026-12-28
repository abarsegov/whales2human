"""SXQ. Verify all date-disjoint recordings in the low-frequency sample."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sxp_input import BASE, channels, check, date, length
from sxq_inventory import data


def roster(cal):
    all_files = data(cal)
    out = {}
    for f, v in sorted(all_files.items()):
        if not (v["valid"] and v["good"]) or v["date_a"] or v["date_b"]:
            continue
        assert v["low"] and not (v["in_a"] or v["in_b"])
        parts = [(p["name"].removeprefix("adeon/audio/"), int(p["size"]), p["sha256"])
                 for p in v["parts"]]
        assert all(p.startswith(v["site"]+"/") for p, _, _ in parts)
        out[f] = v["site"], v["cal"], parts
    assert len(out) == 18 and len({date(f) for f in out}) == 12
    assert len({Path(p).name for _, _, g in out.values() for p, _, _ in g}) == 72
    return len(all_files), out


def report(cal):
    n, data = roster(cal)
    print("Sample recordings, recordings, dates", n, len(data), len(set(map(date, data))))
    print("Recorder, recordings, dates, objects, bytes")
    for rec in sorted({f.split(".")[0] for f in data}):
        names = [f for f in data if f.startswith(rec+".")]
        parts = [item for f in names for item in data[f][2]]
        print(rec, len(names), len(set(map(date, names))), len(parts), sum(size for _, size, _ in parts))
    print("Total objects and bytes", 4*len(data), sum(x[1] for f in data for x in data[f][2]))
    print("First", min(data))


def audit(cal, root, dest):
    _, data = roster(cal)
    with Path(dest).open("x", newline="", encoding="utf8") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(["recording", "site", "native_frames", "cutoffs"])
        count, total = 0, 0
        for f, (site, _, items) in data.items():
            if not all((Path(root)/Path(x[0]).name).exists() for x in items):
                writer.writerow([f, site, "", ""])
                continue
            n = length(channels(root, data, f))
            slots = sum(n >= (t+120)*8000 for t in (240, 300, 360))
            writer.writerow([f, site, n, slots])
            total += slots
            count += 1
    print("Verified files, scheduled cutoffs", count, total)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    {"roster": report, "audit": audit}[sys.argv[1]](*sys.argv[2:])
