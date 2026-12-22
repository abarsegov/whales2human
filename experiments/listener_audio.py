"""Mapped sw061b waveform substitutions on the frozen #1081 parent fits."""
from collections import Counter
import csv
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_errors as audit


def inputs(codas, path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        items = list(csv.DictReader(f))
    assert len(items) == 218 and {int(r["line"]) for r in items} == set(range(2, 220))
    assert {int(r["clip"]) for r in items} == set(range(1204, 1423)) - {1390}
    table = {x["row"]["line"]: x for x in codas["sw061b"]}
    groups = {"table": {}, "large": {}, "confident": {}, "paired": {}}
    for r in items:
        i = int(r["line"])
        ref = table[i]
        if ref["wearer"] or not r["ipi"] or ref["ipi"] is None:
            continue
        v = Fraction(r["ipi"])
        assert v > 0
        groups["paired"][i] = v
        if abs(v-ref["ipi"]) > Fraction(1, 4):
            groups["large"][i] = v
        if r["conf"] == "confident":
            groups["confident"][i] = v
    assert list(map(len, groups.values())) == [0, 29, 59, 99]
    return groups


def update(c, values):
    line = c["row"]["line"]
    if line not in values:
        return c
    assert not c["wearer"] and c["row"]["tag"] == "sw061b"
    return dict(c, ipi=values[line], row=dict(c["row"], ipi=values[line]))


def signature(units):
    return {(name.split()[0], centre, tuple(c["row"]["line"] for c in group))
            for name, _, group, centre in units}


def changes(lr, rs, original, fixed, values):
    tally = Counter()
    for a, b in zip(original, fixed, strict=True):
        assert a[:2] == b[:2] and a[3] == b[3]
        role = lr.by_interval(rs, a[3])
        for x, y in zip(a[2], b[2], strict=True):
            if x["row"]["line"] in values:
                tally[role(x), role(y)] += 1
            else:
                assert x == y
    return tally


def assess(lr, oc, wj, rs, units, flags, full):
    effects = np.zeros((2, 8, 2))
    for mask in (range(8) if full else (0, 7)):
        listeners, counts = audit.assignments(lr, rs, units, mask)
        p = lr.prepared(oc, wj, listeners, *flags)
        for k, outcome in enumerate((p["D"], p["J"])):
            beta = audit.solve(outcome, k == 1)
            ref = wj.fit(outcome, wj.FULL) if k else oc.fit_w(oc.compress(outcome))
            np.testing.assert_allclose(beta, ref, atol=1e-7, rtol=0)
            effects[0, mask, k] = beta[0]
            rest = [e for e in outcome if str(e[0]) != "2015-03-02"]
            assert len(rest) < len(outcome)
            effects[1, mask, k] = audit.solve(rest, k == 1)[0]
    return effects, counts


def main(file, modules, data, estimates):
    lr = audit.load(file)
    oc, wj, rs = lr.modules(modules)
    rows, codas = lr.load(data, oc, rs)
    ok, *flags = lr.anchors(oc, wj, data, rows)
    assert ok
    days = oc.tag_dates(rows)
    original = list(audit.context(lr, oc, rs, codas, days, True))
    initial = signature(original)
    assert len(initial) == len(original) == 52
    readings = inputs(codas, estimates)
    for mode, values in readings.items():
        fixed = [(name, day, [update(c, values) for c in group], centre)
                 for name, day, group, centre in original]
        assert signature(fixed) == initial
        updated = {tag: [update(c, values) for c in cs] for tag, cs in codas.items()}
        rebuilt = list(audit.context(lr, oc, rs, updated, days, True))
        tally = changes(lr, rs, original, fixed, values)
        print("roles", mode, len(values), sum(tally.values()), sorted(tally.items()))
        for method, units in (("fixed", fixed), ("rebuilt", rebuilt)):
            if mode == "table" and method == "rebuilt":
                assert fixed == rebuilt
                continue
            keys = signature(units)
            assert len(keys) == len(units)
            full = mode in ("table", "paired")
            x, counts = assess(lr, oc, wj, rs, units, flags, full)
            gap = x[0, 0] - x[0, 7]
            hr = np.exp(x[0, [0, 7]])
            if mode == "table":
                baseline = gap.copy()
                omitted = x[1].copy()
                np.testing.assert_allclose(hr, [[.774966, 2.022480], [.733026, 1.432851]],
                                           atol=5.1e-7, rtol=0)
            else:
                idx = list(range(8)) if full else [0, 7]
                np.testing.assert_allclose(x[1, idx], omitted[idx], atol=1e-9, rtol=0)
            print("fit", mode, method, len(keys), len(keys & initial), *counts,
                  *(f"{v:.7f}" for v in np.r_[hr.ravel(), gap, 1-gap/baseline]))
            if full:
                for i, label in enumerate(("full", "omit-061")):
                    parts = audit.decompose(x[i]).mean(0)
                    print("parts", mode, method, label, *(f"{v:.7f}" for v in parts.T.ravel()))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
