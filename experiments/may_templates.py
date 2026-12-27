"""MS-03. One previously specified transfer of count plus gap shape to May."""
from collections import Counter
from fractions import Fraction as R
from hashlib import sha256
from pathlib import Path
from statistics import mean
import runpy
import sys

import numpy as np
import may_forms as bounds
import may_switch as ms


def codebook(ref, table):
    reader = ref/"experiments/click-by-click/score.py"
    assert sha256(reader.read_text(encoding="utf8").strip().encode()).hexdigest() == (
        "0b4b11c11a098fea6196f0d6b06888f0c6bc3cd2373282ba6bc4e2360ce00fa3")
    assert sha256(table.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    parent = runpy.run_path(str(reader))
    cent = parent["centres"](parent["s19a"](table))

    def form(c):
        assert c.valid
        key = parent["kind"](np.log(np.array(c.gaps)/ms.T), cent)
        distances = [(max(abs(g/sum(c.gaps)-b) for g, b in zip(c.gaps, med)), k)
                     for k, med in cent.items() if k[0] == c.n-1]
        check = min(distances) if distances else (1., None)
        assert key == (check[1] if check[0] < .08 else None)
        # The parent keys templates by gap count, one less than click count.
        return (c.n, key[1] if key else None)
    return form


def scores(rows, p, types):
    q, w, u, v, x = p
    a, b, last, new, target = [types[c] for c in p]
    assert b != new and not {a, last} & {b, new}
    f = Counter(types[c] for c in rows if c.valid and c.e < v.s)
    n = sum(f.values())
    labels = set(f) | {new, target}
    def risk(m):
        assert abs(sum(m.values())-1) < 1e-12
        return 1-2*m[target]+sum(r*r for r in m.values())
    h = {k: (f[k]/n+((k == a)+2*(k == last))/3)/2 for k in labels}
    def tilted(weight):
        return risk({k: .9*h[k]+.1*(weight*(k == b)+(1-weight)*(k == new)) for k in labels})
    loss = risk(h), tilted(1.), tilted(0.), tilted(.5)
    # Rational check using individual weighted observations, no frequency lookup.
    from collections import defaultdict
    base = defaultdict(R)
    for c in rows:
        if c.valid and c.e < v.s:
            base[types[c]] += R(1, 2*n)
    base[last] += R(1, 3)
    base[a] += R(1, 6)
    for expected, additions in zip(loss, ((), (b,), (new,), (b, new))):
        dist = {k: (R(9, 10) if additions else 1)*base[k] for k in labels}
        for extra in additions:
            dist[extra] += R(1, 10*len(additions))
        assert sum(dist.values()) == 1
        assert abs(expected-sum((v-(k == target))**2 for k, v in dist.items())) < 1e-12
    return loss


def show(label, cases, losses, types, sheets):
    def avg(keys):
        return [mean(losses[k][j] for k in keys) for j in range(4)]
    def gains(keys):
        a, b, c, d = avg(keys)
        return a-b, c-b, d-b
    def both(drop=None):
        days = [[k for k in cases if k[0].startswith(d) and k[0] != drop] for d in ms.DAYS]
        if all(days):
            return tuple(map(mean, zip(*(gains(keys) for keys in days))))
    floors, datewise = [], []
    print(label, "date, scored, disjoint, W/V hits, W/V named hits, H W V split, gain vs V")
    for d in ms.DAYS:
        sample = {k: p for k, p in cases.items() if k[0].startswith(d)}
        hits = Counter()
        for k, p in sample.items():
            m = types[k[0]]
            for j in (1, 3):
                if m[p[j]] == m[p[-1]]:
                    hits[j] += 1
                    if m[p[j]][1] is not None:
                        hits[j+4] += 1
        floor = len(bounds.optimum(sample))
        floors.append(floor)
        if sample:
            datewise.append(gains(sample))
        print(d, len(sample), floor, *(hits[i] for i in (1, 3, 5, 7)),
              *([f"{v:.6f}" for v in avg(sample)]+[f"{gains(sample)[1]:+.6f}"] if sample else ["NA"]))
    overall = both()
    if overall is None:
        print("no two-date score")
        return
    print("equal-date gain vs H, V, split", *(f"{x:+.6f}" for x in overall))
    checks = [both(name) for name in sheets]
    print("undefined sheet omissions", checks.count(None))
    for j in range(3):
        valid = [g[j] for g in checks if g]
        if valid:
            print("range %+.6f %+.6f" % (min(valid), max(valid)))
    if label == "primary":
        ok = (min(floors) >= 5 and min(overall) >= .005 and
              all(g and min(g) > 0 for g in checks+datewise))
        print("planned descriptive criteria met", ok)


def main(folder, manifests, library, ref, table):
    if not __debug__:
        raise ValueError("Enable assertions")
    if str(library) != "-":
        sys.path.insert(0, str(library))
    from may_switch_check import verify
    streams = ms.read(folder, manifests)
    cases, issued = bounds.complete(streams, verify(folder, manifests, allow_equal=True)[0])
    form = codebook(ref, table)
    types = {s: {c: form(c) for c in rows if c.valid} for s, rows in streams.items()}
    primary, original, named, losses = {}, {}, {}, {}
    def summary(p, m):
        a, b, last, new = [m[c] for c in p]
        return b != new and not {b, new} & {a, last}, all(m[c][1] is not None for c in p)
    count = Counter()
    for k in issued:
        s, idx = k
        rows = streams[s]
        v = next(c for c in rows if c.i == idx)
        p = ms.history(rows, v)
        eligible, known = summary(p, types[s])
        if not eligible:
            continue
        count[s[:5], 0] += 1
        count[s[:5], 1] += known
        if k in cases:
            z = cases[k]
            primary[k] = z
            losses[k] = scores(rows, z, types[s])
            if known and types[s][z[-1]][1] is not None:
                named[k] = z
            if ms.primary(p) and p[1].n != p[3].n:
                original[k] = z
                ceiling = bounds.gain(rows, z)
                _, old, latest, split = losses[k]
                assert latest-old <= ceiling+1e-12 and split-old <= ceiling/2-.005+1e-12
    assert len(original) == 6
    print("issued and named histories", [(d, count[d, 0], count[d, 1]) for d in ms.DAYS])
    added = {k: p for k, p in primary.items() if k not in original}
    for label, chunk in (("primary", primary), ("original", original), ("added", added), ("named", named)):
        show(label, chunk, losses, types, streams)
    print("Type assignments, original-six bounds and rational scores agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
