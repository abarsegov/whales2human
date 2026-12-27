"""GQA-02. Timing and exact variance on the artificial T-3813 stress masks."""
import csv
import math
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
from pathlib import Path

import gap_quartets as design
import gqa_check

TAGS = "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()
DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def read(path):
    assert sha256(Path(path).read_bytes()).hexdigest() == DIGEST
    tags = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tags[r["Tag"][2:]].append((Decimal(r["TsTo"]), r["REC"], r["Focal"]))
    blocks = []
    for name in TAGS:
        current = []
        for t, same in groupby(sorted(tags[name]), key=lambda r: r[0]):
            same = list(same)
            _, rec, role = same[0]
            good = len(same) == 1 and role in ("0.0", "1.0")
            if current and (not good or rec != previous or t-current[-1][0] > 10):
                blocks.append((name, current))
                current = []
            if good:
                current.append((t, role[0]))
                previous = rec
        if current:
            blocks.append((name, current))
    n = sum(len(v) for _, v in blocks)
    equal = sum(design.count("".join(b for t, b in v)) for _, v in blocks)
    assert (n, len(blocks), n-len(blocks), equal) == (2888, 221, 2667, 1389)
    return blocks


def masked(blocks, mask, omit=""):
    frame, changes = [], []
    missed = 0
    for number, (tag, block) in enumerate(blocks, 1):
        if tag == omit:
            continue
        hide_change = mask == "switch" or (mask == "mixed" and number % 2 == 1)
        bits = "".join(b for t, b in block)
        kept = [0]
        for i in range(1, len(block)):
            if i == len(block)-1 or (bits[i-1] != bits[i]) != hide_change:
                kept.append(i)
        for a, b in zip(kept, kept[1:]):
            seconds = F(block[b][0]-block[a][0])
            gap = design.Gap(bits[a], bits[b], seconds)
            frame.append(gap)
            change = design.count(bits[a:b+1])-int(bits[a] == bits[b])
            if mask == "switch":
                assert change == 0 or (change == -1 if gap.left == gap.right else change == 1)
            elif mask == "repeat":
                assert change == b-a-1
            changes.append(change)
            missed += b-a-1
    return frame, changes, missed


def details(frame, changes, split=True, sort_time=True):
    sets = design.groups(frame, split=split, sort_time=sort_time)
    independent = 3*sum(d*d for d in changes)
    v = sum(design.variance([0 if i is None else changes[i] for i in row]) for row in sets)
    costs = [design.costs(frame, h, split=split, sort_time=sort_time) for h in (0, 2)]
    # Each group has at least one real member, hence its maximum adds h exactly.
    assert costs[1][3] == costs[0][3]+2*len(sets)
    assert costs[1][0] == costs[0][0]+2*len(frame)
    return (independent, v, costs[0][0], costs[0][3], len(frame), len(sets)), costs


def passed(ind, v, costs):
    return 10*v <= 9*ind and all(10*high <= 3*total for total, mean, low, high in costs)


def fractions(costs):
    return [float(100*high/total) for total, _, _, high in costs]


def report(path):
    blocks = read(path)
    ref = gqa_check.check(path)
    print("tags blocks marks edges equal", len(TAGS), len(blocks), 2888, 2667, 1389)
    for mask, expected in (("switch", (1441, 1233, 1226, 594)), ("repeat", (1417, 139, 1250, 41982))):
        frame, changes, m = masked(blocks, mask)
        data, costs = details(frame, changes)
        ind, v, total, high, gaps, groups = data
        observed = sum(g.left == g.right for g in frame)
        assert (gaps, observed, m, ind) == expected
        assert observed+sum(changes) == 1389 and data == ref[mask, ""]
        print(mask, "gaps groups visible_equal hidden expected_restored", gaps, groups, observed, m, F(m, 4))
        print("variance independent quartet reduction_pct", ind, v, f"{100*(1-v/ind):.5f}")
        print("sd independent quartet", f"{math.sqrt(ind):.6f}", f"{math.sqrt(v):.6f}")
        print("setup full_s expected_s min_s max_s max_pct")
        for h, costs_h in zip((0, 2), costs):
            values = [float(x) for x in costs_h]
            print(h, *(f"{x:.6f}" for x in values), f"{100*values[-1]/values[0]:.6f}")
        print("practical gate", passed(ind, v, costs))
    print("PASS reference outcomes, two known masks and all cost identities")


if __name__ == "__main__":
    assert __debug__
    report(sys.argv[1])
