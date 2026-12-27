"""DVW-01. Match annotated onsets without reading any interval as a feature."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

RATE = 20000  # TsTo has at most four decimals. Reserve one half tick for medians.
WIDTH = RATE*2//5
PANELS = (("main", 200, 0), ("thin", 100, 0), ("wide", 400, 0),
          ("minus", 200, -30), ("plus", 200, 30))


def checked(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    return path


def source(folder):
    folder = Path(folder)
    s = Path(json.loads(folder.read_text())["s.csv"]) if folder.is_file() else folder/"s.csv"
    return checked(s, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")


def starts(folder):
    streams = defaultdict(list)
    with source(folder).open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t = Fraction(r["TsTo"])*RATE
            assert t.denominator == 1 and t % 2 == 0
            streams[r["Tag"]].append((int(t), i))
    assert sum(map(len, streams.values())) == 3933
    return streams


def peak(ordered):
    # Width in ticks. The first maximum encountered also has earliest left edge.
    left = start = stop = 0
    for end, (x, _, _) in enumerate(ordered, 1):
        while x-ordered[left][0] > WIDTH:
            left += 1
        if end-left > stop-start:
            start, stop = left, end
    return ordered[start:stop]


def calibrate(train, other):
    ordered = sorted((b-a, i, j) for a, i in train for b, j in other)
    top = peak(ordered)
    n = len(top)
    if not n:
        return None
    offset = (top[n//2][0]+top[(n-1)//2][0])//2
    na, nb = (len({e[k] for e in top}) for k in (1, 2))
    rival = len(peak([item for item in ordered if abs(item[0]-offset) > RATE]))
    if min(na, nb) >= 6 and n >= 2*rival:
        return offset, n, na, nb, rival


def isolate(edges):
    degree = Counter(i for pair in edges for i in pair)
    return {pair for pair in edges if all(degree[i] == 1 for i in pair)}


def digest(edges):
    data = "".join(f"{a},{b}\n" for a, b in sorted(edges))
    return hashlib.sha256(data.encode("ascii")).hexdigest()


def build(streams, verbose=False):
    candidates = {name: set() for name, _, _ in PANELS}
    count = passed = 0
    for a, b in combinations(sorted(streams), 2):
        if a[:-1] != b[:-1]:
            continue
        blocks = [[p for p in streams[a] if p[0]//(300*RATE) % 2 == parity]
                  for parity in (0, 1)]
        for held in (0, 1):
            count += 1
            clock = calibrate(blocks[1-held], streams[b])
            if not clock:
                if verbose:
                    print(a, b, held, "abstain")
                continue
            passed += 1
            offset, n, na, nb, rival = clock
            if verbose:
                print(a, b, held, f"{offset/RATE:.5f}", n, na, nb, rival)
            for x, i in blocks[held]:
                for y, j in streams[b]:
                    residual = y-x-offset
                    for name, width, shift in PANELS:
                        if abs(residual-shift*RATE) <= width*(RATE//1000):
                            candidates[name].add((min(i, j), max(i, j)))
    edges = {name: isolate(pairs) for name, pairs in candidates.items()}
    if verbose:
        print("clocks", passed, "of", count)
        for key, linked in edges.items():
            print(key, len(candidates[key]), len(linked), digest(linked))
    return edges


def catalog(base):
    path = checked(Path(base)/"tools/coda-pairs.csv",
                   "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    with path.open() as f:
        pairs = {tuple(sorted((int(r["line"]), int(r["other_line"]))))
                 for r in csv.DictReader(f) if r["table"] == "S19A"}
    assert len(pairs) == 461
    return pairs


def panels(base, folder, verbose=False):
    edges = build(starts(folder), verbose)
    listed = catalog(base)
    main = edges["main"]
    overlap = len(main & listed)
    sufficient = (overlap*5 >= 4*len(main)
                  and max(len(edges["minus"]), len(edges["plus"]))*10 < len(main))
    if verbose:
        print("main listed", overlap, "unlisted", len(main)-overlap,
              "catalog edges", len(listed), "isolated", len(isolate(listed)))
        print("plausibility gate", sufficient)
    edges.update(listed=isolate(listed), both=main & listed, outside=main-listed)
    return edges


def fixture():
    t = [(RATE*(19*k*k+5*k), k+1) for k in range(14)]
    b = [(x-17*RATE, i+20) for x, i in t]
    assert calibrate(t, b) == (-17*RATE, 14, 14, 14, 1)
    assert calibrate(t[:5], b) is None
    assert not calibrate(t, b+[(x+3*RATE, i+20) for x, i in b])
    assert isolate({(1, 3), (1, 4), (2, 6), (6, 8), (7, 9)}) == {(7, 9)}
    assert len(peak([(0, 1, 1), (WIDTH, 2, 2), (WIDTH+1, 3, 3)])) == 2


if __name__ == "__main__":
    assert __debug__
    fixture()
    print("PASS clocks, missing peaks, competing peaks, ambiguity, closed endpoint")
    print("tag_A tag_B held offset_s peak distinct_A distinct_B distant_peak")
    panels(*sys.argv[1:], verbose=True)
