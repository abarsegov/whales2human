"""Post-score independent slope and pairing calculation, no import of paired.py."""
from collections import defaultdict, Counter
from itertools import combinations
from math import fsum, isfinite, log
from pathlib import Path
from statistics import fmean
import sys

from reference import load, check, caller, on


def prepare(args):
    data = load(args)
    source, edges, _, flags = data
    train = check(data, False)
    linked = defaultdict(set)
    by_date = defaultdict(list)
    for row in source.values():
        name = row["Name"].strip()
        if name and name != "UNID":
            linked[name].add(row["day"])
    for d, n, x, y in train:
        by_date[d].append((x, y))
    # Equivalent within-date moments using all differences, without demeaning.
    moments = {}
    for d, xy in by_date.items():
        xx = fsum((x - a)**2 for (x, y), (a, b) in combinations(xy, 2))
        cross = fsum((x - a)*(y - b) for (x, y), (a, b) in combinations(xy, 2))
        moments[d] = xx / len(xy), cross / len(xy)

    def fit(d):
        omit = {d}
        while True:
            nxt = omit.union(*(v for v in linked.values() if v & omit))
            if nxt == omit:
                break
            omit = nxt
        dates = sorted(set(moments) - omit)
        slope = fsum(moments[u][1] for u in dates) / fsum(moments[u][0] for u in dates)
        xx, yy = zip(*(v for u in dates for v in by_date[u]))
        return fmean(xx), fmean(yy), slope

    deg = Counter(int(a[k]) for a in edges for k in ("line", "other_line"))
    pair = []
    for edge in edges:
        i, j = int(edge["line"]), int(edge["other_line"])
        if max(deg[i], deg[j]) > 1 or {i, j} & flags or int(edge["part"]):
            continue
        f, o = source[i], source[j]
        if o["role"] == 1:
            f, o = o, f
        target = caller(f, False)
        if not target or o["role"] != 0 or not on(o):
            continue
        if f["Tag"] == o["Tag"] or f["day"] != o["day"]:
            continue
        a = float(f["ICI1"])
        b = float(o["ICI1"] or "nan")
        if not isfinite(b) or b < .015:
            continue
        d, n, x, y = target
        same = n == int(float(o["nClicks"]))
        near = (abs(b - float(f["ICI2"])) <= .002 or
                abs(a - float(o["ICI2"] or "nan")) <= .002)
        pair.append((d, (f["Tag"], o["Tag"]), x, log(b), y, n, same, near, abs(a-b) > .002))
    result = []
    for d, cell, xf, xo, y, n, same, near, hard in pair:
        a, m, b = fit(d)
        values = [v[3] for v in pair if (v[0], v[1]) == (d, cell)]
        shuffled = fmean((y - m - b*(v - a))**2 for v in values)
        loss = ((y-m)**2, (y-m-b*(xf-a))**2, (y-m-b*(xo-a))**2, shuffled)
        result.append((d, loss, hard, n, same, near, cell, len(set(values)) > 1))
    return result


def calc(rows):
    by_date = defaultdict(list)
    for d, loss, *_ in rows:
        by_date[d].append(loss)
    daily = [tuple(map(fmean, zip(*v))) for v in by_date.values()]
    ref, f, o, shift = map(fmean, zip(*daily))
    return 1-f/ref, 1-o/ref, 1-shift/ref


def main(args):
    rows = prepare(args)
    prior = Path(__file__).with_name("paired.txt").read_text().splitlines()
    expected = next(line.split() for line in prior if line.startswith("all "))
    assert len(rows) == int(expected[1])
    for v, saved in zip(calc(rows), expected[3:6]):
        assert abs(v - float(saved)) <= 1e-6
    print("pair-difference reproduction", len(rows), *(f"{v:.7f}" for v in calc(rows)))
    dates = sorted({v[0] for v in rows})
    print("date cells movable rows date contribution to excess squared log loss")
    for date in dates:
        one = [r for r in rows if r[0] == date]
        cost = fmean(r[1][2] - r[1][1] for r in one) / len(dates)
        print(date, len({r[6] for r in one}), sum(r[7] for r in one), len(one), f"{cost:+.9f}")
    gaps = []
    for i in range(len(rows)):
        f, o, _ = calc(rows[:i] + rows[i+1:])
        gaps.append(f-o)
    j = gaps.index(min(gaps))
    print("single-deletion full gap range", f"{min(gaps):.7f} {max(gaps):.7f}",
          "at most .10", sum(u <= .10 for u in gaps), "of", len(gaps))
    print("minimizing deletion date, counts agree", rows[j][0], rows[j][4])
    restricted = [r for r in rows if 4 <= r[3] <= 10]
    print("4-10", len(restricted), "cross-view", f"{calc(restricted)[1]:.7f}")
    for flag in (False, True):
        sub = [r for r in rows if r[2] == flag]
        print("discrepancy", flag, "rows", len(sub), "equal counts",
              sum(r[4] for r in sub), "adjacent agreement", sum(r[5] for r in sub))
        if flag:
            vs = [calc(sub[:i] + sub[i+1:])[1] for i in range(len(sub))]
            print("deletion cross-view R2", f"{min(vs):.7f} {max(vs):.7f}",
                  "positive", sum(v > 0 for v in vs), "of", len(vs))


if __name__ == "__main__":
    main(sys.argv[1:])
