"""Whole-listener overlap screen for #1081. See listener-screen-plan.md."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_errors as audit


def conflicts(rows, ms):
    # Ignore labels. A positive overlap can include nested spans.
    broad, strict = set(), set()
    for a, b in combinations(rows, 2):
        x, y = a["clicks"], b["clicks"]
        lo, hi = max(x[0], y[0]), min(x[-1], y[-1])
        if hi <= lo:
            continue
        pair = tuple(sorted((a["line"], b["line"])))
        broad.add(pair)
        if hi-lo <= 100*ms or any(sum(lo <= t <= hi for t in v) < 2 for v in (x, y)):
            continue
        if min(a["gaps"]+b["gaps"]) <= 15*ms or min(abs(i-j) for i in x for j in y) <= 15*ms:
            continue
        if len(x) == len(y) and all(abs(i-j) <= 2*ms for i, j in zip(a["gaps"], b["gaps"])):
            continue
        strict.add(pair)
    return broad, strict


def check(rows, ms):
    # Sweep independently, reconstruct gaps from the combined click list.
    active, broad, strict = [], set(), set()
    for r in sorted(rows, key=lambda t: t["start"]):
        active = [t for t in active if t["end"] > r["start"]]
        for a in active:
            stop = min(a["end"], r["end"])
            if stop <= r["start"]:
                continue
            pair = tuple(sorted((a["line"], r["line"])))
            broad.add(pair)
            x, y = a["clicks"], r["clicks"]
            events = sorted(x+y)
            if stop-r["start"] <= ms*100 or any(j-i <= 15*ms for i, j in zip(events, events[1:])):
                continue
            if y[1] > stop or sum(t >= y[0] and t <= stop for t in x) < 2:
                continue
            offsets = [u-v for u, v in zip(x, y)]
            if len(x) != len(y) or max(abs(u-v) for u, v in zip(offsets, offsets[1:])) > 2*ms:
                strict.add(pair)
        active.append(r)
    return broad, strict


def label_counts(s):
    return tuple(s["n"]["own", k] for k in ("wearer", "other"))


def summarize(key, strata, marks, labels):
    lost = [s for s in strata if marks[s["tag"]]]
    pairs = Counter(sum(labels[i] for i in p) for s in lost for p in marks[s["tag"]])
    print(key, "marked", len(lost), "/", len(strata), "pairs 0/1/2 wearer", [pairs[k] for k in range(3)])
    for what, group in [("all", strata), ("lost", lost)]:
        print(key, what, "own W/F", np.array([label_counts(s) for s in group], int).reshape(-1, 2).sum(0))


def benchmark(key, units, marks):
    for same_day in (False, True):
        groups = defaultdict(list)
        for s in units:
            w, f = label_counts(s)
            assert w+f >= 8
            groups[s["date"] if same_day else None, min((w+f).bit_length()-1, 6)].append(
                (bool(marks[s["tag"]]), f))
        movable, expected, observed = 0, 0., 0
        for rows in groups.values():
            m = sum(b for b, _ in rows)
            if 0 < m < len(rows):
                movable += len(rows)
            observed += sum(f for b, f in rows if b)
            expected += m*sum(f for _, f in rows)/len(rows)
        print(key, "date match", same_day, "movable", movable, "observed/expected", observed, round(expected, 3))


def main(file, modules, data):
    lr = audit.load(file)
    oc, wj, rs = lr.modules(modules)
    rows, codas = lr.load(data, oc, rs)
    ok, *flags = lr.anchors(oc, wj, data, rows)
    assert ok and oc.U % 1000 == 0
    dates = oc.tag_dates(rows)
    units = lr.strata(oc, rs, codas, dates)
    ds, ws, bs = (units[k] for k in ("D-all", "D-wearer", "B on D's clusters"))
    assert len(ds) == len({s["tag"] for s in ds}) == 94
    assert len(ws) == len(bs) == 52
    assert ws == [s for s in ds if 2*label_counts(s)[0] >= sum(label_counts(s))]
    context = list(audit.context(lr, oc, rs, codas, dates, True))
    for m, ref in [(0, bs), (7, ws)]:
        rebuilt, counts = audit.assignments(lr, rs, context, m)
        assert rebuilt == ref and counts == (205, 34, 44)
    screens = {"broad": {}, "strict": {}}
    for s in ds:
        source = [r for r in s["rows"] if r["focal"] and r["complete"]]
        pairs = conflicts(source, oc.U//1000)
        assert pairs == check(source, oc.U//1000)
        for k, p in zip(screens, pairs, strict=True):
            screens[k][s["tag"]] = p
    labels = {r["line"]: int(r["focal"] == 1) for r in rows}
    days = [None]+sorted({s["date"] for s in ws})
    assert len(days) == 14 and all(days[1:])
    print("dates all", sorted({s["date"] for s in ds}))
    print("dates wearer", days[1:])

    def estimate(key, listeners, omit):
        p = lr.prepared(oc, wj, listeners, *flags)
        cols = []
        for j, events in enumerate((p["D"], p["J"])):
            assert all(e[0] for e in events)
            ref = wj.fit(events, wj.FULL) if j else oc.fit_w(oc.compress(events))
            beta = audit.solve(events, bool(j))
            np.testing.assert_allclose(beta, ref, atol=1e-7, rtol=0)
            col = [beta[0]]
            for d in omit[1:]:
                subset = [e for e in events if e[0] != d]
                col.append(audit.solve(subset, bool(j))[0] if subset else float("nan"))
            cols.append(col)
        out = np.asarray(cols).T
        print(key, "kept", len(listeners), "events", len(p["D"]), len(p["J"]), "HR", np.exp(out[0]))
        return out

    estimate("all", ds, [None])
    b0 = estimate("B", bs, days)
    d0 = estimate("D", ws, days)
    np.testing.assert_allclose(np.exp([b0[0], d0[0]]), [[.774966, 2.022480], [.733026, 1.432851]],
                               atol=5.1e-7, rtol=0)
    for k in ("strict", "broad"):
        marks = screens[k]

        def keep(seq):
            return [s for s in seq if not marks[s["tag"]]]

        summarize(k+" all", ds, marks, labels)
        summarize(k+" wearer", ws, marks, labels)
        benchmark(k, ws, marks)
        estimate(k+" all", keep(ds), [None])
        b = estimate(k+" B", keep(bs), days)
        d = estimate(k+" D", keep(ws), days)
        result = []
        for i, day in enumerate(days):
            pool = [s for s in ws if s["date"] != day]
            w, f = np.sum([label_counts(s) for s in pool], axis=0)
            u, v = np.sum([label_counts(s) for s in keep(pool)], axis=0)
            before, after = b0[i, 1]-d0[i, 1], b[i, 1]-d[i, 1]
            result.append([(f-v)/f, u/w, abs(after/before), before, after, b[i, 1]-b0[i, 1]])
        vals = np.asarray(result)
        success = (vals[:, 0] >= .5) & (vals[:, 1] >= .75) & (vals[:, 2] <= .5)
        print(k, "F removed, W kept, abs ratio, pre gap, post gap, B shift")
        for i, day in enumerate(days):
            print(k, day, np.round(vals[i], 6), success[i])
        print(k, "range", vals[1:].min(0), vals[1:].max(0))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
