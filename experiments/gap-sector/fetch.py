"""Optional verified acquisition. Put the inputs outside Git. Never overwrite files."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
REV = "3bcacc3479e4e21beee8538427e4ddcfea54d2d9"


def parent(name):
    return subprocess.check_output(["git", "show", REV + ":experiments/gap-sound/" + name], cwd=ROOT).decode()


def get(path, urls, expected, size, offline):
    if path.is_file():
        with path.open("rb") as f:
            if path.stat().st_size != size or hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("changed file: " + path.name)
        return "cached"
    if offline:
        raise FileNotFoundError(path)
    for url in urls:
        try:
            with urllib.request.urlopen(url, timeout=100) as r:
                if r.status != 200:
                    continue
                data = r.read(size+1)
        except OSError:
            continue
        if len(data) == size and hashlib.sha256(data).hexdigest() == expected:
            with path.open("xb") as out:
                out.write(data)
            return "fetched"
    raise RuntimeError("no matching download for " + path.name)


def main(folder, cache, offline):
    if folder == ROOT or ROOT in folder.parents:
        raise ValueError("use an external directory")
    folder.mkdir(parents=True, exist_ok=True)
    pins = {name: sha for sha, name in (line.split() for line in parent("audio.sha256").splitlines())}
    manifest = list(csv.DictReader(io.StringIO(parent("objects.csv"))))
    assert len(pins) == len(manifest) == 35
    total = n = 0
    for obj in manifest:
        key = obj["name"]
        name = Path(key).name
        if not re.fullmatch(r"AMAR705\.20\d{6}T\d{6}Z\.flac", name):
            raise ValueError(name)
        assert key == "adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/" + name
        url = "https://storage.googleapis.com/noaa-passive-bioacoustic/" + key
        gen = obj["generation"]
        size = int(obj["bytes"])
        assert gen.isdigit() and 0 < size < 90000000
        path = next((d/name for d in [folder, *cache] if (d/name).is_file()), folder/name)
        n += get(path, [url+"?generation="+gen, url], pins[name], size, offline) == "fetched"
        total += size
    print("Verified 35 AMAR705 files,", total, "bytes")
    get(folder/"BLE2019-705.parquet",
        ["https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2019-705.parquet"],
        "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8", 52366659, offline)
    get(folder/"rows.csv",
        ["https://raw.githubusercontent.com/sergey-nechaev/whales2human/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/rows.csv"],
        "73699435c8c9e41d2d7f9330e4709eb124294129b98022800c95f878b8f7a15b", 71136, offline)
    print("Verified 705 list and coda table. New audio files:", n)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("cache", type=Path, nargs="*")
    p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    main(a.folder.resolve(), a.cache, a.offline)
