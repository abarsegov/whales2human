"""CD241-02. Extra annotation fields and all maximum matchings."""
from collections import Counter
from decimal import Decimal
from functools import lru_cache
from math import isfinite
from pathlib import Path
import re
import struct
import sys

import coda_duplicates as cd


def fields(data):
    def number(position):
        assert struct.unpack_from(">I", data, position + 4)[0] == cd.N
        return struct.unpack_from(f">{cd.N}d", data, position + 8)

    def text(position):
        assert struct.unpack_from(">I", data, position + 4)[0] == cd.N
        p = position + 8
        for _ in range(cd.N):
            flag, n = struct.unpack_from(">Ii", data, p)
            assert flag % 256 == 9 and -1 <= n < 65536
            p += 8
            yield data[p:p + max(0, n)].decode("utf8", errors="replace").strip()
            p += max(0, n)

    names = list(cd.strings(data, 534988661 - cd.BASE, 17))
    assert names[5:9] == ["note", "number", "many", "label_orig"]
    store = {29: [], 30: []}
    columns = zip(struct.unpack_from(f">{cd.N}i", data, 16),
                  number(215082), number(643626), number(1072246), text(1500790),
                  text(2071010), number(2933018), number(3361562), text(3790106))
    for k, t, utc, d, label, note, count, many, code in columns:
        if k in store and label == "CODA":
            store[k].append((t, utc, d, note, count, many, code))
    return [sorted(x) for x in store.values()]


def classify(note):
    if not note:
        return "empty"
    if re.search(r"\bnf\b|non[ -]?focal|other whale|untagged", note, re.I):
        return "check_other"
    if re.search(r"\btagged whale\b|\bfocal whale\b", note, re.I):
        return "check_tagged"
    return "other_text"


def describe(name, rows):
    print(name, len(rows), "codes", sorted(Counter(r[6] for r in rows).items()),
          "notes", sorted(Counter(classify(r[3]) for r in rows).items()))
    for col, key in [(4, "number"), (5, "many")]:
        v = [r[col] for r in rows if isfinite(r[col]) and r[col] > 0]
        print(name, key, "positive and distinct", len(v), len(set(v)))


def assignments(graph):
    # Branch on each B index. Every edge needs an unused A endpoint.
    @lru_cache(None)
    def best(j, used):
        if j == len(graph):
            return 0
        scores = [1 + best(j + 1, used | (1 << i)) for i in graph[j] if not used & (1 << i)]
        return max([best(j + 1, used)] + scores)

    def walk(j, used):
        if j == len(graph):
            yield ()
            return
        if best(j + 1, used) == best(j, used):
            yield from walk(j + 1, used)
        for i in graph[j]:
            if not used & (1 << i) and 1 + best(j + 1, used | (1 << i)) == best(j, used):
                for suffix in walk(j + 1, used | (1 << i)):
                    yield ((i, j),) + suffix
    return list(walk(0, 0))


def main(frame_path, clicks_path):
    data = cd.frame(frame_path)
    events = cd.read_tags(data)
    a, b = fields(data)
    for tag, rows in zip(cd.TAGS, (a, b)):
        assert [r[:3] for r in rows] == [x[:3] for x in events[tag] if x[3] == "CODA"]
    u, _ = cd.matching(a, b, 1)
    v, _ = cd.matching(a, b, 0)
    uniq = sorted(u & v)
    assert len(uniq) == 14
    describe("A", a)
    describe("B", b)
    describe("paired_A", [a[i] for i, _ in uniq])
    describe("paired_B", [b[j] for _, j in uniq])
    for col, key in [(4, "number"), (5, "many")]:
        pairs = [(a[i][col], b[j][col]) for i, j in uniq]
        ok = [(x, y) for x, y in pairs if all(isfinite(z) and z > 0 for z in (x, y))]
        print(key, "paired positive and equal", len(ok), sum(x == y for x, y in ok))
    graph = [[i for i, x in enumerate(a) if abs(x[1] - y[1]) <= 1.5
              and abs(x[0] - y[0] - 4230) <= 1.5] for y in b]
    all_solutions = assignments(graph)
    forced = set.intersection(*map(set, all_solutions))
    print("edges maximum_size solutions forced", sum(map(len, graph)), len(all_solutions[0]),
          len(all_solutions), len(forced))
    medians, ranks, size = [], [], []
    for solution in all_solutions:
        d = [(a[i][2], b[j][2]) for i, j in solution
             if all(isfinite(x) and x > 0 for x in (a[i][2], b[j][2]))]
        scores = cd.duration_ranks(d)
        medians.append(scores[0])
        ranks.append(sum(s <= scores[0] for s in scores))
        size.append(len(scores))
    print("positive sizes", sorted(set(size)), "median range %.5f %.5f" %
          (min(medians), max(medians)), "ranks", sorted(Counter(ranks).items()))
    ts = cd.times(clicks_path)
    nodes = (set(i for edges in graph for i in edges), {j for j, edges in enumerate(graph) if edges})
    for tag, rows, use in zip(cd.TAGS, (a, b), nodes):
        windows = [cd.cut(ts[tag], rows[i][0], rows[i][2], Decimal(".50")) for i in use]
        print(tag, "any ticks in candidate union", sum(map(bool, windows)), "of", len(use))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Assertions required")
    main(*map(Path, sys.argv[1:]))
