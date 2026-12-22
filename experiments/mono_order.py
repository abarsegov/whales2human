"""MO-01. python -I mono_order.py DATA_ROOT RESULTS_XLSX OVERLAPS_CSV"""
from collections import defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import random
import sys

import numpy as np
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/"s07-join-audit"))
import common as ac
from score import anchored

BOOK = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
FS = 44100


def recording_map(book):
    assert sha256(book.read_bytes()).hexdigest() == BOOK
    wb = load_workbook(book, read_only=True, data_only=True)
    rows = wb["allcodas"].iter_rows(max_col=2, values_only=True)
    assert next(rows) == ("codaNUM2018", "REC")
    rec = defaultdict(set)
    for key, value in rows:
        if key is not None and value is not None and str(value).strip():
            rec[int(key)].add(str(value).strip())
    wb.close()
    return {k: next(iter(names)) for k, names in rec.items() if len(names) == 1}


def sign_check():
    x = np.arange(FS, dtype=np.int16)
    a, b = x[10:11010], x[510:11510]
    # From the same continuous signal, a begins 500 samples earlier.
    ia, ib = 650, 150
    assert np.array_equal(a[ia:ia+3000], b[ib:ib+3000])
    assert ia-ib == 500 and ib-ia == -500


def shared(wav, clips, table):
    @lru_cache(maxsize=64)
    def samples(c):
        x, fs = ac.read_pcm(str(wav/f"{c}.wav"))
        assert fs == FS and x.shape[1] == 1
        return x[:, 0]
    pairs = defaultdict(set)
    with table.open(newline="") as f:
        for r in csv.DictReader(f):
            a, b, s, t, n, fs = [int(r[k]) for k in ("a", "b", "a0", "b0", "frames", "fs")]
            if a not in clips or b not in clips:
                continue
            x, y = samples(a)[s:s+n], samples(b)[t:t+n]
            assert fs == FS and len(x) == len(y) == n and n >= .05*FS
            assert len(np.unique(x)) >= 16 and np.array_equal(x, y)
            pairs[a, b].add(s-t)
    assert len(pairs) == 114
    edges = [(a, b, next(iter(v))) for (a, b), v in pairs.items() if len(v) == 1]
    graph = defaultdict(list)
    for a, b, offset in edges:
        graph[a].append((b, offset))
        graph[b].append((a, -offset))
    position, root = {}, {}
    for a in sorted(graph):
        if a in root:
            continue
        root[a], position[a] = a, 0
        todo = [a]
        while todo:
            u = todo.pop()
            for v, dt in graph[u]:
                if v in root:
                    assert root[v] == a and position[v] == position[u]+dt
                else:
                    root[v], position[v] = a, position[u]+dt
                    todo.append(v)
    print("mono pairs", len(pairs), "unique offsets", len(edges), "components", len(set(root.values())))
    return edges, root


def details(data, book):
    wav, path = ac.inputs(str(data))
    wav = Path(wav)
    inv, dc, mapping = ac.inventory(wav), ac.load_dc(path), ac.load_map()
    clips = {k for k in mapping if ac.block(k, inv) == "44.1k mono"}
    rec = recording_map(book)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = {i: line for i, line in enumerate(csv.DictReader(f), 2)}
    groups = defaultdict(list)
    for line, r in dc.items():
        key = int(r["num"])
        r["key"] = key
        r["rec"] = rec.get(key)
        r["kind"] = rows[line]["CodaType"]
        r["group"] = r["date"], r["unit"], r["rec"], r["n"], r["kind"]
        groups[r["group"]].append(key)
    for g in groups.values():
        g.sort()
    testable = {i for i, r in dc.items() if r["ok"] and r["n"] >= 3}
    decoys = ac.decoy_pool(dc)
    readable = set()
    supported, full, unique, alternatives = set(), set(), set(), {}
    for c in sorted(clips):
        line = mapping[c]
        r = dc[line]
        if line not in testable:
            continue
        fs, dur, ts, _, _ = ac.clip_detections(str(wav/f"{c}.wav"))
        assert fs == FS
        det = [np.sort(v) for v in ts]
        def fraction(q):
            return anchored(det, ac.pattern(q["ici"])) / q["n"]
        # As in T-1011 score.py and summarize.py, require an informative
        # placement test as well as three or more detected peaks.
        pool = [i for i in decoys[r["n"]] if dc[i]["date"] != r["date"]]
        draws = random.Random(c).sample(pool, min(40, len(pool)))
        q = round(np.mean([fraction(dc[i]) >= .8 for i in draws]), 4)
        if max(map(len, det)) < 3 or not q <= .25:
            continue
        readable.add(c)
        value = fraction(r)
        if value >= .8:
            supported.add(c)
        if value == 1:
            full.add(c)
        candidates = [i for i in testable if abs(dc[i]["dur"]+1-dur)*FS <= 1.00001]
        assert line in candidates
        if len(candidates) == 1:
            unique.add(c)
        alternatives[c] = [i for i in candidates if i != line and dc[i]["date"] == r["date"]
                           and fraction(dc[i]) >= .8]
    tested = len(readable)
    print("mono", len(clips), "readable", tested, "supported", len(supported), "perfect", len(full))
    assert (len(clips), tested, len(supported)) == (362, 348, 328)
    return (wav, {k: dc[mapping[k]] for k in clips}, supported, full, unique, alternatives, groups)

def main(data, book, table):
    sign_check()
    wav, r, supported, full, unique, alt, groups = details(data, book)
    edges, comp = shared(wav, r, table)
    def ok(a, b, lag):
        return int((r[b]["key"]-r[a]["key"])*lag > 0)
    def display(label, sub):
        hits = [ok(*p) for p in sub]
        days, roots = defaultdict(list), defaultdict(list)
        for (a, b, lag), value in zip(sub, hits):
            days[r[a]["date"]].append(value)
            roots[comp[a]].append(value)
        print(label, sum(hits), "/", len(sub), "reversed", len(sub)-sum(hits),
              "dates", len(days), "components", len(roots))
        if label != "primary" or not sub:
            return
        print("date matches/total", *[f"{k}={sum(v)}/{len(v)}" for k, v in sorted(days.items())])
        print("component matches/total", *[f"{k}={sum(v)}/{len(v)}" for k, v in sorted(roots.items())])
        print("component equal %.4f" % np.mean([np.mean(v) for v in roots.values()]))
        if len(days) >= 2:
            leave = [(sum(hits)-sum(v))/(len(hits)-len(v)) for v in days.values()]
            print("drop a date %.4f..%.4f" % (min(leave), max(leave)))
    def compatible(a, b):
        return (r[a]["rec"] is not None and r[a]["date"] == r[b]["date"]
                and r[a]["unit"] == r[b]["unit"] and r[a]["rec"] == r[b]["rec"])
    def neighbors(a, b):
        g = groups[r[a]["group"]]
        return abs(g.index(r[a]["key"])-g.index(r[b]["key"])) == 1
    def subset(pairs, fn):
        return [p for p in pairs if fn(*p[:2])]
    distinct = [p for p in edges if abs(p[2]) > .015*FS]
    common = subset(distinct, compatible)
    same = subset(common, lambda a, b: r[a]["n"] == r[b]["n"])
    passed = lambda a, b: a in supported and b in supported
    primary = subset(same, passed)
    display("mapped nonzero", [p for p in edges if p[2]])
    display("separated", distinct)
    display("same recording/date/unit", common)
    display("same count before support", same)
    display("different counts supported",
            subset(common, lambda a, b: passed(a, b) and r[a]["n"] != r[b]["n"]))
    display("primary", primary)
    for label, have in [("all clicks", full), ("unique duration", unique), ("both", full & unique)]:
        display(label, subset(primary, lambda a, b: a in have and b in have))
    display("no supported alternative", subset(primary, lambda a, b: not alt[a] and not alt[b]))
    display("five clicks", subset(primary, lambda a, b: r[a]["n"] == 5))
    same_type = subset(primary, lambda a, b: r[a]["kind"] == r[b]["kind"])
    display("same type", same_type)
    display("same type neighbors", subset(same_type, neighbors))
    large = subset(same_type, lambda a, b: len(groups[r[a]["group"]]) >= 4)
    display("same type groups >=4", large)
    display("neighbors in groups >=4", subset(large, neighbors))
    print("examples: clip IDs, second minus first in ms, ordered, perfect, unique, alternative")
    for wanted in (0, 1):
        examples = [p for p in primary if ok(*p) == wanted]
        examples.sort(key=lambda p: (-len(set(p[:2]) & full & unique), -abs(p[2]), p))
        for a, b, lag in examples[:4]:
            print(a, b, "%+.3f" % (1000*lag/FS), ok(a, b, lag),
                  {a,b} <= full, {a,b} <= unique, bool(alt[a] or alt[b]))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
