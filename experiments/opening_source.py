"""fe8c9aa1. python -I opening_source.py S01.csv roles.csv Shane_Annotations.xlsx hf7.json S07"""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, combinations
import json
from pathlib import Path
import sys
import wave

import numpy as np
import openpyxl
from scipy.signal import butter, sosfiltfilt

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S81 = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
HF = "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"
MS = D(".001")
US = D(".000001")


def digits(x):
    return D(str(x or 0))


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(enumerate(csv.DictReader(f), 2))


def gaps(r):
    return tuple(digits(r.get(f"ICI{i}")) for i in range(1, int(r["nClicks"])))


def onset(r):
    return digits(r["TsTo"])


def times(r):
    return tuple(accumulate(gaps(r), initial=onset(r)))


def annotations(primary, second, workbook):
    for path, h in [(primary, S01), (second, S19), (workbook, S81)]:
        assert sha256(path.read_bytes()).hexdigest() == h
    target = dict(read(primary))[1685]
    assert target["REC"] == "sw085a001_1851" and gaps(target)[0] == 4*US
    tables = read(second)
    excel = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
    raw = excel["AllCodas"].values
    head = next(raw)
    sheet = [(i, dict(zip(head, cells))) for i, cells in enumerate(raw, 2)]
    excel.close()
    records = {"S01": target}
    for name, table in [("S19A", tables), ("S81A", sheet)]:
        linked = [(i, r) for i, r in table if r.get("REC") == target["REC"]
                  and abs(onset(r)-onset(target)) <= MS]
        print(name, "source rows", [i for i, _ in linked])
        if len(linked) == 1:
            records[name] = linked[0][1]
    if len(records) == 3:
        print("same codaNUM2018", int(records["S19A"]["codaNUM2018"]) == int(records["S81A"]["codaNUM2018"]))
    print("source n local-role coda-key offset-us first-gap-us duration-residual-us")
    for name, r in records.items():
        print(name, r["nClicks"], r["Whale"], r.get("codaNUM2018", "-"),
              *[round(float(v/US), 6) for v in (onset(r)-onset(target), gaps(r)[0],
                                                digits(r["Duration"])-sum(gaps(r)))])
    for a, b in combinations(records, 2):
        left, right = records[a], records[b]
        x, y = times(left), times(right)
        if len(x) == len(y):
            g = max(abs(u-v) for u, v in zip(gaps(left), gaps(right)))
            err = max(abs(u-v) for u, v in zip(x, y))
            print(a, b, "max gap & mark differences us, gaps within 1 us",
                  float(g/US), float(err/US), g <= US)
        elif abs(len(x)-len(y)) == 1:
            long, short = sorted((x, y), key=len, reverse=True)
            print(a, b, "mark errors us after omitting mark 1 or 2",
                  *[float(max(abs(u-v) for u, v in zip(long[:j]+long[j+1:], short))/US) for j in (0, 1)])
        else:
            print(a, b, "different counts by more than one")
    return records, tables


def clips(meta, folder):
    archive = json.loads(meta.read_bytes())
    assert archive["sha"] == HF
    hashes = {r["rfilename"]: r["lfs"]["sha256"] for r in archive["siblings"] if r["rfilename"].endswith(".wav")}
    assert len(hashes) == 1501
    formats = {}
    for i in range(1, 1502):
        path = folder/f"{i}.wav"
        assert sha256(path.read_bytes()).hexdigest() == hashes[path.name]
        with wave.open(str(path)) as w:
            assert w.getsampwidth() == 2
            formats[i] = w.getframerate(), w.getnchannels(), w.getnframes()
    print("verified", len(formats), "sample rates", sorted(Counter(v[0] for v in formats.values()).items()))
    for hz in sorted(set(v[0] for v in formats.values())):
        print("Hz interval-us 4us-in-samples", hz, round(1e6/hz, 4), round(4e-6*hz, 5))
    return formats


def hit(folder, i, start, marks):
    keep = []
    for m in marks:
        if not keep or m-keep[-1] > MS:
            keep.append(m)
    if len(keep) < 5:
        return None
    with wave.open(str(folder/f"{i}.wav")) as w:
        hz, ch = w.getframerate(), w.getnchannels()
        y = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, ch).astype(float)
    # 20 kHz upper edge specified in fe8c9aa1 (earlier #465 version used 30 kHz).
    sos = butter(4, (2000, min(20000, .45*hz)), fs=hz, output="sos", btype="bandpass")
    energy = sosfiltfilt(sos, y, axis=0)**2
    floor = np.median(energy, axis=0)*100
    width = round(.002*hz)
    g = np.diff(np.array([float(m-keep[0]) for m in keep]))
    scores = []
    for order in (g, g[::-1], np.roll(g, 1)):
        centers = np.rint((float(start)+np.r_[0., np.cumsum(order)])*hz).astype(int)
        assert centers[0] >= width and centers[-1]+width < len(y)
        band = energy[centers[:, None]+np.arange(-width, width+1)]
        passed = (band.max(1) >= floor).all(0) & (np.ptp(band.argmax(1), axis=0) <= .001*hz)
        scores.append(tuple((np.flatnonzero(passed)+1).tolist()))
    return scores


def run(primary, second, workbook, meta, folder):
    records, table = annotations(primary, second, workbook)
    formats = clips(meta, folder)
    refs = [i for i in range(1204, 1423) if i != 1390]
    matched = 0
    gap_count = 0
    control = []
    # As in #748, use REC order of appearance, then role and physical line within each REC.
    blocks = defaultdict(list)
    for line, row in table[:218]:
        assert row["Tag"] == "sw061b"
        blocks[row["REC"]].append((line, row))
    order = [item for block in blocks.values()
             for item in sorted(block, key=lambda x: (int(x[1]["Whale"]), x[0]))]
    for (line, r), i in zip(order, refs, strict=True):
        hz, ch, size = formats[i]
        g = gaps(r)
        gap_count += int(abs((1+sum(g))*hz-size) <= 2)
        if abs((1+digits(r["Duration"]))*hz-size) > 2:
            continue
        matched += 1
        if len(g) >= 4 and min(g) >= D(".015"):
            control.append(hit(folder, i, .5, times(r)))
    print("length matches with duration / summed gaps", matched, gap_count, flush=True)
    assert matched == 218 and control
    print("sequence matches, regular, any channel (forward, reverse, cycle), 2+ forward only",
          matched, len(control), *[sum(bool(c[j]) for c in control) for j in (0, 1, 2)],
          sum(len(f) >= 2 and not rev and not rot for f, rev, rot in control), flush=True)

    locations = defaultdict(set)
    for source, target in records.items():
        ref = times(target)
        print(source, "n distinct at >1ms", 1+sum(x > MS for x in gaps(target)))
        for name, duration in (("duration", digits(target["Duration"])), ("gaps", sum(gaps(target)))):
            found = []
            for i, (hz, channels, n) in formats.items():
                if abs((1+duration)*hz-n) <= 2:
                    found.append(i)
                    locations[i, D(".5"), ref].add("center")
            print(source, name, "center length hits", found)
        for line, r in table:
            if r["Tag"] != target["REC"][:6]:
                continue
            offset = D(".5")+onset(target)-onset(r)
            if offset < D(".005"):
                continue
            for duration in {digits(r["Duration"]), sum(gaps(r))}:
                if offset+ref[-1]-ref[0] > 1+duration:
                    continue
                for i, (hz, channels, n) in formats.items():
                    if abs((1+duration)*hz-n) <= 2 and offset+ref[-1]-ref[0]+D(".005") <= D(n)/hz:
                        locations[i, offset, ref].add("S19A-"+str(line))
    leads = 0
    print("unique placements, clips", len(locations), len({key[0] for key in locations}))
    for (i, offset, ref), owners in sorted(locations.items()):
        matches = hit(folder, i, offset, ref)
        if matches is not None:
            f, rev, rot = matches
            leads += int(len(f) >= 2 and not rev and not rot)
        print("clip", i, "offset", round(float(offset), 6), sorted(owners), "channels", matches)
    print("two-channel exclusive leads", leads)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
