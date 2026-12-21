"""Run the timing and competing-template checks from continuation-sound-plan.md."""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt


HZ = 60000
CENTERS = np.arange(-120, 121)
BACKGROUND = np.r_[np.arange(-3000, -180), np.arange(181, 3001)]


def load(root, stem, hashes):
    path = root / "S04" / (stem + ".flac")
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != hashes["S04/" + path.name]:
            raise ValueError("Wrong recording " + stem)
    meta = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                    "stream=sample_rate,channels,codec_name", "-of", "json", str(path)])
    track, = json.loads(meta)["streams"]
    assert (track["codec_name"], int(track["sample_rate"]), track["channels"]) == ("flac", HZ, 1)
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i",
                                   str(path), "-f", "f64le", "pipe:1"])
    samples = np.frombuffer(raw, "<f8")
    filt = butter(4, (2000, 20000), fs=HZ, btype="bandpass", output="sos")
    y = sosfiltfilt(filt, samples)
    energy = np.convolve(y**2, np.ones(15)/15, mode="same")
    return y, energy


def measure(data, t):
    y, energy = data
    center = round(t * HZ)
    if center - 3007 < 0 or center + 3007 >= len(y):
        return None
    peak = center + CENTERS[np.argmax(energy[center + CENTERS])]
    background = np.median(energy[center + BACKGROUND])
    if background <= 0:
        return None
    return float(energy[peak] / background), y[peak-60:peak+60]


def strong(mark):
    return mark is not None and mark[0] >= 10


def corr(target, ref):
    fixed = target[1][15:105]
    windows = np.lib.stride_tricks.sliding_window_view(ref[1], 90)
    scale = np.linalg.norm(fixed) * np.linalg.norm(windows, axis=1)
    return float(np.max(np.abs(windows @ fixed) / np.maximum(scale, np.finfo(float).tiny)))


def analyze(stem, sheet, selected, data):
    marks = [(r["line"], k, c) for r in sheet["rows"] for k, c in enumerate(r["times"])]

    def nearest(row, k):
        return min(abs(c - row["times"][k]) for line, j, c in marks
                   if (line, j) != (row["line"], k))

    def alone(row, k):
        return nearest(row, k) > Fraction(1, 100)

    dt = Fraction(1, 25)
    for cue, k, wearer in selected:
        line = cue["line"]
        t = cue["times"][k+1]
        rec = Counter(total=1)
        obs, left, right = [measure(data, at) for at in (t, t-dt, t+dt)]
        first = measure(data, wearer["times"][0])
        before = measure(data, cue["times"][k])
        rec["onset"] = int(strong(first))
        rec["available"] = int(first is not None)
        if not alone(cue, k+1):
            rec["collision"] = 1
            rec["within2"] = int(nearest(cue, k+1) <= Fraction(1, 500))
        elif any(v is None for v in (obs, left, right)):
            rec["edge"] = 1
        else:
            rec.update(eligible=1, hit=int(strong(obs)), early=int(strong(left)),
                       late=int(strong(right)),
                       beats=int(strong(obs) and obs[0] > max(left[0], right[0])))
            if not (alone(cue, k) and alone(wearer, 0)):
                rec["reference_collision"] = 1
            elif not all(strong(v) for v in (obs, before, first)):
                rec["weak_triplet"] = 1
            else:
                rec["triplets"] = 1
                a, b = corr(obs, before), corr(obs, first)
                if a >= .60 and a-b >= .10:
                    rec["other"] = 1
                elif b >= .60 and b-a >= .10:
                    rec["wearer"] = 1
                else:
                    rec["ambiguous"] = 1
            # Check same-row morphology on a different adjacent pair. Prefer the
            # preceding neighbor. Do not choose based on waveform strength.
            for j, ref, r in [(k-1, before, k), (k+2, obs, k+1)]:
                if 0 <= j < len(cue["times"]) and alone(cue, j) and alone(cue, r):
                    rec["neighbor"] = 1
                    nb = measure(data, cue["times"][j])
                    if strong(nb) and strong(ref):
                        rec["neighbor_pair"] = 1
                        rec["neighbor_match"] = int(corr(ref, nb) >= .60)
                    break
        print("case", stem, line, k+2, wearer["line"], " ".join(sorted(+rec)))
        yield rec


def timing(c):
    return c["eligible"] > 0 and 2*c["hit"] > c["early"] + c["late"]


def summarize(cases):
    for day in sorted({s[:5] for s in cases}):
        here = {k: x for k, x in cases.items() if k.startswith(day)}
        total = sum(here.values(), Counter())
        print("date", day, dict(total), "timing", timing(total))
        for k, c in here.items():
            omit = total - c
            print("clip", k, "n/hit/eligible/early/late", c["total"], c["hit"],
                  c["eligible"], c["early"], c["late"], "omit day timing", timing(omit),
                  "source other/wearer", c["other"], c["wearer"],
                  "omit day other/wearer", omit["other"], omit["wearer"])
    all_cases = sum(cases.values(), Counter())
    assert all_cases["total"] == 21
    print("overall", dict(all_cases))


if __name__ == "__main__":
    source, root, manifest = map(Path, sys.argv[1:])
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == (
        "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86")
    hashes = {key: digest for digest, key in (s.split() for s in manifest.read_text().splitlines() if s)}
    get = runpy.run_path(str(Path(__file__).with_name("continuation_targets.py")))["targets"]
    sheets, events = get(source, root)
    per = {}
    for name in sorted({v[0] for v in events}):
        chosen = [(r, k, w) for stem, r, k, w in events if stem == name]
        per[name] = sum(analyze(name, sheets[name], chosen, load(root, name, hashes)), Counter())
    summarize(per)
