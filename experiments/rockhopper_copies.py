"""Small raw audit of disjoint detections in simultaneous Rockhopper trains."""
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
DG = ROOT/"deep-gulf"
rm = runpy.run_path(str(ROOT/"spacing_neighbors.py"))
verify = runpy.run_path(str(ROOT/"ra_verify.py"))
LIMIT = 40_000_000


def sha(key):
    return hashlib.sha256(key.encode("ascii")).hexdigest()


def selection():
    rows = [r for r in rm["read"]() if r.clear]
    choices = defaultdict(lambda: ({}, {}))
    for i, j, category in rm["within"](rows):
        if category != "overlap":
            continue
        x, y = rows[i], rows[j]
        gap = abs(round(x.space*1000)-round(y.space*1000))
        if gap < 40 or gap >= 150:
            side = int(gap >= 150)
            choices[x.deployment][side].setdefault(x.file, (i, j))
    result = []
    days, sites = set(), set()
    for d in sorted(choices, key=sha):
        site = d.split("_")[1]
        if site in sites:
            continue
        def ordered(group):
            return [group[f] for f in sorted(group, key=lambda f: sha(d+"/"+f))]
        left, right = map(ordered, choices[d])
        def day(pair):
            return int(rows[pair[0]].hour//24)
        pair = next(((x, y) for x in left for y in right if day(x) != day(y)), None)
        if not pair or days.intersection(map(day, pair)):
            continue
        sites.add(site)
        days.update(map(day, pair))
        result.extend((kind, i, j, rows[i], rows[j])
                      for kind, (i, j) in zip(("close", "far"), pair))
        if len(sites) == 4:
            break
    return result


def roster(entries):
    for kind, i, j, x, y in entries:
        print(x.deployment, kind, x.file, i, j,
              abs(round(x.space*1000)-round(y.space*1000)), "us")
    print(len(entries)//2, "matched deployment pairs")
    assert len(entries) == 8


def run(a, b, drift):
    # Build a length ending at each eligible pair along its diagonal.
    delay = np.subtract.outer(-a, -b)
    valid = (np.abs(delay) >= .030) & (np.abs(delay) <= .290)
    length = np.zeros_like(delay, dtype=int)
    for i, j in zip(*np.nonzero(valid)):
        length[i, j] = 1
        if i and j and abs(delay[i, j]-delay[i-1, j-1]) <= drift:
            length[i, j] += length[i-1, j-1]
    size = int(length.max(initial=0))
    if not size:
        best = (0, 0, 0)
    else:
        x, y = np.unravel_index(np.argmax(length), length.shape)
        best = size, int(x)+1-size, int(y)+1-size
    if drift == .004:
        assert best == verify["track"](a, b)
    else:
        # Separate exhaustive check for the tightened criterion.
        ref = (0, 0, 0)
        for i, j in zip(*np.nonzero(valid)):
            n = 1
            while i+n < len(a) and j+n < len(b) and valid[i+n, j+n]:
                d = b[j+n]-a[i+n]
                last = b[j+n-1]-a[i+n-1]
                if abs(d-last) > drift or d*last <= 0:
                    break
                n += 1
            if n > ref[0]:
                ref = n, i, j
        assert best == ref
    return best


def similarity(x, y):
    size = 4096
    norms = np.linalg.norm(x, axis=1)[:, None]*np.linalg.norm(y, axis=1)
    assert np.all(norms > 0) and x.shape == y.shape == (12, 1184)
    left = np.fft.rfft(x, size)[:, None]
    right = np.fft.rfft(y, size)[None]
    raw = np.fft.irfft(left*right.conj(), size)
    score = np.max(abs(raw[..., np.arange(-158, 159)]), axis=-1)/norms
    brute = np.array([[verify["similarity"](a, b) for b in y] for a in x])
    assert np.max(abs(score-brute)) < 1e-8
    return score


def decide(scores):
    idx = np.arange(12)
    aligned = scores.diagonal()
    other = np.stack([scores[idx, (idx+k) % 12] for k in range(1, 12)])
    top = other.mean(1).max()
    wins = int((aligned > np.median(other, axis=0)).sum())
    avg = aligned.mean()
    return avg, top, wins, bool(avg >= .45 and avg-top >= .10 and wins >= 9)


def synthetic():
    verify["_self_test"]()
    t = np.arange(16)*.62
    assert run(t, t+.12+.003*np.arange(16), .004) == (16, 0, 0)
    assert run(t+.12+.003*np.arange(16), t, .002)[0] == 1
    assert run(t, t+.012, .004)[0] == 0
    assert run(t, t-.12, .004) == (16, 0, 0)
    rng = np.random.default_rng(4085)
    x = rng.normal(size=(12, 1184))
    x -= x.mean(1, keepdims=True)
    y = -np.roll(x, 20, axis=1) + .2*rng.normal(size=x.shape)
    y -= y.mean(1, keepdims=True)
    assert decide(similarity(x, y))[-1]
    assert not decide(similarity(x, np.roll(y, 3, axis=0)))[-1]
    assert not decide(similarity(x, y[::-1]))[-1]
    print("PASS drift, both delay signs, polarity, shifted and reversed assignments")
    print("PASS direct versus FFT waveform scores to 1e-8")


BUCKET = "noaa-passive-bioacoustic"
HOST = "https://storage.googleapis.com/"


def curl(url, maximum, *extra):
    import subprocess
    assert url.startswith(HOST)
    args = ["curl", "--silent", "--show-error", "--fail", "--retry", "1",
            "--max-filesize", str(maximum), "--max-time", "120", *extra, url]
    return subprocess.check_output(args)


def catalog(deployment):
    import base64
    from urllib.parse import urlencode
    with (DG/"inputs.csv").open(newline="") as f:
        ref, = [r for r in csv.DictReader(f) if r["deployment"] == deployment]
    prefix = f"boem/audio/boem_ngomexpam/rockhopper/{deployment}/audio/"
    assert ref["folder"]+"/" == prefix
    q = dict(prefix=prefix, maxResults=1000,
             fields="nextPageToken,items(name,size,md5Hash)")
    records = []
    for _ in range(20):
        url = HOST+"storage/v1/b/"+BUCKET+"/o?"+urlencode(q)
        page = json.loads(curl(url, 4_000_000))
        for obj in page.get("items", []):
            key = obj["name"]
            if key.endswith(".flac"):
                assert key.startswith(prefix)
                md5 = (base64.b64decode(obj["md5Hash"]).hex()
                       if "md5Hash" in obj else "none")
                records.append((key.split("/")[-1], md5, int(obj["size"])))
        if "nextPageToken" not in page:
            break
        q["pageToken"] = page["nextPageToken"]
    digest = sha("".join(f"{n} {m} {s}\n" for n, m, s in sorted(records)))
    assert digest == ref["sha256_of_name_md5_size"], (deployment, digest)
    return prefix, records


def location(folder, x):
    assert re.fullmatch(r"dep0[234]_s[13679](_2)?", x.deployment)
    assert re.fullmatch(r"[0-9]{8}_[0-9]{6}Z", x.file)
    return folder / (x.deployment+"_"+x.file+".flac")


def check_audio(data):
    assert len(data) == LIMIT and data[:4] == b"fLaC" and data[4] & 127 == 0
    assert int.from_bytes(data[18:21], "big") >> 4 == 197368
    return hashlib.sha256(data).hexdigest()


def retrieve(entries, folder):
    from concurrent.futures import ThreadPoolExecutor
    from urllib.parse import quote
    assert len(entries) == 8
    folder.mkdir(exist_ok=True)
    def job(dep):
        prefix, objects = catalog(dep)
        print(dep, "catalog matched", len(objects), flush=True)
        for _, _, _, x, _ in entries:
            if x.deployment != dep:
                continue
            name, _, size = single(objects, x.file)
            target = location(folder, x)
            if not target.exists():
                url = HOST+BUCKET+"/"+quote(prefix+name)
                out = curl(url, LIMIT, "--dump-header", "-", "--range", "0-39999999")
                header, data = out[:-LIMIT].lower(), out[-LIMIT:]
                expected = f"content-range: bytes 0-39999999/{size}".encode()
                assert expected in header.splitlines()
                check_audio(data)
                with target.open("xb") as f:
                    f.write(data)
            print(target.name, check_audio(target.read_bytes()), flush=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(job, sorted({x.deployment for _, _, _, x, _ in entries})))


def single(objects, stamp):
    result, = [v for v in objects if v[0].endswith("_"+stamp+".flac")]
    return result


HASHES = {
    "dep02_s6_20190110_004948Z.flac":
        "03a9a8443d1270a62c71ac4488c78c0ae039a9864b1de30dd64e46b9e4de5f12",
    "dep02_s6_20190228_031222Z.flac":
        "05db66489f51a50770d5b6df44d19e2b7e9dd4295499b5e78abfb0ae6f028fe3",
    "dep02_s9_2_20181212_082651Z.flac":
        "41bfeb6bf8fdaa434ea57c8b8d79b05fb71af811e0d6378f2f29ee56e65ead96",
    "dep02_s9_2_20190108_093918Z.flac":
        "8f2f6e48ee3922e636dd411e38996a966872f3d48f559a147737ddbed2297fe2",
    "dep03_s1_20190517_181557Z.flac":
        "1f7e1134d35dfe993b8335d4d6e80327d42ebf801d1138436c3d164ce3544be8",
    "dep03_s1_20190919_071447Z.flac":
        "eafcf18c42a5558810c39e7e7850c673ff28af905ba3875dea7a4c6db7b8adf4",
    "dep04_s3_20191225_230959Z.flac":
        "cc0f5600408a047f6faac018e22b3cc5ad035207b133f119062bd4c0171c0931",
    "dep04_s3_20200110_161713Z.flac":
        "0da7514c2151efcaab5af3a542cc609349655ce1feacfe91e53fc9c6b804f880",
}


def field_detector():
    # Run the exact algorithm in Python without the optional JIT decorator.
    p = DG/"rock.py"
    code = p.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(code).hexdigest() == (
        "976cd6a02286a2e65d1bca1959ab4c6bbf5838b5fa440f796f1f14fabedf8dcd")
    code = code.replace(b"from numba import njit", b"").replace(b"@njit(cache=True)", b"")
    obj = {"__name__": "pinned_detector"}
    exec(compile(code, "rock.py", "exec"), obj)
    return obj


def reference(entries):
    import gzip
    q = {}
    with gzip.open(DG/"trains.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            k = (r["recorder"], r["file"], float(r["start"]), float(r["end"]),
                 float(r["spacing"]))
            if k not in q:
                q[k] = []
            q[k].append((r["start"], r["end"], int(r["clicks"]),
                         r["pace"], r["jitter"]))
    out = {}
    for _, _, _, x, y in entries:
        for z in (x, y):
            item, = q[z.deployment, z.file, z.start, z.end, z.space]
            out[z] = item
    return out


def extract(entry, folder, rock, lookup, show):
    kind, _, _, x, y = entry
    path = location(folder, x)
    raw = path.read_bytes()
    digest = check_audio(raw)
    assert digest == HASHES[path.name]
    if show:
        print(path.name, digest)
    stream = rock["decode"](raw)
    del raw
    fs = rock["FS"]
    # The table reports endpoints to one decimal place.
    assert fs == 197368 and stream.size/fs >= max(x.end, y.end)-.05
    # Keep the actual detector clock and filtered waveform in full precision.
    targets = [lookup[x], lookup[y]]
    seen = {}
    detector = rock["clicks"]
    def capture(signal):
        t, level, noise, filtered = detector(signal)
        seen.update(times=t, wave=filtered)
        return t, level, noise, filtered
    keep = {}
    rock["clicks"] = capture
    try:
        tracks, _, _ = rock["trains"](stream, keep=keep)
    finally:
        rock["clicks"] = detector
    assert len(keep["chains"]) == len(tracks)
    def identifiers(k):
        return (f"{k[0]:.1f}", f"{k[1]:.1f}", k[2], f"{k[3]:.4f}", f"{k[4]:.4f}")
    chains = []
    for target in targets:
        hits = [i for i, tr in enumerate(tracks) if identifiers(tr) == target]
        if len(hits) != 1:
            raise ValueError((path.name, target, len(hits), "unique matches required"))
        chains.append(keep["chains"][hits[0]])
    assert not set(chains[0]).intersection(chains[1])
    times = [seen["times"][c] for c in chains]
    if show:
        print("unique disjoint chains", *(len(t) for t in times))
    def waves(t):
        pos = np.rint(t*fs).astype(int)
        ix = pos[:, None]+np.arange(-296, 888)
        # A boundary click may be outside the required waveform support.
        # Only complete snippets enter similarity. Never pad a partial click.
        valid = (ix[:, 0] >= 0) & (ix[:, -1] < seen["wave"].size)
        data = np.full(ix.shape, np.nan)
        data[valid] = seen["wave"][ix[valid]]
        return data - data.mean(1, keepdims=True)
    return times, [waves(t) for t in times]


def sample(entries, folder, show):
    assert len(entries) == 8
    rock = field_detector()
    lookup = reference(entries)
    return [extract(e, folder, rock, lookup, show) for e in entries]


def positions(info, last):
    n, i, j = info
    if n < 12:
        return set()
    start = n-12 if last else 0
    return {(i+k, j+k) for k in range(start, start+12)}


def screen(entries, recordings, last):
    print("drift", 2 if last else 4, "ms", "last" if last else "first", "12")
    print("deployment arm n i j lag-range-ms score max-shift wins pass reused")
    decisions = []
    for (kind, _, _, x, _), (times, waves) in zip(entries, recordings):
        a, b = times
        info = run(a, b, .002 if last else .004)
        use = positions(info, last)
        shared = len(use & positions(run(a, b, .004), False)) if last else "-"
        print(x.deployment, kind, *info, end=" ")
        if not use:
            print("short", shared)
            decisions.append(False)
            continue
        ix, jx = np.array(sorted(use)).T
        delay = (b[jx]-a[ix])*1000
        if not (np.isfinite(waves[0][ix]).all() and np.isfinite(waves[1][jx]).all()):
            print("missing waveform", shared)
            decisions.append(None)
            continue
        stats = decide(similarity(waves[0][ix], waves[1][jx]))
        print(f"{delay.min():+.3f}..{delay.max():+.3f}",
              "%.6f %.6f %d %s" % stats, shared)
        decisions.append(stats[-1])
    assert len(decisions) == 8
    if None in decisions:
        print("missing result, comparison withheld")
        return
    specific = sum(c and not f for c, f in zip(decisions[::2], decisions[1::2]))
    print("passed close / far", sum(decisions[::2]), sum(decisions[1::2]),
          "close only in paired audit", specific)


if __name__ == "__main__":
    mode = sys.argv[-1]
    entries = selection()
    if mode == "roster":
        roster(entries)
    elif mode == "synthetic":
        synthetic()
    elif mode == "download":
        retrieve(entries, Path(sys.argv[1]))
    elif mode == "support":
        sample(entries, Path(sys.argv[1]), True)
        print("all 16 trains matched")
    elif mode in {"primary", "stress"}:
        screen(entries, sample(entries, Path(sys.argv[1]), False), mode == "stress")
    else:
        raise ValueError("unknown check")
