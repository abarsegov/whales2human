"""Every listed anchor stays in its component, even if the comparison is undefined."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replicate import load, classify, table, totals, mean

SHARED = "sw05_199a sw05_199b sw05_199c sw17_182a sw17_182b sw17_186a sw17_186b".split()
LIMIT = F(1, 20)


def panels(data, groups):
    for name, requested in [("all", sorted(groups)), ("paired-tag list", SHARED)]:
        for gate in (True, False):
            by_tag = {k: table(data[k].values(), gate) for k in requested if k in groups}
            by_group = defaultdict(Counter)
            for k, c in by_tag.items():
                if sum(c.values()):
                    by_group[groups[k]].update(c)
            yield name, gate, requested, by_tag, dict(sorted(by_group.items()))


def bound(c):
    n, m, d, u = totals(c)
    return F(d, n), F(d + u + n - m, n), F(c["FN"], n), F(c["FP"], n)


def reclassify(pairs):
    # One correction costs one row. Take the rows with greatest weight first.
    amounts = sorted([F(1, n) for n, d in pairs for _ in range(d)], reverse=True)
    err = sum(amounts, F(0))
    k = 0
    while err > LIMIT * len(pairs):
        err -= amounts[k]
        k += 1
    return k


def summarize(panel):
    parts = list(panel.values())
    pooled = sum(parts, Counter())
    n, m, d, u = totals(pooled)
    margins = tuple(mean(b) for b in zip(*(bound(c) for c in parts)))
    pairs = [(totals(c)[0], totals(c)[2]) for c in parts]
    return margins, bound(pooled)[:2], reclassify(pairs), (n, m, d, u)


def pct(values):
    return " ".join(f"{float(x):.5%}" for x in values)


def report(name, gate, requested, by_tag, by_group):
    print("\nPanel", name, "strict" if gate else "without count agreement")
    print("absent", " ".join(k for k in requested if k not in by_tag) or "-")
    print("no anchors", " ".join(k for k, c in by_tag.items() if not c) or "-")
    print("anchors but none covered", " ".join(k for k, c in by_tag.items()
                                             if c and not totals(c)[1]) or "-")
    if requested == SHARED:
        for k, c in by_tag.items():
            print("tag", k, "all covered definite uncertain", *totals(c))
    print("component  all covered excluded FN FP uncertain  lower upper")
    for key, c in by_group.items():
        n, m, d, u = totals(c)
        print("+".join(key), n, m, n-m, c["FN"], c["FP"], u, pct(bound(c)[:2]))
    print("omit  groups all covered definite uncertain  equal-low high FN FP  pooled-low high  min-corrections")
    if not by_group:
        print("no anchors, abstain")
        return
    lows = []
    for omit in [None] + list(by_group):
        subset = {k: c for k, c in by_group.items() if k != omit}
        if not subset:
            print("+".join(omit), "empty")
            continue
        avg, pool, k, total = summarize(subset)
        lows.append(avg[0])
        print("+".join(omit) if omit else "none", len(subset), *total, pct(avg), pct(pool), k)
    if len(lows) > 1:
        print("omission lower range", pct([min(lows[1:]), max(lows[1:])]))
    decision = "above 5%" if min(lows) > LIMIT else "unresolved"
    print("rule", decision if len(by_group) >= 4 else "abstain, too few components after omission")


if __name__ == "__main__":
    events, minutes, groups = load()
    rows = {k: classify(events[k], minutes[k]) for k in groups}
    for panel in panels(rows, groups):
        report(*panel)
