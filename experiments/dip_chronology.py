"""DP090-02. Public summaries only. No rematching or correction of caller labels."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from math import ceil
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
import dip_phase as prior

OFFSET = 1449.72
prior.PINS["links"] = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
NAMES = {"a": "sw090a", "b": "sw090b"}


def first(r):
    return float(r["TsTo"])


def end(r):
    return first(r) + float(r["Duration"])


def identity(r):
    text = r["IDN"].strip()
    if text.lower() in ("", "na", "nan", "none"):
        return None
    n = float(text)
    return n if np.isfinite(n) and n not in (0, 9999) else None


def pairs(calls_file, links_file, t):
    with prior.check(calls_file, "retag").open(encoding="utf-8-sig", newline="") as f:
        data = {i: r for i, r in enumerate(csv.DictReader(f), 2) if r["Tag"] in NAMES.values()}
    window = [i for i, r in data.items() if r["Tag"] == NAMES["b"] and t - 61 < end(r) <= t - 1]
    assert len(window) == 25 and all(data[i]["Focal"] == "0.0" for i in window)
    touches = defaultdict(list)
    with prior.check(links_file, "links").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] != "S19A" or {r["tag"], r["other_tag"]} != set(NAMES.values()):
                continue
            x, y = int(r["line"]), int(r["other_line"])
            assert data[x]["Tag"] == r["tag"] and data[y]["Tag"] == r["other_tag"]
            touches[x].append((y, r))
            touches[y].append((x, r))
    count, found, strict = Counter(), [], []
    for j in sorted(window, key=lambda i: (first(data[i]), i)):
        if not touches[j]:
            count["unlinked"] += 1
            continue
        i, link = touches[j][0]
        if len(touches[j]) != 1 or len(touches[i]) != 1 or link["part"] != "0" or link["click_twice"]:
            count["excluded_link"] += 1
            continue
        a, b = data[i], data[j]
        if a["Focal"] != "1.0":
            count["no_A_credit"] += 1
            continue
        found.append((a, b))
        u, v = identity(a), identity(b)
        if u is None or v is None:
            count["missing_ID"] += 1
        elif u == v:
            count["same_ID"] += 1
            strict.append((a, b))
        else:
            count["different_ID"] += 1
    print("IDN zero is unavailable. No caller check for those rows.")
    print("B records", len(window), "A credited", len(found), "matching known ID", len(strict))
    print("breakdown", sorted(count.items()))
    return found, strict


class Guard:
    def __init__(self, folder, table, key):
        with table.open(encoding="utf-8-sig") as f:
            rows = [r for r in csv.DictReader(f) if r["tag"] == "sw15_090" + key]
        center = 27687 + (OFFSET if key == "a" else 0)
        past = max((r for r in rows if int(r["to_s"]) < center), key=lambda r: int(r["to_s"]))
        future = min((r for r in rows if int(r["from_s"]) > center), key=lambda r: int(r["from_s"]))
        self.gap = int(past["to_s"]), int(future["from_s"])
        assert self.gap == ((28608, 29779) if key == "a" else (26886, 28329))
        axis = np.array([[float(r["forward_" + d]) for d in "xyz"] for r in (past, future)])
        u, v = axis / np.linalg.norm(axis, axis=1, keepdims=True)
        self.arc = np.arccos(u @ v)
        self.basis = np.array([u, (v - u * (u @ v)) / np.sin(self.arc)])
        record = loadmat(prior.check(folder / f"sw15_090{key}prh10.mat", key),
                         variable_names=["A", "fs", "p"])
        assert record["fs"].item() == 10
        self.z = record["p"].ravel().astype(float)
        self.acc = record["A"].astype(float)

    @lru_cache(None)
    def flag(self, sec):
        assert self.gap[0] < sec - 5 and sec < self.gap[1]
        delta = self.z[10 * sec] - self.z[10 * (sec - 5)]
        assert np.isfinite(delta)
        if delta >= 1:
            return "+"
        v = self.acc[(sec - 1) * 10:sec * 10]
        xy = (v / np.linalg.norm(v, axis=1, keepdims=True)) @ self.basis.T

        def upper(z):
            x, y = z.T
            theta = np.arctan2(y, x)
            peak = np.where((0 <= theta) & (theta <= self.arc), np.hypot(x, y),
                            np.maximum(x, x * np.cos(self.arc) + y * np.sin(self.arc)))
            return np.median(prior.angle(peak))

        bottom, top = -upper(-xy), upper(xy)
        assert -90 <= bottom <= top + 1e-10 and top <= 90
        return "+" if top <= -5 else "-" if bottom > -5 else "?"

    def before(self, time):
        return self.flag(ceil(time) - 1)


def summarize(r, guards, window):
    if not r:
        print(window, "none")
        return
    for name, when in (("first", first), ("early", lambda row: first(row) - 1),
                       ("late", lambda row: first(row) + 1), ("end", end)):
        status = ["".join(g.before(when(row)) for g, row in zip(guards, pair)) for pair in r]
        print(window, name, "first last", status[0], status[-1], "joint", sorted(Counter(status).items()))


def runs(t, guards, found, strict):
    print("at issue A B", guards[0].before(t + OFFSET), guards[1].before(t))
    for keep in ("+", "+?"):
        starts = []
        for g, delta in zip(guards, (OFFSET, 0)):
            start = None
            for s in range(ceil(t + delta) - 1, ceil(t + delta - 61) - 1, -1):
                if g.flag(s) not in keep:
                    break
                start = s - delta - t
            starts.append(start)
        print("run", keep, "A B relative to issue", *(f"{s:.2f}" if s is not None else "-"
                                                        for s in starts))
        supported = [s for s in starts if s is not None]
        if supported:
            counts = [sum(max(end(a) - OFFSET, end(b)) < t + min(supported) for a, b in group)
                      for group in (found, strict)]
            print("both ends before earlier run, all and matching ID", *counts)


def main(folder, retag, stays, links):
    if not __debug__:
        raise ValueError("Use assertions")
    _, b, _, calls, _ = prior.read(folder, retag, stays)
    t = prior.issue(b, calls)
    assert t == 27687
    found, strict = pairs(retag, links, t)
    guards = [Guard(folder, stays, tag) for tag in "ab"]
    print("A then B: + meets guard, - below guard, ? unresolved")
    summarize(found, guards, "credited")
    summarize(strict, guards, "same_ID")
    runs(t, guards, found, strict)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
