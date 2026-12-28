"""Check only the original 42-byte FLAC preamble and STREAMINFO."""
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sxr_inventory import candidates


def metadata(raw):
    assert len(raw) == 42 and raw[:4] == b"fLaC"
    assert raw[4] & 127 == 0 and int.from_bytes(raw[5:8], "big") == 34
    x = int.from_bytes(raw[18:26], "big")
    rate, ch, bits, n = x >> 44, 1+((x >> 41) & 7), 1+((x >> 36) & 31), x & (2**36-1)
    assert rate == 16000 and ch == 4 and n > 0
    return rate, ch, bits, n, sum(n >= (t+120)*rate for t in (240, 300, 360))


def header(item):
    r, cache = item
    if cache:
        path = Path(cache)/Path(r["name"]).name
        if path.exists():
            raw = path.read_bytes()
            assert len(raw) == int(r["size"]) and sha256(raw).hexdigest() == r["sha256"]
            return metadata(raw[:42])
    url = "https://storage.googleapis.com/noaa-passive-bioacoustic/"+r["name"]
    req = Request(url, headers={"Range": "bytes=0-41", "Accept-Encoding": "identity"})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=35) as resp:
                h = resp.headers
                assert resp.status == 206 and h.get("Content-Range") == "bytes 0-41/"+r["size"]
                assert int(h["Content-Length"]) == 42
                checks = ",".join(h.get_all("x-goog-hash", []))
                same = "md5="+r["md5"] in [s.strip() for s in checks.split(",")]
                assert same or h.get("ETag", "").strip('"') == b64decode(r["md5"]).hex()
                return metadata(resp.read(43))
        except OSError as exc:
            if attempt == 2 or getattr(exc, "code", None) in (401, 403, 404):
                raise
            time.sleep(2**attempt)


def run(cal, mode, out, cache=None):
    pool = candidates(cal)
    assert mode in ("first", "rest")
    names = sorted(pool)
    order = names[:1] if mode == "first" else names[1:]
    with Path(out).open("x", newline="") as fp, ThreadPoolExecutor(4) as workers:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(["recording", "rate", "channels", "bits", "frames", "cutoffs"])
        for f, row in zip(order, workers.map(header, [(pool[f]["parts"][0], cache) for f in order])):
            w.writerow([f, *row])
            fp.flush()
    print(mode, len(order), "headers verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*sys.argv[1:])
