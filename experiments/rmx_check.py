"""Independent RMX counts and conditional edge expectations (stdlib only)."""
import csv
import sys
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import gqa_check


def edge_expectation(a, b):
    # A position is (pool identifier, zeros, ones, fixed value or None).
    pa, za, oa, va = a
    pb, zb, ob, vb = b
    if va is not None and vb is not None:
        return Fraction(va != vb)
    if va is not None:
        return Fraction(zb if va else ob, zb + ob)
    if vb is not None:
        return Fraction(za if vb else oa, za + oa)
    if pa == pb:
        n = za + oa
        return Fraction(2 * za * oa, n * (n - 1))
    return Fraction(za * ob + oa * zb, (za + oa) * (zb + ob))


def positions(labels, mode):
    n = len(labels)
    result = [None] * n
    if mode == 'fixed':
        for i in set((0, n - 1)):
            result[i] = (None, 0, 0, labels[i])
        if n > 2:
            interior = labels[1:-1]
            for i in range(1, n - 1):
                result[i] = (0, interior.count(0), interior.count(1), None)
    else:
        for start in range(0, n, 6):
            chunk = labels[start:start + 6]
            for i in range(start, start + len(chunk)):
                result[i] = (start, chunk.count(0), chunk.count(1), None)
    return result


def counts(path, tags):
    selected = set(tags)
    source = [b for tag, b in gqa_check.blocks(path) if tag in selected]
    labels = [[x[1] for x in block] for block in source]
    s = sum(a != b for seq in labels for a, b in zip(seq, seq[1:]))
    edges = sum(max(0, len(seq) - 1) for seq in labels)
    n0 = sum(seq.count(0) for seq in labels)
    n1 = sum(seq.count(1) for seq in labels)
    n = n0 + n1
    g = Fraction(edges * 2 * n0 * n1, n * (n - 1)) if n > 1 else Fraction(0)
    local = fixed = chunks = Fraction(0)
    for seq in labels:
        n0, n1, n = seq.count(0), seq.count(1), len(seq)
        if n > 1:
            local += Fraction(2 * n0 * n1, n)
        for mode in ('fixed', 'chunks'):
            ps = positions(seq, mode)
            expectation = sum((edge_expectation(a, b) for a, b in zip(ps, ps[1:])), Fraction(0))
            if mode == 'fixed':
                fixed += expectation
            else:
                chunks += expectation
    return s, g, local, fixed, chunks


def triggers(path):
    rows = defaultdict(list)
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            tag = row['Tag'].removeprefix('sw')
            if tag in gqa_check.TAGS:
                rows[tag].append((Fraction(row['TsTo']), row))
    times = {tag: sorted(t for t, _ in entries) for tag, entries in rows.items()}
    lookup = {(tag, t): row for tag, entries in rows.items() for t, row in entries}
    totals = {tag: [0] * 8 for tag in gqa_check.TAGS}
    half = Fraction(1, 2)
    for tag, block in gqa_check.blocks(path):
        for i, (t, credit) in enumerate(block):
            index = bisect_right(times[tag], t)
            if index < len(times[tag]) and times[tag][index] <= t + half:
                continue
            outcome = block[i + 1][1] if i + 1 < len(block) else 2
            totals[tag][outcome] += 1
            if credit == 0:
                totals[tag][3 + outcome] += 1
                elapsed = Fraction(0)
                for j in (1, 2):
                    try:
                        ici = Fraction(lookup[tag, t][f'ICI{j}'])
                    except (ValueError, ZeroDivisionError):
                        break
                    if ici <= 0:
                        break
                    elapsed += ici
                    if elapsed > half:
                        break
                    totals[tag][5 + j] += 1
    return {tag: tuple(x) for tag, x in totals.items()}


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python rmx_check.py PATH_TO_CSV')
    print('S G L fixed chunks:', *counts(sys.argv[1], gqa_check.TAGS))
    for tag, values in triggers(sys.argv[1]).items():
        print(tag, *values)


if __name__ == '__main__':
    main()
