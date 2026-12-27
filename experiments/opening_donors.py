"""OS-02. Count timing donors and exact marginal support under existing rules."""
from collections import defaultdict
from itertools import combinations, product
from math import fsum
from pathlib import Path
import sys

import numpy as np
import opening_selection as os1


def blocks(rows, width, shift):
    by_sheet = defaultdict(list)
    for i, r in enumerate(rows):
        by_sheet[r["rec"]].append(i)
    buckets = defaultdict(list)
    for rec, ix in by_sheet.items():
        base = min(rows[i]["t"][0] for i in ix)
        for i in ix:
            r = rows[i]
            b = int(np.floor((r["t"][0] - base + shift) / width))
            buckets[rec, b, r["tag"], r["label"], len(r["t"]), r["side"]].append(i)
    return {i: tuple(group) for group in buckets.values() for i in group}


def pair_events(i, j, a, b, pairs, used):
    return ({i, j} == {a, b}, (a, b) in pairs or (b, a) in pairs,
            a in (i, j) or b in (i, j), a not in used and b not in used)


def available(i, j, pool, pairs, used):
    possibilities = [(a, b, pair_events(i, j, a, b, pairs, used))
                     for a, b in product(pool[i], pool[j]) if a != b]
    assert len(possibilities) == len(pool[i]) * (len(pool[j]) - int(pool[i] == pool[j]))
    rates = [sum(flags[k] for _, _, flags in possibilities) / len(possibilities) for k in range(4)]
    menus = [[(a, b) for a, b, f in possibilities if choose(f)] for choose in
             (lambda f: True, lambda f: not f[1] and not f[2], lambda f: f[3])]
    return rates, menus


def slope_report(rows, menu, label):
    if not menu:
        print(label, "empty")
        return
    x, y, w = [], [], []
    for key, donors in sorted(menu.items()):
        for a, b in donors:
            x.append(rows[a]["r"][0])
            y.append(rows[b]["r"][0])
            w.append(1/len(donors))
    assert abs(fsum(w)-len(menu)) < 1e-8
    mx = fsum(u*z for u, z in zip(x, w))/len(menu)
    my = fsum(v*z for v, z in zip(y, w))/len(menu)
    denom = fsum(z*(u-mx)**2 for u, z in zip(x, w))
    result = np.nan
    if denom > 0:
        result = fsum(z*(u-mx)*(v-my) for u, v, z in zip(x, y, w))/denom
        scale = np.sqrt(w)
        audit = np.linalg.lstsq(np.c_[x, np.ones(len(x))]*scale[:, None],
                               np.array(y)*scale, rcond=None)[0]
        assert abs(audit[0]-result) < 1e-9
    units = len({rows[b]["tag"] for a, b in menu})
    may = sum(rows[b]["src"] == "S04" for a, b in menu)
    print(label, len(menu), units, may, len(menu)-may, "obs %.6f mix %.6f" %
          (os1.slope(menu, rows), result))


def duplicate_rows(rows, src):
    seen = defaultdict(list)
    for i, r in enumerate(rows):
        seen[r["rec"], len(r["t"])].append(i)
    counts = np.zeros(len(src), int)
    for ids in seen.values():
        for i, j in combinations(ids, 2):
            if abs(rows[i]["t"][0]-rows[j]["t"][0]) >= .003:
                continue
            def vectors(k):
                s = rows[k]["t"][0]
                return np.stack([rows[u]["t"]-rows[u]["t"][0]+s for u in src[:, k]])
            counts += np.max(abs(vectors(i)-vectors(j)), axis=1) < .003
    assert counts[0] == 0
    return np.count_nonzero(counts), np.max(counts)


def draw_counts(rows, src, edges, keep, pairs, used):
    codes = np.zeros((len(rows), len(rows)), bool)
    for a, b in pairs:
        codes[a, b] = codes[b, a] = True
    active = np.array([i in used for i in range(len(rows))])
    i, j = edges.T
    a, b = src[1:, i], src[1:, j]
    categories = [((a == i) & (b == j)) | ((a == j) & (b == i)), codes[a, b],
                  (a == i) | (b == i) | (a == j) | (b == j), ~active[a] & ~active[b]]
    for name, mask in (("fixed", keep[0]), ("rebuilt", keep[1:])):
        print(name, "mean edges %.4f" % np.broadcast_to(mask, a.shape).sum(1).mean(),
              *(f"{(c & mask).sum(1).mean():.4f}" for c in categories))


def main(ref, table, may, remote, library=None):
    if not __debug__:
        raise ValueError("Enable assertions")
    rates, menus = available(0, 1, [(0, 1), (0, 1)], {(0, 1)}, {0, 1})
    assert rates == [1., 1., 1., 0.] and menus == [[(0, 1), (1, 0)], [], []]
    mod, rows = os1.inventory(ref, table, may, remote, library)
    pairs, early = os1.observe(mod, rows)
    used = {i for edge in pairs for i in edge}
    archived = Path(__file__).with_name("opening-selection.txt").read_text().splitlines()
    full = []
    print("same edge, any original edge, touches either endpoint, both outside original panel")
    print("slots units S04 S62R, real and weighted donor-mixture slopes")
    for width, shift, seed in os1.RULES:
        print("BLOCK", width, shift)
        src, _ = os1.assignments(rows, width, shift, seed)
        pool = blocks(rows, width, shift)
        edges, keep, subset = os1.rebuild(rows, src)
        x, y = os1.outcomes(rows, src, edges)
        os1.verify(mod, rows, src, edges, keep, subset, x, y)
        for name, mask in (("all", keep), ("early", subset)):
            vals = os1.slopes(x, y, mask)
            refline = archived.index(f"BLOCK {width} {shift} {seed}") + (1 if name == "all" else 4)
            assert f"slope {vals[0]:.6f} rebuilt {os1.limits(vals[1:])} " in archived[refline]
            assert " pairs "+os1.limits(mask[1:].sum(1))+" retained "+os1.limits(
                mask[1:, mask[0]].sum(1)) == archived[refline+2]
        means, options = [], [{}, {}, {}]
        for i, j in sorted(pairs):
            rates, menus = available(i, j, pool, pairs, used)
            means.append(rates)
            for book, choice in zip(options, menus):
                if choice:
                    book[i, j] = choice
        print("forced", sum(v[0] == 1 for v in means),
              "expected", *(f"{v:.4f}" for v in np.sum(means, axis=0)))
        draw_counts(rows, src, edges, keep, pairs, used)
        print("duplicate worlds, max", *duplicate_rows(rows, src))
        for label, menu in zip(("any", "different", "outside"), options):
            slope_report(rows, menu, label)
        outside = options[2]
        full.append(outside)
        slope_report(rows, {p: v for p, v in outside.items() if p in early}, "early outside")
        print("broad support", len(outside) >= 41 and len({rows[b]["tag"] for _, b in outside}) >= 7)
    common = set.intersection(*map(set, full))
    for rule, book in zip(os1.RULES, full):
        slope_report(rows, {p: book[p] for p in common}, "common %d %d" % rule[:2])
    print("Both weighted slopes, slot enumeration and replay checks passed.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
