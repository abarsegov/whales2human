"""SXP-01. Audit the four native channels per scheduled recording."""
import csv
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT/"adeon/season-files.csv"
TABLE = ROOT/"adeon/corrected/season-dives.csv"
BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/"
GEO = "a89bca1fdadfdd5b02ebf77feac265e36b5bf357"


def check(path, pin):
    b = path.read_bytes()
    assert sha1(b"blob %d\0" % len(b)+b).hexdigest() == pin, path.name
    return b


def date(name):
    return name.split(".")[1][:8]


def roster(cal):
    fit = json.loads(check(Path(cal), GEO))
    check(MANIFEST, "119ab1cd51b5685c32fbe7fec82375b050927944")
    check(TABLE, "a59e9e9e4763121c5c33a7f931a57b7a0a26510e")
    with TABLE.open(newline="") as fp:
        names = [r["recording"] for r in csv.DictReader(fp)]
    lookup = {}
    with MANIFEST.open(newline="") as fp:
        for r in csv.DictReader(fp):
            rel = r["file"]
            fname = Path(rel).name
            assert fname not in lookup and re.fullmatch("[0-9a-f]{64}", r["sha256"])
            lookup[fname] = rel, int(r["bytes"]), r["sha256"]
    result = {}
    for f in sorted(set(names)):
        assert re.fullmatch(r"AMAR\d{3}\.\d{8}T\d{6}Z\.flac", f)
        rec, stamp, ext = f.split(".")
        items = []
        for k in range(1, 5):
            rel, size, pin = lookup[f"{rec}.{k}.{stamp}.flac"]
            site = rel.split("/")[0]
            assert site in ("ble", "sav", "wil")
            cfg = fit[site+rec]
            assert cfg["station"] == site+"/adeon_"+site+"_"+rec.lower()
            assert cfg.get("loose") == 1.5 and cfg.get("snr") == 9
            base = cfg["station"]+"."+str(k)
            assert rel in (base+"/audio/"+Path(rel).name, base+"tr/audio/"+Path(rel).name)
            assert size > 0
            items.append((rel, size, pin))
        assert all(x[0].startswith(site+"/") for x in items)
        result[f] = (site, cfg, items)
    return len(names), result


def channels(root, records, f):
    paths = []
    for rel, size, pin in records[f][2]:
        path = Path(root)/Path(rel).name
        assert path.stat().st_size == size and sha256(path.read_bytes()).hexdigest() == pin, path.name
        paths.append(path)
    return paths


def length(paths):
    import soundfile as sf
    frames = []
    for p in paths:
        with sf.SoundFile(p) as x:
            assert x.samplerate == 8000 and x.channels == 1 and x.format == "FLAC"
            frames.append(len(x))
    assert len(frames) == 4 and len(set(frames)) == 1
    return frames[0]


def report(cal):
    n, data = roster(cal)
    print("Published rows, recordings, dates", n, len(data), len(set(map(date, data))))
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
