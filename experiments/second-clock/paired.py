"""Compare first intervals measured by different tags with an identical target."""
from collections import Counter, defaultdict
from math import exp, fsum, isfinite, log
from statistics import fmean
import sys

from reference import load, check, caller, moments, on


def blocks(records):
    links = defaultdict(set)
    dates = {r["day"] for r in records.values()}
    for r in records.values():
        name = r["Name"].strip()
        if name and name != "UNID":
            links[name].add(r["day"])
    out = {d: d for d in dates}
    for group in links.values():
        old = {out[d] for d in group}
        out = {d: min(old) if k in old else k for d, k in out.items()}
    return out


def paired(data):
    records, edges, _, bad = data
    degree = Counter(int(r[k]) for r in edges for k in ("line", "other_line"))
    counts = Counter()
    kept = []
    for r in edges:
        i, j = int(r["line"]), int(r["other_line"])
        if degree[i] != 1 or degree[j] != 1 or int(r["part"]):
            counts["compound"] += 1
            continue
        a, b = records[i], records[j]
        if {a["role"], b["role"]} != {0, 1}:
            counts["roles"] += 1
            continue
        if a["Tag"] == b["Tag"] or a["day"] != b["day"]:
            counts["tag_or_date"] += 1
            continue
        if i in bad or j in bad or not on(a) or not on(b):
            counts["flag_or_off"] += 1
            continue
        f, o = (a, b) if a["role"] else (b, a)
        rec = caller(f, False)
        gap = float(o["ICI1"] or "nan")
        if rec is None or not isfinite(gap) or gap < .015:
            counts["timing"] += 1
            continue
        d, n, xf, y = rec
        different = abs(gap - float(f["ICI1"])) > .002
        kept.append((d, f["Tag"], o["Tag"], n, xf, log(gap), y, int(r["usual_rule"]), different))
    print("first exclusions", sorted(counts.items()))
    assert sum(counts.values()) + len(kept) == len(edges)
    return kept


def score(items):
    daily = defaultdict(list)
    for d, _, _, _, _, err in items:
        daily[d].append(err)
    avg = [list(map(fmean, zip(*v))) for v in daily.values()]
    b, f, o, decoy, seconds0, seconds1, seconds2, near = map(fmean, zip(*avg))
    return 1 - f/b, 1 - o/b, 1 - decoy/b, seconds0, seconds1, seconds2, near


def display(name, rows):
    if not rows:
        print(name, "no rows")
        return
    print(name, len(rows), len({r[0] for r in rows}), *(f"{x:.6f}" for x in score(rows)))


def main(args):
    data = load(args)
    train = check(data, False)
    group = blocks(data[0])
    cases = paired(data)
    if not cases:
        print("inconclusive, no links")
        return
    held = sorted({v[0] for v in cases})
    fits = {}
    for d in held:
        rows = [v for v in train if group[v[0]] != group[d]]
        slope, _ = moments(rows, False)
        fits[d] = (fmean(r[2] for r in rows), fmean(r[3] for r in rows), slope)
        print("held", d, "block", group[d], "train calls", len(rows), "train dates",
              len({r[0] for r in rows}), "slope", f"{slope:.6f}")
    cells = defaultdict(list)
    for d, f, o, n, xf, xo, y, usual, diff in cases:
        cells[d, f, o].append(xo)
    results = []
    for d, f, o, n, xf, xo, y, usual, diff in cases:
        xbar, b, slope = fits[d]
        pf = b + slope * (xf - xbar)
        po = b + slope * (xo - xbar)
        donor = cells[d, f, o]
        loss = fmean((y - (b + slope * (x - xbar)))**2 for x in donor)
        center = fmean(donor)
        other = (y - b - slope*(center - xbar))**2 + slope**2 * fmean((x-center)**2 for x in donor)
        assert abs(loss - other) < 1e-10
        sec = [abs(exp(y) - exp(v)) for v in (b, pf, po)]
        errors = ((y-b)**2, (y-pf)**2, (y-po)**2, loss, *sec, int(sec[2] <= .1))
        results.append((d, group[d], usual, diff, n, errors))
    groups = len({r[1] for r in results})
    print("held blocks", groups, "outside 4-10", sum(not 4 <= r[4] <= 10 for r in results),
          "within 2 ms", sum(not r[3] for r in results), "of", len(results))
    print("sample n dates | R2 F O shuffled-O | MAE s constant F O | O within .100s")
    display("all", results)
    for d in held:
        display(d, [r for r in results if r[0] == d])
    display("usual_rule=0", [r for r in results if not r[2]])
    display("gap discrepancy >2ms", [r for r in results if r[3]])
    omission = []
    for d in held:
        other = [r for r in results if r[0] != d]
        if other:
            omission.append(score(other)[1])
            display("omit-" + d, other)
    rf, ro, rr, *_ = score(results)
    supported = len(results) >= 20 and len(held) >= 3 and groups >= 2
    passed = (supported and ro >= .20 and rf - ro <= .10 and min(omission) > 0
              and ro - rr >= .10)
    print("expected shuffle verified", len(cells), "cells")
    print("support", supported, "transfer thresholds", passed)


if __name__ == "__main__":
    main(sys.argv[1:])
