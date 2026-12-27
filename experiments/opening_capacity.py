"""OS-03. Simultaneous capacity under the three frozen outside-donor rules."""
from collections import defaultdict
from itertools import combinations
from math import prod
from pathlib import Path
import sys

import numpy as np

import opening_donors as os2
import opening_selection as os1
from opening_capacity_check import verify


def components(edges, pool):
    pending = set(edges)
    while pending:
        group = {min(pending)}
        while True:
            pending -= group
            touched = {pool[i] for edge in group for i in edge}
            new = {e for e in pending if any(pool[i] in touched for i in e)}
            if not new:
                break
            group.update(new)
        yield sorted(group)


def assignment(subset, pool, used):
    needs = defaultdict(set)
    for edge in subset:
        for i in edge:
            needs[pool[i]].add(i)
    witness = {}
    for block, slots in needs.items():
        outside = sorted(set(block) - used)
        if len(outside) < len(slots):
            return None
        witness.update(zip(sorted(slots), outside))
    return witness


def optimum(component, pool, used):
    for n in range(len(component), -1, -1):
        count = 0
        for subset in combinations(component, n):
            mapping = assignment(subset, pool, used)
            if mapping is not None:
                count += 1
                witness = mapping
        if count:
            assert (n, count) == verify(component, pool, used)
            return n, count, witness


def solve(edges, pool, used):
    parts = list(components(edges, pool))
    results = [optimum(c, pool, used) for c in parts]
    total = sum(n for n, _, _ in results)
    witness = {a: b for _, _, m in results for a, b in m.items()}
    assert len(witness) == len(set(witness.values()))
    assert set(witness.values()).isdisjoint(used)
    assert all(b in pool[a] for a, b in witness.items())
    assert sum(i in witness and j in witness for i, j in edges) == total
    return total, prod(k for _, k, _ in results), witness, len(parts)


def summary(rows, menu, edges):
    # Equal total mass per target, uniformly split over its outside assignments.
    def moments(p):
        x, y = np.array([(rows[a]["r"][0], rows[b]["r"][0]) for a, b in menu[p]]).T
        return x.mean(), y.mean(), (x*x).mean(), (x*y).mean()
    mx, my, xx, xy = np.mean([moments(e) for e in sorted(edges)], axis=0)
    assert xx > mx*mx
    obs = os1.slope(edges, rows)
    mix = (xy - mx*my)/(xx - mx*mx)
    return obs, mix, mix-obs


def main(ref, table, may, remote, library=None):
    if not __debug__:
        raise ValueError("Enable assertions")
    pool = {i: tuple(range(7)) for i in range(7)}
    assert solve([(0, 1), (1, 2)], pool, set(range(4)))[:2] == (2, 1)
    assert solve([(0, 1), (2, 3)], pool, set(range(4)))[:2] == (1, 2)
    assert solve([(0, 1)], pool, set(range(6)))[:2] == (0, 1)
    mod, rows = os1.inventory(ref, table, may, remote, library)
    pairs, _ = os1.observe(mod, rows)
    used = {i for e in pairs for i in e}
    pools = [os2.blocks(rows, w, s) for w, s, _ in os1.RULES]
    common = {e for e in pairs if all(assignment([e], p, used) is not None for p in pools)}
    units = sorted({rows[j]["tag"] for i, j in common})
    assert (len(pairs), len(common), len(units)) == (82, 41, 12)
    assert os1.RULES[-1][:2] == (15, 0)
    assert all(set(pools[-1][i]) <= set(p[i]) for i in range(len(rows)) for p in pools)
    print("common pairs", len(common), "units", len(units), "nested True")
    print("Marginal diagnostic by source: pairs, units, observed, outside, difference")
    for (w, s, _), p in zip(os1.RULES, pools):
        n, count, witness, parts = solve(common, p, used)
        print("BLOCK", w, s, "components", parts, "max pairs", n,
              "maximizers", count, "half-panel", n == 41 and len(units) >= 7)
        if w == 15:
            assert all(b in other[a] for other in pools for a, b in witness.items())
        menu = {(i, j): os2.available(i, j, p, pairs, used)[1][2] for i, j in common}
        for source in ["all"] + sorted({rows[j]["src"] for i, j in common}):
            group = {e for e in common if source == "all" or rows[e[1]]["src"] == source}
            print(source, len(group), len({rows[j]["tag"] for i, j in group}),
                  "%.6f %.6f %+.6f" % summary(rows, menu, group))
        full = summary(rows, menu, common)[2]
        changes = {u: summary(rows, menu, {e for e in common if rows[e[1]]["tag"] != u})[2]
                   for u in units}
        print("omit range %+.6f %+.6f" % (min(changes.values()), max(changes.values())),
              "reversals", [u for u, delta in changes.items() if delta*full < 0])
    print("Independent endpoint counts and assignment witnesses agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
