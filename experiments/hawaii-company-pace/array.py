"""Pace of sperm whales at NOAA's towed arrays off Hawaii, 2017 (S08). plan.md

    python3 array.py choose > windows.csv                 windows of two minutes in NOAA's sperm whale detections, by encounter
    python3 array.py detect windows.csv PART OUT          streams the audio, one table of clicks per minute in OUT
    python3 array.py whales windows.csv PART OUT table.csv one row per whale and window

Encounters, their two parts and the neighbouring hydrophones of each are those of @yesetsissenov, ../hawaii-codas-encounters.csv.
Detector, whales, pace and pulse spacing are those of ../pacific-pace/buoys.py. The two hydrophones are 1 m apart and not 5 m, so delays are multiplied by 5."""
import argparse
import csv
import hashlib
import io
import os
import sys
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pacific-pace"))
import buoys as B

B.LAG = 0.0009                                         # s, longest delay between two hydrophones 1 m apart
WIDER = 5.0
DEVELOPMENT = {"1706-41", "1706-58", "1706-121", "1706-285", "1705-264"}      # the encounters of T-1090 and T-1171


def when(stem):
    return datetime.strptime("_".join(stem.split("_")[1:3]), "%Y%m%d_%H%M%S")


def choose():
    rows = {r["encounter"]: r for r in csv.DictReader(open(HERE.parent / "hawaii-codas-encounters.csv"))}
    files = {}
    for name in ("far-groups.sha256", "beat-clicks.md5", "hawaii-codas.md5"):
        for line in (HERE.parent / name).read_text().splitlines():
            digest, file, group = line.split(maxsplit=2)
            files.setdefault({"19 July": "2017-07-19"}.get(group, group), {})[Path(file).stem] = digest
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("encounter detection part hour front rear first second hash1 hash2".split())
    seen = set()
    for name, r in rows.items():
        stems = sorted(s for s in files.get(name, {}) if s not in seen)
        i = 0
        while i + 1 < len(stems):
            a, b = stems[i:i + 2]
            if (when(b) - when(a)).total_seconds() != 60:
                i += 1
                continue
            seen.update((a, b))
            hour = (when(a) - datetime(2017, 1, 1)).total_seconds() / 3600
            part = "development" if r["field_encounter"] in DEVELOPMENT else "held-out"
            out.writerow((r["field_encounter"], name, part, f"{hour:.3f}", *r["pair"].split(), a, b, files[name][a], files[name][b]))
            i += 2


def one(a):
    import soundfile as sf

    out, stem, digest, pair = a
    if out.exists():
        return
    try:
        cruise = stem.split("_")[0]
        raw = B.fetch(f"dclde/2022/dclde_2022_{cruise}/audio/{stem}.flac")
        if hashlib.new("md5" if len(digest) == 32 else "sha256", raw).hexdigest() != digest:
            return f"{stem} checksum differs"
        x, fs = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
        d, noise, index, waves, low = B.clicks(x[:, pair].T, fs)
    except (OSError, RuntimeError, ValueError, IndexError) as e:
        return f"{stem} {e!r}"
    part = out.with_suffix(".part.npz")
    np.savez(part, d=d, noise=noise, low=low, index=index, waves=waves, seconds=len(x) / fs)
    os.replace(part, out)


def detect(windows, part, out, jobs):
    out.mkdir(parents=True, exist_ok=True)
    todo = [(out / (r[k] + ".npz"), r[k], r[h], [int(r["front"]), int(r["rear"])]) for r in csv.DictReader(open(windows)) if r["part"] == part
            for k, h in (("first", "hash1"), ("second", "hash2"))]
    with Pool(jobs) as pool:
        for r in pool.imap_unordered(one, todo):
            if r:
                print(r, flush=True)
    print(part, len(todo), "minutes,", sum(t[0].exists() for t in todo), "read")


def in_window(a):
    first, second = a
    if not (first.exists() and second.exists()):
        return None
    D, W, noise = [], [], []
    for n, path in enumerate((first, second)):
        with np.load(path) as z:
            d, low = z["d"].astype(float), float(z["low"])
            keep = np.zeros(len(d), bool)
            keep[z["index"]] = True
            waves = np.zeros((len(d), *z["waves"].shape[1:]), "i2")
            waves[z["index"]] = z["waves"]
            noise.append(np.median(z["noise"]))
        d[:, 0] += 60 * n
        D.append(np.c_[d, keep])
        W.append(waves)
    d, waves = np.concatenate(D), np.concatenate(W)
    good = (d[:, 4] < 0.35) & (d[:, 3] > 0.6) & (d[:, 2] > 9)
    d, waves = d[good], waves[good]
    t, y, loud, pitch, keep = d[:, 0], WIDER * d[:, 1], d[:, 2], d[:, 7], d[:, 8] > 0
    found = []
    for k in B.follow(t, y):
        k = k[np.r_[True, np.diff(t[k]) > 0.12]]
        i = B.steady(t[k])
        if len(i) >= B.LEAST:
            found.append((k, i))
    found.sort(key=lambda r: -len(r[0]))
    kept = []
    for k, i in found:
        if not any(B.echo(t[k], t[m]) for m, _ in kept):
            kept.append((k, i))
    out = []
    for k, i in kept:
        m = k[keep[k]]
        s, height, clear = B.spacing(waves[m], low) if len(m) >= 20 else (np.nan, 0.0, False)
        slope = np.polyfit(t[k], y[k], 1)[0]
        out.append((f"{t[k[0]]:.1f}", f"{t[k[-1]]:.1f}", len(k), f"{np.median(y[k]):.3f}", f"{np.median(i):.4f}", len(i), f"{np.median(loud[k]):.1f}",
                    f"{np.mean(noise):.1f}", f"{np.median(pitch[k]):.2f}", f"{s:.3f}", f"{height:.1f}", int(clear), f"{slope * 60:.4f}"))
    return out


def whales(windows, part, clicks, out, jobs):
    rows = [r for r in csv.DictReader(open(windows)) if r["part"] == part]
    n = 0
    with open(out, "w") as f, Pool(jobs) as pool:
        f.write("encounter,drift,hour,file,whale,start,end,clicks,delay,pace,steady,loud,noise,pitch,spacing,height,clear,turn\n")
        for r, found in zip(rows, pool.imap(in_window, [(clicks / (r["first"] + ".npz"), clicks / (r["second"] + ".npz")) for r in rows], chunksize=4)):
            n += found is not None
            for k, w in enumerate(found or []):
                f.write(",".join(map(str, (r["encounter"], "HICEAS", r["hour"], r["first"], k, *w))) + "\n")
    print(part, n, "windows read of", len(rows))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("stage", choices=("choose", "detect", "whales"))
    a.add_argument("paths", nargs="*")
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    if a.stage == "choose":
        choose()
    elif a.stage == "detect":
        detect(a.paths[0], a.paths[1], Path(a.paths[2]), a.jobs)
    else:
        whales(a.paths[0], a.paths[1], Path(a.paths[2]), a.paths[3], a.jobs)
