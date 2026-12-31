"""Recover only the original #4624 target spans selected in #5426."""
from collections import Counter, defaultdict
import csv
from functools import cache
from hashlib import sha256
import io
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
import urllib.request

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inject as p

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/"
COUNTS = "6dab960fa70c2dc4dec98f17fa2ea70fb839b89d"
GAPS = "19a5360c93c62345fe447508cd3380126ca4e09a"
GATES = "5505bea80c7a5f683055c84d82ce0f4ed7997ad2"
HEADERS = "0abbbffaa00646da91f5bf1aa9ad0ac24534ba69"
PCM = "59af10ca2d76bc4127a7045343784e5f2c4dc473"


def table(oid, *columns):
    rows = list(csv.DictReader(io.StringIO(p.src(oid))))
    out = {tuple(r[c] for c in columns):r for r in rows}
    assert len(out) == len(rows)
    return out


def roster():
    counts = table(COUNTS, "pair", "target")
    gaps = table(GAPS, "pair", "target", "wM")
    gates = table(GATES, "pair", "target", "wM")
    assert gaps.keys() == gates.keys() and len(gaps) == 1439
    assert Counter(k[:2] for k in gaps) == Counter({k:int(v["gaps"]) for k, v in counts.items()})
    groups = defaultdict(list)
    for k, r in gaps.items():
        if int(r["q"]) and not int(r["reverse"]):
            a = gates[k]["angle"]
            if not a or float(a) >= 20:
                groups[k[:2]].append(dict(r, angle=a, arm="far" if a else "blank"))
    paired = {k:g for k, g in groups.items() if len({r["arm"] for r in g}) == 2}
    assert len(paired) == 32
    for arm, expected in (("far", (40, 12, 0)), ("blank", (189, 55, 2))):
        subset = [r for g in paired.values() for r in g if r["arm"] == arm]
        assert (len(subset), *(sum(int(r[k]) for r in subset) for k in ("short", "shift"))) == expected
    boxes = {}
    for k, g in paired.items():
        meta = counts[k]
        name = "AMAR"+k[1]+"."+meta["file"+k[1]]
        assert re.fullmatch(r"AMAR(384|705)\.2019\d{4}T\d{6}Z", name) and name not in boxes
        boxes[name] = meta, g
    assert len({meta["file384"][:8] for meta, _ in boxes.values()}) == 8
    return boxes


@cache
def hashes(oid):
    return {key:d for d, key in (s.split() for s in p.src(oid).splitlines())}


def span(name, header):
    # Same seek rule as @Serouce's across-the-gap/audio.py.
    assert sha256(header[:42]).hexdigest() == hashes(HEADERS)[name+".flac.head"]
    assert header[:4] == b"fLaC" and header[18:21] == bytes.fromhex("03e807")
    idx, table_ = 4, []
    while True:
        kind = header[idx]
        end = idx+4+int.from_bytes(header[idx+1:idx+4], "big")
        assert end <= len(header)
        if kind & 127 == 3:
            table_ = list(struct.iter_unpack(">QQH", header[idx+4:end]))
        idx = end
        if kind & 128:
            break
    first, last = (0, 180) if name[4:7] == "384" else (325, 516)
    first, last = first*16000, last*16000
    lo, start, _ = max(v for v in table_ if v[0] <= first)
    hi, stop, _ = min(v for v in table_ if v[0] >= last)
    assert 0 <= start < stop and stop-start < 48000000
    return idx, idx+start, idx+stop, hi-lo, slice(first-lo, last-lo)


def get(name, start, stop):
    unit = name[4:7]
    url = BASE+f"adeon_ble_amar{unit}.1-2-3-4.16/audio/{name}.flac"
    req = urllib.request.Request(url, headers={"Range":f"bytes={start}-{stop-1}"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=65) as response:
                if response.status != 206 or not response.headers["Content-Range"].startswith(
                        f"bytes {start}-{stop-1}/"):
                    raise ValueError("unexpected range")
                body = response.read(stop-start+1)
                if len(body) != stop-start:
                    raise OSError("incomplete range")
                return body
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def decode(name, blob):
    n, start, stop, frames, cut = span(name, blob[:16384])
    assert len(blob) == n+stop-start
    pcm = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error",
                                   "-f", "flac", "-i", "pipe:0", "-f", "s32le",
                                   "-acodec", "pcm_s32le", "-"], input=blob, timeout=75)
    assert len(pcm) == frames*16, (name, len(pcm), frames*16)
    arr = np.frombuffer(pcm, "<i4").reshape(-1, 4)[cut]
    assert sha256(arr).hexdigest() == hashes(PCM)[name+".pcm"], name
    return arr


def acquire(directory):
    assert __debug__ and not directory.resolve().is_relative_to(p.HERE.parents[1])
    directory.mkdir(exist_ok=True, parents=True)
    records = roster()
    total = 0
    print("matched", len(records), "target files for 40 far and 189 blank windows", flush=True)
    for i, name in enumerate(sorted(records), 1):
        path = directory/(name+".clip")
        if not path.exists():
            h = get(name, 0, 16384)
            n, start, stop, _, _ = span(name, h)
            blob = h[:n]+get(name, start, stop)
            decode(name, blob)
            with path.open("xb") as dest:
                dest.write(blob)
        else:
            decode(name, path.read_bytes())
        total += path.stat().st_size
        if i == 1 or not i % 4:
            print("verified", i, "bytes", total, flush=True)


if __name__ == "__main__":
    acquire(Path(sys.argv[1]))
