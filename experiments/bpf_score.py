"""BPF-03/04. Score a sealed forecast and its linked outcomes, no training."""
from collections import defaultdict
import csv
from datetime import datetime
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_verify import date_means

EXPECTED = "3db78e56b5cc3e61b93f54a64b977e146c4eef4c37d3fa15e0f98aa8690dc9b9"


def mean(seq):
    xs = list(seq)
    assert xs
    return sum(xs, Q()) / len(xs)


def columns(rows):
    return tuple(map(mean, zip(*rows)))


def date(name):
    return name.split(".")[1][:8]


def blocks():
    with (ROOT / "dia-gate.csv").open(newline="") as fp:
        days = sorted({date(r[0]) for r in csv.reader(fp) if r[0].startswith("AMAR705.")})
    assert len(days) == 12
    result = {}
    last, i = None, 0
    for day in days:
        d = datetime.strptime(day, "%Y%m%d")
        if last is None or (d-last).days > 1:
            i += 1
        result[day] = i
        last = d
    return result


def rates(row, field="predicted"):
    return tuple(map(Q, row[field]))


def losses(rows, target="y", field="predicted"):
    cases = [(date(r["key"][0]), Q(r[target]), *rates(r, field)) for r in rows]
    checked = date_means(cases)
    days = defaultdict(list)
    for d, y, *p in cases:
        assert len(p) == 4
        days[d].append(tuple((v-y)*(v-y) for v in p))
    actual = {d: columns(v) for d, v in sorted(days.items())}
    assert checked == actual and sum(map(len, days.values())) == len(rows)
    return actual


def nums(values):
    return " ".join(f"{float(v):.9f}" for v in values)


def display(name, rows, target="y", field="predicted", by_block=False):
    daily = losses(rows, target, field)
    if not daily:
        print(name, "unavailable")
        return {}
    groups = defaultdict(list)
    codes = blocks()
    for d, values in daily.items():
        groups[codes[d]].append(values)
    f, p, h, m = columns([columns(g) for g in groups.values()] if by_block else daily.values())
    pct = f"{float(100*(p-f)/p):.5f}" if p else "undefined"
    print(name, len(rows), len(daily), len(groups), nums([f, p, h, m, p-f]), pct, nums([m-f, h-f]))
    return daily


def primary(rows):
    daily = display("primary", rows)
    print("date n P-F")
    for d, (f, p, h, m) in daily.items():
        print(d, sum(date(r["key"][0]) == d for r in rows), nums([p-f]))
    diffs = [p-f for f, p, h, m in daily.values()]
    leave = [mean(diffs[:i]+diffs[i+1:]) for i in range(len(diffs))]
    print("Dates positive tied negative", sum(v > 0 for v in diffs),
          diffs.count(0), sum(v < 0 for v in diffs))
    print("Leave-one-date P-F range", nums([min(leave), max(leave)]))
    estimates = np.array(list(daily.values()), dtype=float)
    rng = np.random.default_rng(178955)
    ix = rng.integers(len(daily), size=(20000, len(daily)))
    boot = estimates[ix].mean(axis=1)
    assert np.all(boot[:, 1] > 0)
    gain = boot[:, 1] - boot[:, 0]
    print("Paired date 95 pct interval P-F", nums(np.percentile(gain, [2.5, 97.5])))
    print("Paired date 95 pct interval percent", nums(np.percentile(100*gain/boot[:, 1], [2.5, 97.5])))


def wrong(rows):
    days = defaultdict(lambda: defaultdict(list))
    for r in rows:
        name = r["key"][0]
        f, p, _, _ = rates(r)
        days[date(name)][name].append((p-Q(r["y"]), f-p))
    totals, count = [], 0
    print("Date recipients files F P wrong wrong-F")
    for d, files in sorted(days.items()):
        if len(files) < 2:
            continue
        result = []
        for name, cases in files.items():
            for e, increment in cases:
                other = mean(mean((e+z)**2 for _, z in donor)
                             for donor_name, donor in files.items() if donor_name != name)
                result.append(((e+increment)**2, e**2, other))
        f, p, w = columns(result)
        print(d, len(result), len(files), nums([f, p, w, w-f]))
        totals.append((f, p, w))
        count += len(result)
    if totals:
        f, p, w = columns(totals)
        print("Comparable rows and dates", count, len(totals), "F P wrong wrong-F", nums([f, p, w, w-f]))
        print("Dates F beats wrong", sum(x[0] < x[2] for x in totals))
    else:
        print("No date with two scored files")


def challenge(rows):
    display("same-single", [r for r in rows if r["single"]])
    display("80-percent", [r for r in rows if r["strong"]])
    display("omit-May-03", [r for r in rows if date(r["key"][0]) != "20200503"])
    display("equal-blocks", rows, by_block=True)
    both = [r for r in rows if r["conventional"] is not None]
    display("common-label-prefix", both)
    display("common-label-conventional", both, target="conventional")
    print("Historic overlap", sum(r["historic"] for r in rows), "of 254")
    matched = [r for r in rows if r["offline"] is not None]
    display("common-predictors-prefix", matched)
    display("common-predictors-offline", matched, field="offline")
    wrong(rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode, path = sys.argv[1:]
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED
    sample = json.loads(raw)
    assert len(sample) == len({tuple(r["key"]) for r in sample}) == 232
    print("Outcome SHA256", EXPECTED)
    print("Subset n dates blocks F P H M P-F percent M-F H-F")
    {"primary": primary, "challenge": challenge}[mode](sample)
