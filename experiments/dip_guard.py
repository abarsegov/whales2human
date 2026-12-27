"""DP090-03. Separate the components of the guard. IDN zero is uninformative."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from functools import lru_cache
from io import StringIO
from math import ceil
from pathlib import Path
import sys

import numpy as np
import dip_chronology as chron


def records(path, key):
    with chron.prior.check(path, key).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def rejoin(retag, links):
    data = records(retag, "retag")
    for name, source in (("full", data), ("A+B", [r for r in data if r["Tag"] in ("sw090a", "sw090b")])):
        counts = Counter((r["Focal"] or "blank", "zero" if float(r["IDN"]) == 0 else "nonzero")
                         for r in source)
        print(name, "IDN by Focal", sorted(counts.items()))
    print("A nonzero vs B zero is uninformative. No IDN check of caller possible.")
    edges = [r for r in records(links, "links") if r["table"] == "S19A"
             and sorted([r["tag"], r["other_tag"]]) == ["sw090a", "sw090b"]]
    degrees = Counter(r[key] for r in edges for key in ("line", "other_line"))
    matched = []
    for edge in edges:
        x, y = edge["line"], edge["other_line"]
        if max(degrees[x], degrees[y]) != 1 or edge["part"] != "0" or edge["click_twice"]:
            continue
        a, b = sorted((data[int(x) - 2], data[int(y) - 2]), key=lambda r: r["Tag"])
        assert [a["Tag"], b["Tag"]] == ["sw090a", "sw090b"]
        if (a["Focal"], b["Focal"]) != ("1.0", "0.0"):
            continue
        if 27687 - 61 < float(b["TsTo"]) + float(b["Duration"]) <= 27687 - 1:
            assert float(a["IDN"]) != 0 and float(b["IDN"]) == 0
            matched.append(((a, b), edge["usual_rule"] == "1"))
    matched.sort(key=lambda e: float(e[0][1]["TsTo"]))
    with redirect_stdout(StringIO()):
        old, _ = chron.pairs(retag, links, 27687)
    assert [pair for pair, _ in matched] == old
    return old, [pair for pair, usual in matched if usual]


def together(segments):
    return "-" if "-" in segments else "?" if "?" in segments else "+"


@lru_cache(None)
def check(g, s):
    p = "+" if g.z[10 * s] - g.z[10 * s - 50] >= 1 else "-"
    samples = g.acc[10 * s - 10:10 * s]
    samples = samples / np.linalg.norm(samples, axis=1)[:, None]
    # The angular distance to the closest grid vector bounds any missed elevation.
    theta = np.linspace(0, g.arc, 4097)
    axes = np.outer(np.cos(theta), g.basis[0]) + np.outer(np.sin(theta), g.basis[1])
    elevations = np.degrees(np.arcsin(np.clip(samples @ axes.T, -1., 1.)))
    error = np.degrees(g.arc / 8192) + 1e-9
    high = np.median(elevations.max(axis=1))
    low = np.median(elevations.min(axis=1))
    if high + error <= -5:
        tilt = "+"
    elif low - error > -5:
        tilt = "-"
    else:
        assert high > -5 and low <= -5, "refine grid to classify"
        tilt = "?"
    union = "+" if p == "+" else tilt
    assert union == g.flag(s)
    return p + tilt + union


def flags(g, row, shift):
    s = ceil(float(row["TsTo"]) + shift) - 1
    blocks = [check(g, j) for j in (s - 2, s - 1, s)]
    return ["".join(col) for col in zip(*blocks)]


def display(label, pairs, guards):
    print(label, "n", len(pairs))
    if not pairs:
        return
    for tag, g in enumerate(guards):
        name = "AB"[tag]
        group = [flags(g, pair[tag], 0) for pair in pairs]
        for k, test in enumerate(("pressure", "tilt", "union")):
            one = Counter(row[k][-1] for row in group)
            three = Counter(together(row[k]) for row in group)
            print(name, test, "one", sorted(one.items()), "three", sorted(three.items()))
        for shift in (0, -1, 1):
            series = flags(g, pairs[0][tag], shift)
            print(name, "first", shift, *series, "sustained", together(series[2]))


def main(folder, retag, stays, links):
    if not __debug__:
        raise ValueError("Use assertions")
    pairs, usual = rejoin(retag, links)
    guards = [chron.Guard(folder, chron.prior.check(stays, "stays"), tag) for tag in "ab"]
    print("First-pair strings: pressure tilt union, each in order s-2 through s")
    display("credited", pairs, guards)
    display("usual_rule", usual, guards)
    print("Grid vs analytic union agrees for", check.cache_info().currsize, "tag-seconds")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
