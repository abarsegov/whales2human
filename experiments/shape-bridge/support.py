"""FL238. Count openings for an intervening call. No shape outcomes."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from io import StringIO
from itertools import pairwise
from math import floor, isfinite
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oracle import enumerate_links

TABLES = [
    ("e53c56648399f475e24362a5442157bb6596e90f",
     "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"),
    ("ba595c1890613f6619598b8293ba375d1e04f14f",
     "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2"),
    ("7138223b62b4a8869ad4e5764afc3c8036bdc17a",
     "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")]
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
KINDS = ("5R1", "five", "loose")


def table(b, key):
    assert sha256(b).hexdigest() == key
    return list(csv.DictReader(StringIO(b.decode("utf-8-sig"), newline="")))


def load(path):
    raw = dict(enumerate(table(Path(path).read_bytes(), PIN), 2))
    assert len(raw) == 3933
    copies, shared, broken = [table(subprocess.check_output(
        ["git", "cat-file", "blob", oid]), key) for oid, key in TABLES]
    blocked = {int(r["line"]) for r in broken}
    overlap = {int(r[k]) for r in shared if r["table"] == "S19A"
               for k in ("line", "other_line")}
    # Merge copy classes before counting repeated views.
    comp = {i: {i} for i in raw}
    for link in copies:
        if link["table"] != "S19A":
            continue
        i, j = int(link["line"]), int(link["other_line"])
        assert (raw[i]["Tag"], raw[j]["Tag"]) == (link["tag"], link["other_tag"])
        if focal(raw[i]) and focal(raw[j]):
            blocked.update([i, j])
        merged = comp[i] | comp[j]
        for x in merged:
            comp[x] = merged
    for i, group in comp.items():
        if sum(raw[j]["Tag"] == raw[i]["Tag"] for j in group) > 1:
            blocked.add(i)
    return raw, blocked, overlap


def focal(r):
    return float(r["Focal"] or -1) == 1 and int(r["Whale"]) == 1


def form(r):
    return float(r["nClicks"]) == 5 and r["guy_coda_type"] == "5R1"


def end(r):
    if float(r["nClicks"]) != 5:
        return
    gaps = [float(r[f"ICI{i}"] or "nan") for i in range(1, 41)]
    if not all(isfinite(v) and v >= .015 for v in gaps[:4]) or any(v > 0 for v in gaps[4:]):
        return
    stop = float(r["TsTo"])+sum(gaps[:4])
    if r["Tag"] != "sw106a" or stop < 30625:
        return stop


def layout(raw):
    marks, groups = defaultdict(Counter), defaultdict(list)
    dates = set()
    for i, r in raw.items():
        day = datetime.strptime(r["Date"].replace("מרץ", "03").replace("מאי", "05"),
                                "%d-%m-%Y").date().isoformat()
        dates.add(day)
        tag = r["Tag"]
        if tag in ("sw133b", ""):
            continue
        if focal(r) and form(r):
            marks[day][tag] += 1
        if r["REC"].strip() and r["Bout"].strip():
            groups[day, tag, r["REC"], r["Bout"]].append(i)
    assert len(dates) == 14
    choice = {d: min(m, key=lambda t: (-m[t], t)) for d, m in marks.items()}
    return sorted(dates), groups, choice


def joins(raw, ids, bad, local):
    w, others = [], []
    for i in ids:
        r = raw[i]
        t = float(r["TsTo"])
        assert isfinite(t)
        z = None if i in bad else end(r)
        if focal(r):
            w.append((i, t, z if form(r) else None))
        elif int(r["Whale"]) > 1:
            if form(r):
                others.append((i, t, None, "loose"))
            if float(r["Focal"] or -1) == 0 and z is not None:
                others.append((i, t, z, "five"))
                if form(r):
                    others.append((i, t, z, "5R1"))
    out = Counter()
    if len(w) < 2:
        return out
    w.sort(key=lambda v: (v[1], v[0]))
    block = lambda t: floor((t-w[0][1])/60)
    starts = Counter(t for _, t, _ in w)
    slots = Counter(block(t) for _, t, z in w if z is not None)
    edges, found = set(), {k: set() for k in KINDS}
    for (i, ti, zi), (j, tj, zj) in pairwise(w):
        if zi is None or zj is None or starts[ti] != 1 or starts[tj] != 1:
            continue
        if zi >= tj or tj-ti > 30:
            continue
        if local and (block(ti) != block(tj) or slots[block(ti)] < 3):
            continue
        edges.add((i, j))
        for _, u, v, typ in others:
            if ti < u < tj and (typ == "loose" or (zi < u and v < tj)):
                found[typ].add((i, j))
    assert found == enumerate_links(w, others, edges)
    assert found["5R1"] <= found["five"] and found["5R1"] <= found["loose"]
    out["PT"] = len(edges)
    out.update({k: len(v) for k, v in found.items()})
    return out


def summarize(counts):
    return (sum(counts), sum(v > 0 for v in counts), sum(v >= 2 for v in counts),
            sum(v for v in counts if v >= 2))


def main(path):
    raw, blocked, shared = load(path)
    days, groups, choice = layout(raw)
    print("columns total dates dates_with_two edges_on_those_dates")
    print("date order", *days)
    for name, bad, local in [("parent", blocked | shared, True),
                             ("restore", blocked, True), ("no_block", blocked | shared, False)]:
        views = defaultdict(Counter)
        for (day, tag, _, _), ids in groups.items():
            views[day, tag].update(joins(raw, ids, bad, local))
        for k in ("PT", *KINDS):
            selected = [views[d, choice.get(d)][k] for d in days]
            oracle = [max((ct[k] for (dt, _), ct in views.items() if dt == d), default=0)
                      for d in days]
            check = summarize(selected)
            if k == "PT" and local:
                assert check[2:] == ((8, 93) if name == "parent" else (9, 112)), check
            print(name, k, "chosen", *check, "best", *summarize(oracle))
            if k in ("5R1", "loose") or k == "PT" and name == "parent":
                print("date", name, k, "chosen", *selected, "best", *oracle)
            if k == "5R1" and name == "parent":
                passed = check[2] >= 6 and check[3] >= 24
    print("next", "freeze_score" if passed else "stop_before_shape")


if __name__ == "__main__":
    main(sys.argv[1])
