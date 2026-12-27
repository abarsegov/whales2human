"""PP-02. Allocate slots using annotation geometry before checking movement."""
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

import pre_posture as pp


def named(reader, root):
    rows = reader["read"](reader["inputs"](root)["csv"])
    labels = {}
    for tag in reader["TAGS"]:
        fields = {(r["Name"].strip(), int(float(r["IDN"]))) for r in rows
                  if r["Tag"] == "sw"+tag[-4:] and reader["number"](r["Focal"]) == 1}
        assert len(fields) == 1
        name, code = fields.pop()
        assert name and code not in (0, 9999)
        labels[tag] = (name, code)
    for a, b in product(labels, repeat=2):
        same = a == b or (a in reader["FORK"] and b in reader["FORK"])
        assert (labels[a][0] == labels[b][0]) == (labels[a][1] == labels[b][1]) == same
    print("wearer annotations", len(set(labels.values())), "across", len(labels), "dates")
    return labels


def packing(reader, obs, edges, shorter=False):
    def start(i):
        return obs[i].a if shorter else obs[i].q

    def clear(i, j):
        return (obs[i].r + 50 <= start(j)-300 or obs[j].r + 50 <= start(i)-300)
    pool = [e for e in edges if clear(*e)]
    compatible = []
    for m, edge in enumerate(pool):
        compatible.append(sum(1 << n for n, other in enumerate(pool) if n != m
                              and all(clear(*p) for p in product(edge, other))))

    @lru_cache(None)
    def optimum(active):
        if not active:
            return 0, 1
        first = active & -active
        n, cnt = optimum(active & compatible[first.bit_length()-1])
        k, num = optimum(active ^ first)
        return (1+n, cnt) if n+1 > k else (k, num + (cnt if k == n+1 else 0))

    def case(i):
        return reader["Case"](i, start(i), obs[i].r+50, (), 0., 0.)
    # Independent second method enumerates solutions as in #3767.
    largest = reader["largest"]([(case(i), case(j)) for i, j in edges], "full")
    groups = {tuple(sorted((a.line, b.line) for a, b in s)) for s in largest} or {()}
    size, how_many = optimum((1 << len(pool))-1)
    assert all(len(s) == size for s in groups) and len(groups) == how_many
    return groups


def reduce_sets(obs, choices):
    return pp.bounds([pp.avg([pp.score(obs[t], obs[c]) for t, c in one]) for one in choices])


def main(ref, data, more):
    if not __debug__:
        raise ValueError("Enable assertions")
    reader = pp.source(ref)
    root = pp.Inputs(data, more)
    names = named(reader, root)
    panel = pp.collect(reader, root)[0]
    options, diagnostics = {}, {}
    print("date max slots, choices, empty, min and max retained, unique nonempty, "
          "shared with early-first maxima")
    for day, obs in panel.items():
        possible = pp.pairs(obs)
        slots = packing(reader, obs, possible)
        early = {(i, j) for i, j in possible if obs[i].key == obs[j].key}
        late = {(i, j) for i, j in possible if obs[i].later == obs[j].later}
        kept = Counter(tuple(e for e in s if e in early) for s in slots)
        supported = set(kept) - {()}
        options[day] = [reduce_sets(obs, supported)] if supported else []
        if kept[()]:
            options[day].append(None)
        early_first = packing(reader, obs, sorted(early))
        print(day, len(next(iter(slots))), len(slots), kept[()], min(map(len, kept)),
              max(map(len, kept)), len(supported), len(supported & early_first))
        if supported:
            pp.show("retained G L T", options[day][0])
        diagnostics[day] = []
        for label, links in (("late", late), ("early", early), ("both", early & late),
                             ("short", early)):
            sets = packing(reader, obs, sorted(links), label == "short")
            n = len(next(iter(sets)))
            assert label != "early" or sets == early_first
            result = [n, len(sets) if n else 0]
            if label != "short" and n:
                result.extend(f"{v:+.8f}" for v in reduce_sets(obs, sets)[:2])
            diagnostics[day].append((label, result))

    totals = []
    coverage = []
    for combo in product(*options.values()):
        active = [pair for pair in zip(options, combo) if pair[1] is not None]
        n_names = len({names[tag] for tag, _ in active})
        coverage.append((n_names, len(active)))
        if n_names >= 2:
            totals.append(pp.avg([v for _, v in active]))
    print("possible (wearers, dates) support", sorted(set(coverage)))
    if totals:
        result = [f(col) for f, col in zip([min, max]*3, zip(*totals))]
        pp.show("eligible G L T", result)
        print("every choice has two wearers and negative G",
              min(coverage)[0] >= 2 and result[1] < -1e-10)
    else:
        print("no two-wearer support")
    print("date, filter: max pairs, choices, G limits if scored")
    for tag, entries in diagnostics.items():
        print(tag, " ".join(key + " " + " ".join(map(str, result))
                            for key, result in entries))
    print("Both slot counts agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
