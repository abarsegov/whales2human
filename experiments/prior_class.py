"""PC-01 / prior-class. Python 3.10+, standard library. See prior-class-plan.md."""
import csv
import hashlib
import sys
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

from prior_check import predict

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SOURCE = {"sw119a": (697, 33363), "sw078a": (0, 35538),
          "sw090a": (0, 36851), "sw091a": (0, 31504)}
OTHER = "sw061b sw085a sw097a sw100b sw103a sw106a sw114b sw115b sw133b sw134a".split()
ALT = dict(zip("sw100b sw106a sw114b sw133b".split(), "sw100a sw106b sw114a sw133a".split()))
Item = namedtuple("Item", "start line label rec segment clicks issue")


def parse(i, row):
    tag, t = row["Tag"], D(row["TsTo"])
    bounds = SOURCE.get(tag, (0, D("Infinity")))
    if tag == "sw091a":
        bounds = (0, 6432) if t < 6432 else (6432, 31504)
    c = [t]
    for j in range(1, min(int(row["nClicks"]), 41)):
        gap = D(row["ICI" + str(j)] or 0)
        if not gap.is_finite() or gap <= 0:
            break
        c.append(c[-1] + gap)
    pulse = [D(row["IPI" + str(j)] or 0) for j in (1, 2, 3)]
    issue = None
    if (len(c) >= 3 and min(c[1] - t, c[2] - c[1]) >= D(".015")
            and all(p.is_finite() and p > 0 and p != 65535 for p in pulse)):
        issue = c[2] + D(".020")
    label = {"0.0": 0, "1.0": 1}.get(row["Focal"])
    return Item(t, i, label, row["REC"], bounds, c, issue)


def outcome(x, following):
    if not following or following[0].start > x.issue + 8:
        return "missing"
    y = following[0]
    if y.rec != x.rec or y.segment != x.segment or y.start >= x.segment[1]:
        return "boundary"
    if y.label is None or (len(following) > 1 and following[1].start == y.start):
        return "ambiguous"
    if y.start < x.issue:
        raise RuntimeError("Unscreened overlap")
    return y.label


def run(source, tag):
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = sorted(parse(i, r) for i, r in enumerate(csv.DictReader(f), 2) if r["Tag"] == tag)
    if not rows:
        raise ValueError(tag)
    ticks = sorted((c, x.line, x.start) for x in rows for c in x.clicks)
    prior = defaultdict(list)
    records, bets = [], {}
    for i, x in enumerate(rows):
        low, high = x.segment
        if x.issue is None or not low <= x.start < x.issue < high:
            continue
        block = ticks[bisect_left(ticks, (x.start,)):bisect_left(ticks, (x.issue,))]
        if any(line != x.line and t >= low for _, line, t in block):
            continue
        history = prior[x.rec, x.segment]
        eligible = [r for r in history if x.start - 60 <= r.start and r.issue < x.start]
        counts = Counter(r.label for r in eligible)
        if min(counts[0], counts[1]) >= 2:
            repeat = eligible[-1].label
            majority = int(counts[1] >= counts[0])
            bets[x.line] = (repeat, majority)
            records.append((x.start, x.issue, repeat, majority, outcome(x, rows[i + 1:i + 3])))
        if x.label is not None:
            history.append(x)
    check = predict(source, tag)
    if bets != check:
        raise RuntimeError(f"Check failed for {tag}, {len(bets)} vs {len(check)} "
                           f"{sorted(set(bets.items()) ^ set(check.items()))[:4]}")
    return records


def thin(rows):
    end = D("-Infinity")
    for row in rows:
        if row[0] - 60 > end:
            yield row
            end = row[1] + 8


def stats(rows):
    known = [(r, m, y) for _, _, r, m, y in rows if y in (0, 1)]
    return (len(rows), len(known), sum(r == y for r, m, y in known),
            sum(m == y for r, m, y in known), sum(y == 0 for r, m, y in known),
            sum(y == 1 for r, m, y in known))


def pool(groups):
    return [row for rows in groups.values() for row in rows]


def show(label, groups):
    print(label, "| issued scored repeat majority always0 always1 | missing boundary ambiguous")
    acc, gain, bounds = [], [], []
    for tag, rows in groups.items():
        n, k, r, m, a, b = s = stats(rows)
        missing = Counter(row[-1] for row in rows)
        print(tag, *s, "|", *(missing[key] for key in ("missing", "boundary", "ambiguous")))
        if k:
            acc.append(r / k)
            gain.append((r - m) / k)
        if n:
            u = sum(x != z and y not in (0, 1) for _, _, x, z, y in rows)
            bounds.append(((r - m - u) / n, (r - m + u) / n))
    pooled = pool(groups)
    print("total", *stats(pooled))
    for target in (0, 1):
        print("target", target, "n repeat majority",
              *stats([row for row in pooled if row[-1] == target])[1:4])
    if not gain:
        print("no answers")
        return
    dropped = [mean(gain[:j] + gain[j + 1:]) for j in range(len(gain))] if len(gain) > 1 else []
    print("dates", len(gain), "mean repeat %.6f majority %.6f delta %+.6f" %
          (mean(acc), mean(acc) - mean(gain), mean(gain)))
    if dropped:
        print("delete-one delta %+.6f to %+.6f" % (min(dropped), max(dropped)))
    print("all-issued bounds %+.6f to %+.6f" % tuple(map(mean, zip(*bounds))))
    if label == "transfer":
        passed = (len(gain) >= 5 and stats(pooled)[1] >= 30 and mean(acc) >= .7
                  and mean(gain) >= .05 and min(dropped) > 0)
        print("promising transfer:", "YES" if passed else "NO")


def main(source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S19A file hash mismatch")
    original = {tag: run(source, tag) for tag in SOURCE}
    check = stats(pool(original))[:3]
    print("source before either screen | issued scored repeat", *check)
    if check != (148, 129, 98):
        raise RuntimeError("Original totals differ. Stop here.")
    test = {tag: run(source, tag) for tag in OTHER}
    show("transfer", test)
    show("alternate", {ALT.get(t, t): run(source, ALT[t]) if t in ALT else test[t]
                       for t in OTHER})
    show("thin", {t: list(thin(test[t])) for t in OTHER})
    print("All issued predictions agreed with a separate past-only reconstruction.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
