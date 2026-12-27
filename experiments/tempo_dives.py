"""TD-01. Two views of each tempo pair, with both local pressure trends."""
from collections import Counter, defaultdict
from math import isfinite, log1p
from pathlib import Path
import csv
import hashlib
import sys

import numpy as np
import tempo_reference as reference

KIND = "1+1+3"
TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CONTEXT = "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda"
LINKS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"


def read(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(table, ref):
    rows = dict(enumerate(read(table, TABLE), 2))
    context = ref / "experiments/galapagos-ocean/extensions/dominica/retag_context.csv"
    motion = {int(r["row"]): r for r in read(context, CONTEXT)}
    links = [r for r in read(ref / "tools/coda-pairs.csv", LINKS) if r["table"] == "S19A"]
    assert all(rows[i]["Tag"] == r["tag"] for i, r in motion.items())
    return rows, motion, links


def usable(ctx, i):
    return i in ctx and ctx[i]["motion"] == "ok" and ctx[i]["dual_credit"] == "0"


def parent(rows, ctx):
    clocks, sides, z = {}, {}, {}
    strata, records = defaultdict(list), defaultdict(list)
    for i, r in rows.items():
        if r["guy_coda_type"] != KIND:
            continue
        gaps = np.array([float(r[f"ICI{k}"] or 0) for k in range(1, 41)])
        gaps = gaps[gaps > 0]
        if len(gaps) < 2:
            continue
        clocks[i] = float(r["TsTo"]) + np.r_[0., gaps.cumsum()]
        sides[i] = r["Focal"][:1]
        strata[r["Tag"], sides[i], len(gaps)].append((i, np.log(gaps).mean()))
        records[r["Tag"], r["REC"], len(gaps)].append(i)
    for unit in strata.values():
        if len(unit) >= 5:
            total = sum(v for _, v in unit)
            for i, v in unit:
                z[i] = v - (total-v)/(len(unit)-1)
    pairs = []
    for record in records.values():
        group = [i for i in record if i in z]
        for b in group:
            starts = [i for i in group if clocks[i][0] < clocks[b][0] < clocks[i][-1]
                      and (sides[i] != sides[b] or sides[b] in ("", "?"))
                      and abs(clocks[i][:, None] - clocks[b]).min() > .003]
            if not starts:
                continue
            a = max(starts, key=lambda i: clocks[i][0])
            if np.ptp(clocks[b]-clocks[a]) < .002:
                continue
            if not any(i != a and i != b and sides[i] == sides[a] and
                       abs(clocks[i][0]-clocks[a][0]) < 60 for i in group):
                continue
            w, o = (a, b) if sides[a] == "1" else (b, a)
            if usable(ctx, w):
                pairs.append((w, o))
    assert len(pairs) == len(set(pairs)) == 251
    assert set(pairs) == reference.select(rows, ctx)
    dates = {rows[w]["Tag"][:-1] for w, _ in pairs}
    assert len(dates) == 10
    x = np.asarray([[1, z[o], float(ctx[w]["vertical_ms"]),
                     log1p(max(0., float(ctx[w]["depth_m"])))] for w, o in pairs])
    y = np.asarray([z[w] for w, _ in pairs])
    slopes = [np.linalg.lstsq(x[:, :j], y, rcond=None)[0][1] for j in (2, 4)]
    assert [round(v, 3) for v in slopes] == [.454, .407]
    known = [(w, o) for w, o in pairs if sides[w] and sides[o]]
    assert len(known) == 240
    certain = [(w, o) for w, o in known if rows[w]["Focal"] == "1.0" and rows[o]["Focal"] == "0.0"]
    print("parent pairs dates nonblank 1/0 and slopes", len(pairs), len(dates),
          len(known), len(certain), *(f"{v:.6f}" for v in slopes))
    return certain, clocks


def paths(rows, links, reverse):
    # Directional record adjacency within each specific pair of tags.
    edges = defaultdict(list)
    for edge in links:
        l, r = int(edge["line"]), int(edge["other_line"])
        assert rows[l]["Tag"] == edge["tag"] and rows[r]["Tag"] == edge["other_tag"]
        edges[l, rows[r]["Tag"]].append((r, edge))
        edges[r, rows[l]["Tag"]].append((l, edge))
    clean = defaultdict(dict)
    for (i, other), branch in edges.items():
        if len(branch) != 1:
            continue
        j, edge = branch[0]
        if len(edges[j, rows[i]["Tag"]]) != 1 or edge["part"] != "0" or edge["click_twice"]:
            continue
        src, dst = (j, i) if reverse else (i, j)
        clean[src][dst] = edge["usual_rule"] == "1"
    return clean


def distinct(w, v):
    ids = [float(r["IDN"] or "nan") for r in (w, v)]
    names = [r["Name"].strip().casefold() for r in (w, v)]
    return (all(isfinite(i) and i > 0 and i != 9999 for i in ids) and ids[0] != ids[1]
            and all(n not in ("", "na", "nan", "unknown", "0") for n in names)
            and names[0] != names[1])


def overlap(a, b):
    return len(a) == len(b) == 5 and max(a[0], b[0]) < min(a[-1], b[-1])


def conditions(x, y):
    p, q = sorted((float(x["vertical_ms"]), float(y["vertical_ms"])))
    a, b = sorted((float(x["depth_m"]), float(y["depth_m"])))
    assert all(map(isfinite, (p, q, a, b)))
    return p <= -.5 and q >= .5, p < 0 < q, a < 10 <= b


def tally(rows, ctx, links, pairs, clocks, reverse):
    clean = paths(rows, links, reverse)
    if reverse:
        via = defaultdict(dict)
        for v in rows:
            if rows[v]["Focal"] == "1.0" and usable(ctx, v):
                for o in clean.get(v, {}):
                    via[o][v] = clean[v][o]
    counts = Counter()
    found = {s: set() for s in ("credit", "strict", "usual")}
    for w, o in pairs:
        if clean.get(o):
            counts["link"] += 1
        credited = {v: common for v, common in clean.get(o, {}).items()
                    if rows[v]["Focal"] == "1.0"}
        if credited:
            counts["focal"] += 1
        usable_views = (via[o] if reverse else
                        {v: e for v, e in credited.items() if usable(ctx, v)})
        if usable_views:
            counts["motion"] += 1
        if len(usable_views) != 1:
            counts["ambiguous" if usable_views else "no_qualified"] += 1
            continue
        v, standard = next(iter(usable_views.items()))
        if not distinct(rows[w], rows[v]):
            counts["identity_unresolved"] += 1
            continue
        assert rows[w]["Tag"][:-1] == rows[v]["Tag"][:-1]
        key = tuple(sorted((w, v)))
        found["credit"].add(key)
        counts["credit"] += 1
        copied = [(j, typical) for j, typical in clean.get(w, {}).items()
                  if rows[j]["Tag"] == rows[v]["Tag"] and rows[j]["Focal"] == "0.0"]
        if not copied:
            continue
        assert len(copied) == 1
        j, companion = copied[0]
        counts["reverse"] += 1
        if (j not in clocks or v not in clocks or
                not overlap(clocks[j], clocks[v]) or not overlap(clocks[w], clocks[o])):
            continue
        found["strict"].add(key)
        counts["strict"] += 1
        if standard and companion:
            counts["usual"] += 1
            found["usual"].add(key)
    return counts, found


def summary(group, rows, ctx):
    lines = {i for pair in group for i in pair}
    days = {rows[i]["Tag"][:-1] for i in lines}
    animals = defaultdict(set)
    for i in lines:
        animals[float(rows[i]["IDN"])].add(rows[i]["Tag"][:-1])
    return (len(group), len(lines), len(days), len(animals),
            sum(len(dates) > 1 for dates in animals.values()))


def synthetic():
    reference._selfcheck()
    demo = {1: {"Tag": "X"}, 2: {"Tag": "Y"}, 3: {"Tag": "Y"}}
    e = dict(line="1", other_line="2", tag="X", other_tag="Y", part="0",
             click_twice="", usual_rule="1")
    assert paths(demo, [e], False)[1] == {2: True}
    for other in ([e, dict(e, other_line="3")], [dict(e, part="1")], [dict(e, click_twice="1")]):
        assert not paths(demo, other, False)
    assert overlap(range(5), range(3, 8)) and not overlap(range(5), range(4, 9))
    assert conditions(dict(vertical_ms=".5", depth_m="9.9"),
                      dict(vertical_ms="-.5", depth_m="10")) == (True, True, True)
    assert conditions(dict(vertical_ms="-.49", depth_m="10"),
                      dict(vertical_ms=".5", depth_m="10")) == (False, True, False)


def main(table, ref):
    if not __debug__:
        raise ValueError("Enable assertions")
    synthetic()
    rows, ctx, links = load(table, ref)
    pairs, clocks = parent(rows, ctx)
    result = tally(rows, ctx, links, pairs, clocks, False)
    assert result == tally(rows, ctx, links, pairs, clocks, True)
    counts, groups = result
    print("retained source rows before collapsing", sorted(counts.items()))
    print("physical candidates, focal marks, dates, labeled wearers, wearers on multiple dates")
    for label, group in groups.items():
        print(label, *summary(group, rows, ctx))
        for k, condition in enumerate(("opposed", "sign", "depth")):
            keep = {p for p in group if conditions(ctx[p[0]], ctx[p[1]])[k]}
            print(label, condition, *summary(keep, rows, ctx))
            if label == "strict" and k == 0:
                n, _, days, *_ = summary(keep, rows, ctx)
                print("minimum screen", "met" if n >= 20 and days >= 5 else "not met")
    print("Decimal selection, reverse lookup and synthetic checks passed.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
