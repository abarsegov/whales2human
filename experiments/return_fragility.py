"""Single-annotation stress test for b47409d1, plan 62a8e74e."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import file_digest
from math import fsum, log2
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_destination as rd

HZ = 60_000
MS = 60
MANIFEST = "eafbf73d631ded17b92aed2ff31c1438aa707f1bd9c700850bd39706a88de23c"
CLIPS = {"sw140a": [2, 3, 15, 16], "sw140b": [11, 12, 13, 14, 25, 27],
         "sw143a": list(range(1, 10))}


def exact_model(train, n):
    by_prev, margin = defaultdict(Counter), Counter()
    for e in train:
        if n[e.b] != n[e.p]:
            by_prev[n[e.p]][n[e.b]] += 1
            margin[n[e.b]] += 1

    def mass(k):
        return margin[k] + F(4, 5)**(k-1)

    def probability(p, a):
        if p == a:
            return None
        prior = mass(a)/(margin.total()+5-mass(p))
        return (by_prev[p][a]+10*prior)/(by_prev[p].total()+10)

    def ratio(p, a, b):
        if p == a or p == b:
            return F(1)
        if a != b:
            return F(9, 10)
        return F(9, 10) + F(1, 10)/probability(p, a)

    return ratio, probability


def triple(e):
    return e.p, e.a, e.b


def sensitivity(train, arm, n, streak):
    ratio, prob = exact_model(train, n)
    check = rd.fit(train, n, streak)
    uses = defaultdict(list)
    original = {}
    for e in arm:
        for c in triple(e):
            uses[c].append(e)
        original[e] = log2(ratio(*map(n.get, triple(e))))
        assert abs(original[e]-check(e, n[e.a])) < 1e-12
    total = fsum(original.values())
    peak = max(arm, key=original.get)
    rare = [e for e in arm if n[e.p] != n[e.a] and prob(n[e.p], n[e.a]) < F(1, 10)]
    print("panel total bits", len(arm), f"{total:+.8f}", "distinct trains", len(uses))
    print("max bits sumWithoutMax multiplicity", f"{original[peak]:+.8f}",
          f"{total-original[peak]:+.8f}", sum(v == original[peak] for v in original.values()))
    print("top P A B uses", *(len(uses[c]) for c in triple(peak)))
    print("low-prob returns changes hits hitBits remainingBits", len(rare),
          sum(n[e.b] != n[e.p] for e in rare), sum(n[e.b] == n[e.a] for e in rare),
          f"{fsum(original[e] for e in rare if n[e.b]==n[e.a]):+.8f}",
          f"{fsum(original[e] for e in arm if e not in rare):+.8f}")

    leave, edits, pivot = [], [], set()
    for c, touched in uses.items():
        removed = total-fsum(original[e] for e in touched)
        leave.append(removed)
        for k in [n[c]-1, n[c]+1]:
            if k < 2:
                continue
            by_call = n.copy()
            by_call[c] = k
            value = removed + fsum(log2(ratio(*map(by_call.get, triple(e)))) for e in touched)
            # The stay probabilities cancel for every amended outcome.
            second = rd.fit(train, by_call, streak)
            assert abs(value-removed-fsum(second(e, by_call[e.a]) for e in touched)) < 1e-11
            if value <= 0:
                pivot.add(c)
            edits.append(value)
    for name, scores in (("edits", edits), ("deleted", leave)):
        print(name, "N flips min max", len(scores), sum(x <= 0 for x in scores),
              f"{min(scores):+.8f}", f"{max(scores):+.8f}")
    print("distinct pivotal", len(pivot), "also in top", len(pivot & set(triple(peak))))
    ties = [e for e in arm if original[e] == original[peak]]
    for e in ties:
        print("max panel/row P A B uses pivot", e.b.tag, e.b.row, *map(n.get, triple(e)),
              *(len(uses[c]) for c in triple(e)), *(int(c in pivot) for c in triple(e)))
    print("max distinct records", len({(e.b.tag, e.b.rec) for e in ties}))
    return set(uses), pivot, set(triple(peak)), {c for e in ties for c in triple(e)}


def scan(x, phase):
    # Same grid as early_sound.py. No worksheet input to the scanner.
    dx = abs(np.diff(x.astype(np.int32), prepend=np.int32(0)))
    centers = np.arange(phase, len(x)-25*MS, 10*MS)
    centers = centers[centers > 75*MS]
    found = set()
    for start in range(0, len(centers), 256):
        t = centers[start:start+256]
        base = dx[t[:, None]+np.arange(-75*MS, -25*MS)]
        local = dx[t[:, None]+np.arange(-25*MS, 25*MS+1)]
        k = local.argmax(axis=1)
        cut = 12*np.maximum(1, np.median(base, axis=1))
        keep = (abs(k-25*MS) <= 5*MS) & (local[np.arange(len(k)), k] >= cut)
        found.update((t[keep]+k[keep]-25*MS).tolist())
    return sorted(found)


def vicinity(seq, t, tol):
    return bisect_right(seq, t+tol)-bisect_left(seq, t-tol)


def audio(args, groups):
    assert file_digest_sha(args.manifest) == MANIFEST
    hashes = {p: h for h, p in (line.split() for line in args.manifest.read_text().splitlines())}
    inventory = {f"{tag}_Coda_{i}" for tag, ids in CLIPS.items() for i in ids}
    needed = {c.rec for c in groups[0]}
    take = sorted(needed & inventory)
    print("files needed inventoried missing", len(needed), len(take), len(needed-inventory))
    results, clicks = {}, {}
    for rec in take:
        path = args.s04 / (rec+".flac")
        assert file_digest_sha(path) == hashes["S04/"+path.name]
        info = sf.info(str(path))
        assert (info.format, info.subtype, info.samplerate, info.channels) == ("FLAC", "PCM_16", HZ, 1)
        x, hz = sf.read(str(path), dtype="int16")
        assert hz == HZ and x.ndim == 1
        grids = [scan(x, phase) for phase in (0, 5*MS)]
        sh = xlrd.open_workbook(str(path.with_suffix(".xls"))).sheet_by_index(0)
        samples = {j+1: [round(t*HZ) for t in sh.row_values(j)[4:] if t != ""]
                   for j in range(1, sh.nrows)}
        marks = sorted(t for seq in samples.values() for t in seq)
        extras = [[t for t in g if not vicinity(marks, t, 10*MS)] for g in grids]
        for c in groups[0]:
            if c.rec != rec:
                continue
            train = samples[c.row]
            assert len(train) == len(c.gaps)+1 and 0 <= min(train) <= max(train) < len(x)
            assert abs(train[0]-round(c.start*HZ/1e9)) <= 1

            def visible(t):
                return all(vicinity(g, t, 5*MS) for g in grids)

            supported = sum(visible(t) for t in train)
            clicks[c] = (len(train), supported)
            flags = [supported == len(train)]
            for shift in (-HZ, HZ):
                inbounds = min(train)+shift >= 0 and max(train)+shift < len(x)
                flags.extend([inbounds, inbounds and all(visible(t+shift) for t in train)])
            flags.append(any(vicinity(marks, t, 10*MS) > 1 for t in train))
            flags.append(any((abs(x[max(0, t-5*MS):t+5*MS+1].astype(np.int32)) >= 32767).any()
                             for t in train))
            # Require a peak away from marks in each grid and a match across grids.
            flags.append(any(train[0] < t < train[-1] and vicinity(extras[1], t, 5*MS)
                             for t in extras[0]))
            results[c] = flags
    print("sample trains covered clicks hitClicks all edgeOK-1 hit-1 edgeOK+1 hit+1 near rail extra")
    for label, group in zip(("participating", "pivotal", "first-max", "all-max"), groups):
        use = sorted(group.intersection(results))
        print(label, len(group), len(use), *(sum(clicks[c][i] for c in use) for i in range(2)),
              *(sum(results[c][i] for c in use) for i in range(8)))


def file_digest_sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for arg in ["code", "retagged", "s01", "s04", "manifest"]:
        parser.add_argument("--"+arg, type=Path, required=True)
    args = parser.parse_args()
    rc, rows, n, streak, _ = rd.inputs(args)
    train = [e for e in rows if e.b.tag in rc.EARLY]
    for panel in rc.PANELS[1:3]:
        arm = [e for e in rows if e.b.tag in panel]
        groups = sensitivity(train, arm, n, streak)
        if panel == rc.PANELS[2]:
            audio(args, groups)


if __name__ == "__main__":
    main()
