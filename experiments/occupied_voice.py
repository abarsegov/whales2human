"""OCV-01. Audit durations and within-block interval intersections."""
from collections import Counter
import csv
from decimal import Decimal as D, InvalidOperation
import sys
from typing import NamedTuple

import gqa_benchmark as base
from role_mixture import sw


class Block(NamedTuple):
    tag: str
    time: tuple
    length: tuple
    bits: tuple


def intervals(path):
    blocks = base.read(path)
    lookup = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            lookup[row["Tag"][2:], D(row["TsTo"])] = row
    audit = Counter()
    result = []
    for tag, items in blocks:
        starts, bits = zip(*items)
        lengths = []
        for t in starts:
            row = lookup[tag, t]
            length = D(row["Duration"])
            if not length.is_finite() or length <= 0:
                raise ValueError("invalid duration")
            lengths.append(length)
            try:
                n = int(row["nClicks"])
                gaps = [D(row["ICI"+str(i)]) for i in range(1, n)]
                if n < 2 or not all(x.is_finite() and x > 0 for x in gaps):
                    raise ValueError
            except (KeyError, InvalidOperation, ValueError):
                audit["unverified"] += 1
            else:
                audit["over_1ms" if abs(sum(gaps)-length) > D(".001") else "within_1ms"] += 1
        result.append(Block(tag, starts, tuple(lengths), tuple(map(int, bits))))
    assert sum(audit.values()) == 2888
    return result, audit


def graph(b, padding=D(0)):
    """Earlier active indices as bit masks at each onset. Equality is allowed."""
    active = {}
    masks = []
    for i, (t, duration) in enumerate(zip(b.time, b.length)):
        active = {j: end for j, end in active.items() if end > t}
        masks.append(sum(1 << j for j in active))
        active[i] = t+max(D(0), duration+padding)
    return masks


def conflicts(bits, masks):
    wearer = sum(x << i for i, x in enumerate(bits))
    return [wearer & m if x else 0 for x, m in zip(bits, masks)]


def audit(blocks, padding=D(0)):
    counts = Counter()
    for b in blocks:
        n = len(b.bits)
        masks = graph(b, padding)
        bad = conflicts(b.bits, masks)
        counts["blocks"] += 1
        counts["max_block"] = max(counts["max_block"], n)
        counts["peak"] = max(counts["peak"], max(m.bit_count()+1 for m in masks))
        counts["edges"] += n-1
        counts["switches"] += sw(b.bits)
        if any(bad):
            counts["affected_blocks"] += 1
            counts["affected_edges"] += n-1
            counts["affected_marks"] += n
            counts["forced_wearers"] += len({i for j, m in enumerate(bad) if m
                                              for i in range(j+1) if i == j or (m >> i) & 1})
        for i, mask in enumerate(masks):
            for j in range(i):
                if mask >> j & 1:
                    counts["pairs"] += 1
                    counts[str(b.bits[j])+str(b.bits[i])] += 1
                    counts["nonadjacent"] += (i-j > 1)
                    counts["nonadjacent11"] += (i-j > 1 and b.bits[i] == b.bits[j] == 1)
        assert sum(m.bit_count() for m in bad) == sum(
            b.bits[i]*b.bits[j] for i, t in enumerate(b.time) for j in range(i)
            if b.time[j]+b.length[j]+padding > t)
    return counts


def report(path):
    blocks, check = intervals(path)
    print("duration check", *(f"{k}={check[k]}" for k in ("within_1ms", "over_1ms", "unverified")))
    assert len(blocks) == 221
    labels = ("blocks", "edges", "switches", "max_block", "peak", "pairs", "00", "01", "10", "11",
              "nonadjacent", "nonadjacent11", "affected_blocks", "affected_marks", "affected_edges", "forced_wearers")
    print("tag", *labels)
    for tag in ["all"]+base.TAGS:
        a = audit([b for b in blocks if b.tag == tag or tag == "all"])
        print(tag, *(a[k] for k in labels))
        assert a["pairs"] == sum(a[k] for k in ("00", "01", "10", "11"))
    print("PASS duration support and all pairs counted within fixed blocks")


if __name__ == "__main__":
    report(sys.argv[1])
