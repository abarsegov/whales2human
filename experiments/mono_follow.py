"""MF-01. python -I mono_follow.py DATA S82R S19A OVERLAPS MO_DIR"""
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path
import re
import sys

import numpy as np
from openpyxl import load_workbook

MS = 20000
S = 1000*MS
EARLY = set("sw106 sw114 sw119 sw061 sw078 sw085 sw090".split())
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def stamp(v):
    return 2*round(float(v)*10000000)


def records(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def setup(data, retag):
    lookup = [(float(r["TsTo"]), r["REC"][6:9])
              for r in records(data/"S01"/"sperm-whale-dialogues.csv", S01)
              if r["REC"].startswith("sw061b")]
    sections, train = defaultdict(list), defaultdict(list)
    for line, r in enumerate(records(retag, S19), 2):
        rec, start = r["REC"], float(r["TsTo"])
        if rec == "sw061b00":
            code, = {k for t, k in lookup if abs(start-t) <= .0001}
            rec += "-"+code
        gaps = [float(r.get(f"ICI{i}") or 0) for i in range(1, int(r["nClicks"]))]
        good = min(gaps, default=0) > 0 and abs(sum(gaps)-float(r["Duration"])) <= .0005
        ticks = list(map(stamp, gaps))
        times = list(accumulate(ticks, initial=stamp(start)))
        sections[rec].append((times, int(r["Whale"]), line, good))
        if good and rec[:5] in EARLY:
            for j in range(2, len(ticks)):
                train[j].append((rec[:5], ticks[j], ticks[:j]))
    bank = {}
    for j, rows in train.items():
        day, answer, prefix = zip(*rows)
        bank[j] = np.array(day), np.array(answer), np.log(np.asarray(prefix))
    return sections, bank


def predict(bank, day, a, b):
    past = np.diff(b)
    base = past[-1]
    if len(past) in bank:
        dates, ans, x = bank[len(past)]
        distance = np.square(x-np.log(past)).sum(axis=1)
        ix = np.flatnonzero(dates != day)
        near = ix[np.argsort(distance[ix], kind="stable")[:21]]
        if len(near):
            base = int(np.median(ans[near]))
    def move(gap):
        return 5*int(base) + max(-50*MS, min(50*MS, int(gap-base)))
    return (5*int(base), move(a[-2]-a[-3]), move(a[-1]-a[-2]), 5*int(past[-1]))


def issue(bank, day, label, a, b, third, count, verify=False):
    for j in range(2, len(b)):
        t = b[j]
        if t >= third:
            count["third"] += len(b)-j
            break
        k = bisect_right(a, t-50*MS)
        if k < 3 or a[k-1] <= b[0] or a[k-1] < t-350*MS:
            count["no cue"] += 1
            continue
        p = predict(bank, day, a[:k], b[:j+1])
        if verify:
            # Reconstruct from streams in which the later clicks are hidden.
            aa = [v for v in a if v+50*MS <= t]
            bb = [v for v in b if v <= t]
            assert p == predict(bank, day, aa, bb)
        count["issued"] += 1
        if j+1 == len(b):
            count["B ends"] += 1
            continue
        active = a[-1] > t
        count["scored" if active else "A ended"] += 1
        error = np.abs(np.array(p)-5*(b[j+1]-t))/(5*MS)
        yield dict(day=day, pair=label, active=active, error=error, j=j, k=k)


def aggregate(rows):
    pairs = defaultdict(list)
    for r in rows:
        pairs[r["day"], r["pair"]].append(r["error"])
    days = defaultdict(list)
    for (day, key), costs in pairs.items():
        days[day].append(np.mean(costs, axis=0))
    return len(pairs), {d: np.mean(c, axis=0) for d, c in days.items()}


def fmt(q):
    return " ".join("%.3f" % x for x in q)


def scores(label, rows, detail=False):
    n, days = aggregate(rows)
    if not n:
        print(label, "no gaps")
        return 0, 0, None
    means = np.array(list(days.values()))
    m = means.mean(axis=0)
    print(label, len(rows), n, len(days), fmt(m), "gain", fmt(m[:2]-m[2]))
    if detail:
        for day, e in sorted(days.items()):
            print(day, fmt(e), "gain", fmt(e[:2]-e[2]))
        if len(days) > 1:
            diff = means[:, :2] - means[:, 2:3]
            left = (diff.sum(axis=0)-diff)/(len(days)-1)
            print("drop a date: gain ranges", fmt(left.min(axis=0)), "to", fmt(left.max(axis=0)))
        if n >= 50 and len(days) >= 5:
            for gains in diff.T:
                ties_up = sum(np.dot(signs, gains) >= sum(gains)-1e-10
                              for signs in product((-1, 1), repeat=len(days)))
                print("date tail", ties_up/(2**len(days)))
    return n, len(days), m


def benchmark(sections, bank):
    events, counters = [], Counter()
    for name, raw in sections.items():
        seq = sorted(raw, key=lambda row: row[0][0])
        freq = Counter(r[0][0] for r in seq)
        for i, (b, role, line, valid) in enumerate(seq):
            if not i:
                continue
            a, previous, first, ok = seq[i-1]
            if (not (valid and ok and a[0] < b[0] < a[-1]) or previous == role
                    or freq[a[0]] > 1 or freq[b[0]] > 1):
                continue
            third = seq[i+1][0][0] if i+1 < len(seq) else np.inf
            events.extend(issue(bank, name[:5], (first, line), a, b, third, counters))
    print("gaps pairs dates, errors B/older/latest/last-B ms then gains vs B/older")
    print("S19A", dict(counters))
    for early, expected, errors in [(True, (595, 357, 7), "27.273 29.876 27.552"),
                                    (False, (189, 104, 7), "27.614 28.307 27.517")]:
        rows = [e for e in events if e["active"] and (e["day"] in EARLY) == early]
        n, d, m = scores("early" if early else "later", rows)
        assert (len(rows), n, d) == expected and fmt(m[:3]) == errors

def transfer(data, book, overlap, mo_dir, bank):
    assert sha256((mo_dir/"mono_order.py").read_bytes()).hexdigest() == (
        "84e03d084961d5cf583f48716d49ef92047d8972042cbab552d2d4eb98c3f7c5")
    sys.path.insert(0, str(mo_dir))
    import mono_order as mo
    wav, clips, good, perfect, unique, _, _ = mo.details(data, book)
    edges, cc = mo.shared(wav, clips, overlap)
    with (data/"S01"/"DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        ids = {i: r["IDN"].strip() for i, r in enumerate(csv.DictReader(f), 2)}
    w = load_workbook(book, read_only=True, data_only=True)
    rows = w["allcodas"].values
    head = next(rows)
    who = head.index("IDN")
    names = defaultdict(set)
    for row in rows:
        if row[0] is not None:
            names[int(row[0])].add(str(row[who]).removesuffix(".0").strip())
    w.close()
    code = {}
    for c, row in clips.items():
        k = ids[row["line"]]
        if re.fullmatch("[0-9]{4}", k) and int(k) and names[row["key"]] == {k}:
            code[c] = k
    offsets = defaultdict(dict)
    for a, b, delta in edges:
        offsets[a][b], offsets[b][a] = delta, -delta
    subsets = defaultdict(list)
    for c in cc:
        subsets[cc[c]].append(c)
    counts, main, shifted = Counter(), [], {-5: [], 5: []}
    overlap_components = set()
    for root, group in subsets.items():
        pos, queue = {root: 0}, [root]
        while queue:
            u = queue.pop()
            for v, delta in offsets[u].items():
                if v not in pos:
                    pos[v] = pos[u]+delta
                    queue.append(v)
                assert pos[v] == pos[u]+delta
        assert set(pos) == set(group)
        seq = sorted(group, key=pos.get)
        freq = Counter(pos.values())
        for i, y in enumerate(seq[1:], 1):
            x = seq[i-1]
            if y not in offsets[x] or freq[pos[x]] != 1 or freq[pos[y]] != 1:
                continue
            sep = (pos[y]-pos[x])/mo.FS
            if not (.015 < sep < clips[x]["dur"]-.015):
                continue
            counts["adjacent overlap"] += 1
            if x not in good or y not in good or clips[x]["group"][:3] != clips[y]["group"][:3]:
                continue
            if not clips[x]["rec"] or not code.get(x) or not code.get(y) or code[x] == code[y]:
                continue
            counts["distinct supported"] += 1
            overlap_components.add(root)
            third = (round(S*(pos[seq[i+1]]-pos[x])/mo.FS) if i+1 < len(seq) else np.inf)
            a, b = [list(accumulate(map(stamp, clips[k]["ici"]), initial=p))
                    for k, p in [(x, 0), (y, round(S*sep))]]
            day, key = clips[x]["date"], (x, y)
            rows = list(issue(bank, day, key, a, b, third, counts, verify=True))
            def hits(k, arr):
                ts = mo.ac.clip_detections(str(wav/f"{k}.wav"))[2][0]
                return [bool(np.any(abs(ts - (.5+(u-arr[0])/S)) <= .007)) for u in arr]
            ha, hb = hits(x, a), hits(y, b)
            for q in rows:
                q["clean"] = all(abs(u-v) > 2*MS for u, v in product(a, b))
                q["unique"] = {x, y} <= perfect & unique
                q["detected"] = all(ha[:q["k"]]) and all(hb[:q["j"]+2])
                q["comp"] = root
                main.append(q)
            for delay, group_rows in shifted.items():
                z = [v+delay*MS for v in b]
                group_rows.extend(issue(bank, day, key, a, z, third, Counter()))
    print("mono counts", dict(counts), "overlap components", len(overlap_components))
    active = [e for e in main if e["active"]]
    print("scored components", len({e["comp"] for e in active}))
    n, d, _ = scores("primary", active, True)
    print("coverage", "adequate" if n >= 50 and d >= 5 else "inconclusive")
    scores("allow ended A", main)
    for mask in ("clean", "unique", "detected"):
        scores(mask, [e for e in active if e[mask]])
    scores("all screens", [e for e in active if e["clean"] and e["unique"] and e["detected"]])
    for dt, rows in shifted.items():
        scores(f"B {dt:+d} ms", [e for e in rows if e["active"]])


def run(data, book, retag, overlap, mo_dir):
    sections, bank = setup(data, retag)
    benchmark(sections, bank)
    transfer(data, book, overlap, mo_dir, bank)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
