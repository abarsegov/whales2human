"""RPH-02. Loss of alignment freedom and dependence between offsets on one date."""
from collections import defaultdict
from fractions import Fraction as F
from math import lcm
import sys

from stream_phase import Cell, hist, intervals, moment, partition, score


def coupled(rows):
    """Exact law of total switches using the same uniform offset rank per date."""
    counts = [sum(end-start for start, end, s in row) for row in rows]
    den = lcm(*counts)
    shifts = defaultdict(int)
    shifts[0] = 0
    for row, n in zip(rows, counts):
        rank = prev = 0
        for i, j, s in row:
            shifts[rank*(den//n)] += s-prev
            rank += j-i
            prev = s
        assert rank == n
    current = 0
    masses = defaultdict(int)
    points = sorted(shifts)+[den]
    for left, right in zip(points, points[1:]):
        current += shifts[left]
        assert current >= 0
        masses[current] += right-left
    law = [masses[j] for j in range(max(masses)+1)]
    assert sum(law) == den
    assert F(moment(law), den) == sum(F(moment(hist(row)), n) for row, n in zip(rows, counts))
    return law


def check():
    # Different ranks, disjoint allowed pieces and opposite switch changes.
    x = [Cell(-8, -6, 1), Cell(2, 3, 2)]
    y = [Cell(0, 1, 3), Cell(3, 4, 1)]
    assert coupled([x, y]) == [0, 0, 1, 2, 3]


def report(path):
    check()
    blocks, _ = intervals(path)
    parts = [partition(b) for b in blocks]
    keep = [(b, p) for b, p in zip(blocks, parts) if b.tag != "061b"]
    drop = score(*zip(*keep), "M", "omit_061b")
    ends = score(blocks, parts, "E", "keep_both_end_credits")
    by_day = defaultdict(list)
    for b, p in zip(blocks, parts):
        by_day[b.tag].append(p["M"])
    laws = [coupled(rows) for rows in by_day.values()]
    assert len(laws) == 14
    rank = score(blocks, parts, "M", "couple_offset_ranks_by_date", laws)
    print("passes deletion endpoints date_coupling endpoint_support",
          *(x.residual > 0 and x.tail <= F(1, 40) for x in (drop, ends, rank)),
          ends.variable >= 20 and ends.dates >= 6)
    print("PASS coupled marginals and disjoint-grid toy")


if __name__ == "__main__":
    report(sys.argv[1])
