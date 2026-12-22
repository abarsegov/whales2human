"""Relative early share of vertical movement on #1156's paired calls."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from math import floor
from pathlib import Path
import runpy
from statistics import fmean

import numpy as np

PINS = {
    "early_travel.py": "39db0f47b5f08372aa099ad472bc92311a410f3fb8115cd104c332be5270e696",
    "paired_swing.py": "f94d699e579600cd42e593bc060cf3ea8466818a574f9b2bc390f61d2319bcf5",
    "inputs.sha256": "abfb251c4ff4c7c1f829f58b80ade22aa461e92de0a74318303d6a3f29e0c6a4",
    "recipient-pace.sha256": "2f1ea3183e6a29eb35749841dbe4b6a85c52c405e36ef77b83efd2d5da542713",
}
DAYS = ("14_119a", "15_078a", "15_090a", "15_091a")


class Sources:
    """Let the parent check the original bytes even when the CSV has been renamed."""
    def __init__(self, table, pressure):
        self.table, self.pressure = table, pressure

    def __truediv__(self, name):
        return self.table if name.endswith(".csv") else self.pressure/name


def cohort(args):
    for name, pin in PINS.items():
        if sha256((args.code/name).read_bytes()).hexdigest() != pin:
            raise ValueError(name)
    et = runpy.run_path(str(args.code/"early_travel.py"))
    src = Sources(args.table, args.pressure)
    tags = et["markers"](src)
    groups, lookup = [], {}
    for left, right, offset in et["PAIRS"]:
        links = et["match"](tags[left[3:]], tags[right[3:]], offset, left)
        if not links:
            continue
        x, y = et["pressure"](src, left), et["pressure"](src, right)
        groups.append((left, offset, links, x, y))
        for a, b in links:
            if a.role == "A":
                lookup[a.line, b.line] = (a, b, left, right, x, y, offset)
            else:
                lookup[b.line, a.line] = (b, a, right, left, y, x, -offset)
    assert len(lookup) == 158
    rows = list(et["cases"](groups))
    parts = [[r for r in rows if r["day"] == d] for d in DAYS]
    assert list(map(len, parts)) == [13, 4, 45, 29]
    losses = np.array([[fmean((r["target"]-r["base"]-m*r["cue"])**2
                              for r in g) for m in (0, .05)] for g in parts])
    print("parent", losses[:3].mean(axis=0), losses[-1])
    np.testing.assert_allclose(losses[:3].mean(axis=0), [.010470, .009927], atol=5.1e-7, rtol=0)
    np.testing.assert_allclose(losses[-1], [.00016327, .00014831], atol=5.1e-9, rtol=0)
    for r in rows:
        r["seven"] = False
    for rev in (0, 1):
        block = []
        for r in sorted((r for r in parts[-1] if r["rev"] == rev), key=lambda s: s["j"]):
            if block and r["j"]-block[-1]["j"] > 1200:
                block = []
            block.append(r)
            r["seven"] = rev == 0 and block[0]["j"] == 58664
    assert sum(r["seven"] for r in rows) == 7
    if args.keys:
        with args.keys.open("x", newline="") as f:
            out = csv.writer(f)
            out.writerow(["day", "a", "b", "seven"])
            for r in rows:
                out.writerow([r["day"], r["a"], r["b"], int(r["seven"])])
    return et, rows, lookup


def movement(p, end, stride):
    raw = p[end-80:end+1:stride]
    if len(raw) != 80//stride+1 or not np.isfinite(raw).all():
        raise ValueError("missing pressure window")
    d = np.abs(np.diff(raw))
    return (sum(d[:len(d)//2])+.1)/(sum(d)+.2)


def measure(et, r, lookup, stride=10, source=False, shift=0):
    a, b, left, right, x, y, lag = lookup[r["a"], r["b"]]
    assert a.role == "A" and b.role == "B"
    assert max(abs(a.start+lag-b.start), abs(a.end+lag-b.end)) <= .5
    # Check the nominal clock before any stress on pressure alignment.
    margin = min(floor(10*(a.end+1))/10+lag, floor(10*(b.end+1))/10)-max(a.end+lag, b.end)
    assert margin > 0

    def shares(name, p, end):
        t = end+shift*(name == "15_091a")
        i, j = floor(10*t), floor(10*(t+1))
        if i < 80 or j+80 >= len(p) or not np.isfinite(p[i-80:j+81]).all():
            return None
        return movement(p, i, stride), movement(p, j+80, stride)

    u, v = shares(left, x, a.end), shares(right, y, b.end)
    if u is None or v is None:
        return None
    ha, fa = u
    hb, fb = v
    if not shift and stride == 10:
        assert abs(fb-r["target"]) < 1e-12
    d = .05*et["cue"](a if source else b)
    ra = fa-(.5+.25*(ha-.5)+.10*(hb-.5))
    rb = fb-(.5+.25*(hb-.5)+.10*(ha-.5))
    e = (fb-fa)-.15*(hb-ha)
    gain_a, gain_b = ra**2-(ra-d)**2, rb**2-(rb-d)**2
    gain = e**2-(e-d)**2
    assert abs(gain-(gain_b-gain_a-d*d)) < 1e-12
    return np.array([e**2, (e-d)**2, (fb-fa)**2, (e+d)**2, gain_b, gain_a, gain])


def show(label, group, n, vec):
    print(label, group, n, *(f"{v:.10f}" for v in vec))


def run(args):
    et, rows, lookup = cohort(args)
    for label, options in (("main", {}), ("caller", {"source": True}), ("dense", {"stride": 1}),
                           ("minus", {"shift": -11.23}), ("plus", {"shift": 11.23})):
        groups = defaultdict(list)
        for r in rows:
            if "shift" in options and r["day"] != DAYS[-1]:
                continue
            m = measure(et, r, lookup, **options)
            if m is None:
                print("exclude", label, r["day"])
                continue
            groups[r["day"]].append(m)
            if r["day"] == DAYS[-1]:
                groups["seven" if r["seven"] else "rest"].append(m)
        for k, g in groups.items():
            show(label, k, len(g), np.mean(g, axis=0))
        if "shift" not in options:
            daily = [np.mean(groups[k], axis=0) for k in DAYS[:3]]
            show(label, "earlier", sum(len(groups[k]) for k in DAYS[:3]), np.mean(daily, axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("code", "table", "pressure"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--keys", type=Path, help="optional external path for local verification")
    run(parser.parse_args())
