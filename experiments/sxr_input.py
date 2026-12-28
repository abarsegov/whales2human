"""Verify and read the 16 kHz roster. Cache and download directories may differ."""
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import sys

import soundfile as sf

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sxp_acquire import one
from sxp_input import date
from sxr_inventory import candidates, rows


def schedule(n):
    return [t for t in (240, 300, 360) if n >= 16000*(t+120)]


def roster(cal):
    records = candidates(cal)
    headers = list(rows(ROOT/"sxr-head-first.csv", "ca09bee6f43df485b1072fb9a10ed0075a50c10f"))
    headers += list(rows(ROOT/"sxr-head-rest.csv", "87434d3cf5c58a72ce6b443ed6e8b10571ac8c10"))
    assert list(records) == [r["recording"] for r in headers]
    files = {}
    for row in headers:
        f = row["recording"]
        reg = records[f]
        n = int(row["frames"])
        assert (int(row["rate"]), int(row["channels"]), int(row["bits"])) == (16000, 4, 24)
        assert int(row["cutoffs"]) == len(schedule(n))
        if schedule(n):
            obj, = reg["parts"]
            item = obj["name"].removeprefix("adeon/audio/"), int(obj["size"]), obj["sha256"]
            files[f] = reg["site"], reg["cal"], item, n
    assert len(files) == 55
    return len(records), files


def verified(files, f, root, cache):
    _, _, (_, size, pin), n = files[f]
    path = Path(cache)/f
    if not path.exists():
        path = Path(root)/f
    assert path.stat().st_size == size and sha256(path.read_bytes()).hexdigest() == pin, path.name
    with sf.SoundFile(path) as s:
        assert (s.format, s.channels, s.samplerate, s.subtype, len(s)) == ("FLAC", 4, 16000, "PCM_24", n)
    return path


def acquire(cal, root, cache):
    _, files = roster(cal)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)

    def obtain(f):
        if not (Path(cache)/f).is_file():
            one(root, files[f][2])
        return verified(files, f, root, cache)
    with ThreadPoolExecutor(4) as pool:
        for path in pool.map(obtain, files):
            print(path.name, path.stat().st_size, flush=True)


def audit(cal, root, cache, out):
    _, files = roster(cal)
    with Path(out).open("x", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["recording", "site", "native_frames", "cutoffs"])
        count = slots = 0
        for f, (site, _, _, n) in files.items():
            if not any((Path(p)/f).is_file() for p in (root, cache)):
                writer.writerow([f, site, "", ""])
                continue
            verified(files, f, root, cache)
            writer.writerow([f, site, n, len(schedule(n))])
            count += 1
            slots += len(schedule(n))
    print("Verified long recordings, scheduled cutoffs", count, slots)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    {"acquire": acquire, "audit": audit}[sys.argv[1]](*sys.argv[2:])
