"""Check acoustic input availability in the 19 May worksheets used by #1085."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import end_availability as ea

HZ = 60000
MS = 60
TOL = 5*MS
PIN = "85780131648b048e02add2d45338b75693f612b9865e15d2e79d5a7ba3554f93"
MANIFEST = "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86"


def check(path, digest):
    with path.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == digest


def inventory(script, root, score, manifest):
    check(score, PIN)
    check(manifest, MANIFEST)
    hashes = {n: h for h, n in (s.split() for s in manifest.read_text().splitlines() if s.strip())}
    api = runpy.run_path(str(score))
    parent = ea.prepare(script, root)
    may = sys.modules["own_cycle_2018"]
    oc = may.load_t465(root/"t465")
    _, sample, clips = may.worksheets(oc, root/"S04")
    annotations = defaultdict(list)
    for z in sample:
        tag, clip = clips[z["line"]]
        a = annotations[tag, clip]
        a.extend(round((t-clip*may.SHIFT*oc.U)*HZ/oc.U) for t in z["clicks"])
    paths, dates = {}, {}
    with Path("early-sound-views.private.csv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f)
        out.writerow("source date tag clip name sha256 sample_rate samples subtype cut use".split())
        for tag, clip in sorted(annotations):
            key = tag, clip
            path = root/"S04"/f"{tag}_Coda_{clip}.flac"
            digest = hashes["S04/"+path.name]
            check(path, digest)
            info = sf.info(str(path))
            assert (info.format, info.subtype, info.samplerate, info.channels) == ("FLAC", "PCM_16", HZ, 1)
            marks = annotations[key]
            marks.sort()
            paths[key] = path
            dates[key] = may.DATES[tag]
            out.writerow(["S04", dates[key], tag, clip, path.name, digest, HZ, info.frames,
                          info.subtype, "parent sample, complete nonfocal cues", "spent #1085 and related"])
    assert len(paths) == 19 and len(set(dates.values())) == 2
    print("files dates annotated marks", len(paths), len(set(dates.values())), sum(map(len, annotations.values())))
    return api, parent, may, paths, dates, annotations


def grid(path, phase, rule):
    # No worksheet, parent cues or decision times passed here.
    x, hz = sf.read(str(path), dtype="int16")
    assert hz == HZ and x.ndim == 1
    x = x.astype(np.int32)
    dx = np.abs(np.diff(x, prepend=np.int32(0)))
    hits = {}
    first = phase
    while first < 75*MS+1:
        first += 10*MS
    ticks = np.arange(first, len(x)-25*MS, 10*MS)
    for off in range(0, len(ticks), 256):
        center = ticks[off:off+256]
        base = dx[center[:, None]+np.arange(-75*MS, -25*MS)]
        half = dx[center[:, None]+np.arange(-25*MS, 25*MS+1)]
        k = half.argmax(axis=1)
        cut = 12*np.maximum(1, np.median(base, axis=1))
        ok = (abs(k-25*MS) <= TOL) & (half[np.arange(len(k)), k] >= cut)
        for j in (0, len(center)-1):
            assert bool(ok[j]) == rule(x, int(center[j]))
        for t, pk in zip(center[ok], k[ok]):
            hits.setdefault(int(t+pk-25*MS), int(t+25*MS))
    return len(x), sorted(hits), hits


def within(seq, t, tol=TOL):
    return seq[bisect_left(seq, t-tol):bisect_right(seq, t+tol)]


def windows(parent, may):
    m, d, r, labels, marks = parent
    keys = [v["tag"] for v in d.views for _ in v["cues"]]
    primary, compare = [], []
    since = r["lag"]
    early = m.within(since, .2, 1.6)
    end = m.end_terms(r, d.dur, .300)[0].astype(bool)
    eligible = defaultdict(list)
    for j in np.flatnonzero(early & end & (labels[r["cue"]] == "S04 wearer")):
        eligible[r["cue"][j]].append(since[j])
    for i in np.flatnonzero(labels == "S04 wearer"):
        clip = int(d.start[i]//may.SHIFT)
        key = keys[i], clip
        z = np.asarray(marks[i])-clip*may.SHIFT
        stamps = [int(round(t*HZ)) for t in z]
        for j in (0, 1):
            if j+1 < len(stamps) and stamps[j+1]-stamps[j] > 301*MS:
                primary.append((key, stamps[:j+1], stamps[j]+301*MS))
                break
        for lag in eligible[i]:
            lags = np.asarray(marks[i])-d.start[i]
            k = int(lags.searchsorted(lag, side="right"))
            if lag-lags[k-1] > .300:
                assert k < len(stamps)
                compare.append((key, stamps[:k], int(np.floor((z[0]+lag)*HZ+1e-6))))
    assert len(compare) == 263
    return primary, compare


def classify(item, result, annotations, offset=0):
    key, marks, t = item
    marks = [m+offset for m in marks]
    t += offset
    n, peaks, available = result[key]
    lo = marks[0]-500*MS
    c = Counter(n=1)
    if lo < 75*MS+1 or t >= n:
        c["edge"] += 1
        return c
    c["eligible"] += 1
    found = [k for k in peaks[bisect_left(peaks, lo):bisect_right(peaks, t)]
             if available[k] <= t]
    candidates = [within(found, m) for m in marks]
    if any(not ks for ks in candidates):
        c["miss"] += 1
        return c
    if any(len(ks) != 1 for ks in candidates) or len(set(ks[0] for ks in candidates)) < len(marks):
        c["conflict"] += 1
        return c
    c["visible"] += 1
    quiet = len(found) == len(marks)
    c["quiet"] += int(quiet)
    if not offset:
        shared = any(len(within(annotations[key], ks[0])) > 1 for ks in candidates)
        c["ambiguous"] += int(shared)
        c["clear_quiet"] += int(quiet and not shared)
    return c


def summarize(phase, rule, primary, compare, paths, dates, annotations):
    result = {k: grid(f, phase, rule) for k, f in sorted(paths.items())}
    total = Counter()
    for k, (n, peaks, available) in result.items():
        marks = annotations[k]
        total.update(samples=n, peaks=len(peaks), marked=sum(bool(within(marks, x)) for x in peaks),
                     annotations=len(marks), missed=sum(not within(peaks, x) for x in marks),
                     outside=sum(not 0 <= x < n for x in marks))
    print("phase", phase//MS, dict(total), flush=True)
    for name, items in [("cue", primary), ("comparison", compare)]:
        groups = defaultdict(Counter)
        for item in items:
            for shift in (0, -HZ, HZ):
                c = classify(item, result, annotations, shift)
                groups["shift"+str(shift//HZ)].update(c)
                if not shift:
                    groups["seen"+str(min(len(item[1]), 3))].update(c)
                    groups[dates[item[0]]].update(c)
        for k, v in sorted(groups.items()):
            assert v["n"] == v["edge"]+v["eligible"]
            assert v["eligible"] == v["miss"]+v["conflict"]+v["visible"]
            print(name, k, *(v[x] for x in "n edge eligible miss conflict visible quiet ambiguous clear_quiet".split()))


if __name__ == "__main__":
    audit = sys.argv[1] == "--audit"
    score, manifest, script, *paths = map(Path, sys.argv[2 if audit else 1:])
    root = paths[0] if len(paths) == 1 else ea.Source(*paths)
    api, parent, may, files, dates, annotations = inventory(script, root, score, manifest)
    if not audit:
        primary, compare = windows(parent, may)
        print("n edge eligible miss conflict visible quiet ambiguous clear_quiet")
        for phase in (0, 5*MS):
            summarize(phase, api["detected"], primary, compare, files, dates, annotations)
