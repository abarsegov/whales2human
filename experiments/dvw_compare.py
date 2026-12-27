"""DVW-02. Compare locked DPL decisions against repeated annotations."""
import csv
import os
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

import deadline_views as links


def inputs(base, folder):
    # Always rebuild all clocks and membership before requesting any gaps.
    panels = links.panels(base, folder)
    assert links.digest(panels["main"]) == "48d2fc3c2f7e40247577eee97fa25b417ea11a01285500bfd1809d13f0e924f5"
    sys.path.insert(0, str(Path(base)/"experiments"))
    import deadline_depth as dpl
    rows, _ = dpl.load(base, folder)
    assert len(rows) == len({r.line for r in rows}) == 888
    assert all(np.isfinite(r.targets[0]) for r in rows)
    eligible = set(dpl.folds(rows, [True]*len(rows)))
    held = {r.line for r in rows if r.day in eligible}
    assert len(held) == 819
    bits, margins = {}, {}
    with links.source(folder).open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            g, j = map(dpl.gap, (row["ICI1"], row["ICI2"]))
            if g and g <= F(3, 5):
                bits[i] = int(j is not None and j <= g)
                margins[i] = j-g if j is not None else None
    assert all(bits[r.line] == r.bit for r in rows)
    maps = {}
    for name, edges in panels.items():
        other = {left: right for a, b in edges for left, right in [(a, b), (b, a)]}
        assert len(other) == 2*len(edges)
        maps[name] = other
    return rows, held, bits, margins, maps


def cases(rows, held, bits, mapping):
    return [(r, mapping[r.line], bits[mapping[r.line]]) for r in rows
            if r.line in held and mapping.get(r.line) in bits]


def table(name, sample):
    n = len(sample)
    if not n:
        print(name, 0)
        return
    t = Counter((r.bit, b) for r, _, b in sample)
    cells = [t[k] for k in ((0, 0), (0, 1), (1, 0), (1, 1))]
    match = cells[0]+cells[3]
    expected = F(0)
    for date in {r.day for r, _, _ in sample}:
        part = [(r.bit, b) for r, _, b in sample if r.day == date]
        for v in (0, 1):
            expected += F(sum(a == v for a, _ in part)*sum(b == v for _, b in part), len(part))
    print(name, n, *cells, f"{match/n:.5f}", f"{float(expected/n):.5f}",
          f"{float((match-expected)/n):+.5f}")
    return match, expected


def compare(base, folder):
    rows, held, bits, margins, maps = inputs(base, folder)
    m = maps["main"]
    primary = cases(rows, held, bits, m)
    n = len(primary)
    edges = {tuple(sorted((r.line, i))) for r, i, _ in primary}
    print("test", len(held), "linked", len(set(m) & held), "usable", n,
          "distinct edges", len(edges), "two decisions", n-len(edges))
    for who, lines in (("issue", [r.line for r, _, _ in primary]),
                       ("other", [i for _, i, _ in primary])):
        print(who, "absent/invalid ICI2", sum(margins[i] is None for i in lines),
              "ties", sum(margins[i] == 0 for i in lines))
    print("panel n 00 01 10 11 agreement within_date_chance excess")
    matched, expected = table("main", primary) or (0, F(0))
    for name in ("thin", "wide", "listed", "both", "outside"):
        table(name, cases(rows, held, bits, maps[name]))
    for day in sorted({r.day for r in rows if r.line in held}):
        table("day_"+str(day), [s for s in primary if s[0].day == day])
    counts = Counter(r.group for r, _, _ in primary)
    groups = sorted({r.group for r in rows if r.line in held})
    for group in groups:
        table("omit_"+str(group), [s for s in primary if s[0].group != group])
    for close in (True, False):
        table("near" if close else "far", [s for s in primary
              if margins[s[0].line] is not None and (abs(margins[s[0].line]) <= F(1, 100)) == close])
    enough = (n >= 40 and sum(k >= 10 for k in counts.values()) >= 2
              and all(sum(r.bit == v for r, _, _ in primary) >= 10 for v in (0, 1)))
    subsets = [[s for s in primary if s[0].bit == v] for v in (0, 1)]
    subsets += [[s for s in primary if s[0].group == g] for g in groups if counts[g] >= 10]
    stable = (n > 0 and 10*matched >= 9*n and 10*(matched-expected) >= n
              and all(section and 5*sum(r.bit == b for r, _, b in section) >= 4*len(section)
                      for section in subsets))
    print("support groups", sorted(counts.items()))
    print("adequate", enough, "rate thresholds", stable, "joint", enough and stable)
    print("all 819 possible matches", matched, "to", matched+len(held)-n)


if __name__ == "__main__":
    assert __debug__
    compare(*sys.argv[1:])
