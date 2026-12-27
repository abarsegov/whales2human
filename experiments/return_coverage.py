"""Return-window coverage for six published T-3679 cues. Python 3.10+."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
import json
from math import ceil, floor
from pathlib import Path
from statistics import median
import subprocess
import sys

import xlrd

FILES = """
ac9e9fbd375c9e52836d6a4c971794310a75b3101588da27c0eb004866442512  S04/sw140b_Coda_11.xls
ceaf06b8b3a91579ed3f82c0a7aa2478158b92882cfdb77e980e678fba4753f6  S04/sw140b_Coda_12.xls
2a489f2ffd3d7c7cb9cd58c4973347c8ffc4e1fcac8d5d63cb8699febf0cd7cb  S04/sw140b_Coda_25.xls
c0f11e38cabe3a80a0cc4d79b4f3b251201a2190f2d0f14026781e87b70087d6  S04/sw143a_Coda_5.xls
5adf065b6c90102085e2688296f3b35149ba02d08aed77c92e11885da012e4f2  S04/sw143a_Coda_7.xls
796a876d337b8ecede3130d32481e3621d887577dc57976cb79df88c88747cf6  S04/sw140b_Coda_11.flac
7b416d29e7e0771e93580d9953f105c186540c4fe9b92f6d7f041546fb559905  S04/sw140b_Coda_12.flac
554f19d76e826bab028887259e0635f820003c9a0448b669b9bdefdfbe552087  S04/sw140b_Coda_25.flac
9ce898b87048f76771edc2033abe9b12dc6ce7caea9eb6406493b01480479880  S04/sw143a_Coda_5.flac
e607ae6d920c23e6f6fd423da7962b9c1a6870cd3663844e22ec9641bf3ba32f  S04/sw143a_Coda_7.flac
"""
PAIRS = [
    ("140b", 11, 27, 30), ("140b", 12, 10, 11), ("140b", 12, 11, 13),
    ("140b", 25, 8, 9), ("143a", 7, 38, 41), ("143a", 5, 8, None),
]
RATE = 60000


@dataclass
class Mark:
    row: int
    role: int
    clicks: list

    @property
    def start(self):
        return self.clicks[0]


def read(path):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    marks = []
    for i in range(1, sheet.nrows):
        row = sheet.row_values(i)
        ticks = sorted(F(x) for x in row[4:] if x != "")
        assert row[1] in (0, 1) and len(ticks) == row[0] and len(ticks) >= 2
        marks.append(Mark(i+1, int(row[1]), ticks))
    return sorted(marks, key=lambda m: (m.start, m.row))


def prior(marks, role):
    recent = [m for m in marks if m.role == role][-6:][::-1]
    gaps = []
    for a, b in pairwise(recent):
        gap = a.start-b.start
        if gap > 30:
            break
        gaps.append(gap)
    assert len(gaps) >= 2
    p = median(gaps)
    assert F(3, 2) <= p <= 8
    return recent[:len(gaps)+1], p, max(abs(g-p) for g in gaps) <= F(1, 2)


def prepare(root):
    for line in FILES.strip().splitlines():
        digest, name = line.split()
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError("wrong source version: "+name)
    trials = []
    for tag, clip, row, expected in PAIRS:
        path = root/"S04"/f"sw{tag}_Coda_{clip}.xls"
        marks = read(path)
        i, = [j for j, m in enumerate(marks) if m.row == row]
        a, b = marks[i], marks[i-1]
        assert i and b.role != a.role and 0 < a.start-b.start <= 10
        ah, p, steady = prior(marks[:i], a.role)
        bh, _, _ = prior(marks[:i], b.role)
        interval = a.start-ah[0].start
        miss = interval-p
        assert steady and interval <= 12 and F(1, 2) < abs(miss) < p/2
        nxt = next((m for m in marks[i+1:] if m.role == b.role and 0 < m.start-a.start <= 10), None)
        assert (nxt.row if nxt else None) == expected
        assert (miss > 0) == (expected is None)
        label = f"{tag}.{clip}/{row}"
        trials.append((label, path.with_suffix(".flac"), marks, a, nxt, ah+bh))
    print("RW-01 checked 10 files, 6 cues, 5 early cues with returns, 1 late without listed return")
    return trials


def decode(path):
    meta = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=sample_rate,channels,time_base,duration_ts",
        "-of", "json", str(path)])
    stream, = json.loads(meta)["streams"]
    assert stream["channels"] == 1 and int(stream["sample_rate"]) == RATE
    expected = F(stream["time_base"])*int(stream["duration_ts"])*RATE
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror",
                                   "-i", str(path), "-map", "0:a:0", "-f", "s32le", "-"])
    assert len(raw) == 4*expected and len(raw) % 4 == 0
    return memoryview(raw).cast("i")


def available(n, start):
    end = F(n, RATE)
    assert 0 <= start < end
    return min(F(10), end-start), start+10 < end, start+10 <= end-F(1, RATE)


def longest_zero(pcm, start):
    longest = run = 0
    for x in pcm[ceil(RATE*start):floor(RATE*(start+10))+1]:
        run = 0 if x else run+1
        longest = max(longest, run)
    return longest


def coverage(trials):
    print("RW-02 cue seconds-capped full last-sample-full longest-zero-samples recorded-target")
    prev = None
    for label, path, marks, a, nxt, _ in trials:
        if prev != path:
            pcm = decode(path)
            prev = path
        assert all(0 <= t*RATE < len(pcm) for m in marks for t in m.clicks)
        window, full, last = available(len(pcm), a.start)
        zero = longest_zero(pcm, a.start)
        scored = nxt is not None and nxt.start*RATE < len(pcm)
        print(label, f"{float(window):.6f}", int(full), int(last), zero, int(scored))


def leads(trials):
    print("RW-03 cue lead-s-from-second last latest-input")
    counts = Counter()
    for label, _, _, a, nxt, histories in trials:
        if nxt is None:
            continue
        stamps = [a.clicks[1], a.clicks[-1], max(m.clicks[-1] for m in histories+[a])]
        diffs = [nxt.start-x for x in stamps]
        print(label, *(f"{float(d):.6f}" for d in diffs))
        for i, d in enumerate(diffs):
            counts[i] += d > 0
        counts[3] += diffs[2] >= F(1, 4)
    print("strictly positive, then latest >=250ms", *(counts[i] for i in range(4)))


def boundary_tests():
    assert available(10*RATE, F(0)) == (10, False, False)
    assert available(10*RATE+1, F(0)) == (10, True, True)
    assert available(10*RATE+1, F(1, 2*RATE)) == (10, True, False)
    assert longest_zero([1]+[0]*6000+[1], F(0)) == 6000
    assert longest_zero([0]*6000, F(1, RATE)) == 5999
    print("synthetic boundary checks pass")


if __name__ == "__main__":
    trials = prepare(Path(sys.argv[1]))
    coverage(trials)
    leads(trials)
    boundary_tests()
