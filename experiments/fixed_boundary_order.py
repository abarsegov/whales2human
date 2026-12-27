"""Conditional neighbour contrast on T-4091 calls with fixed outer gaps."""
import csv
from decimal import Decimal
from itertools import combinations, permutations
from pathlib import Path
import runpy
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
v = runpy.run_path(str(ROOT/"gco_verify.py"))


def dispersion(g):
    return sum(abs(x-y) for x, y in combinations(g, 2))


def can_change(g):
    """An adjacent transposition can change the two outer joins."""
    middle = g[2:-1]
    n = len(middle)
    if n < 2:
        return False
    def differs(l, x, y, r):
        return abs(l-x)+abs(y-r) != abs(l-y)+abs(x-r)
    if n == 2:
        return differs(g[1], *middle, g[-1])
    for x, y, z in permutations(middle, 3):
        if differs(g[1], x, y, z) or differs(z, x, y, g[-1]):
            return True
    # If both tests are false, for any two swapped entries x,y every
    # possible remaining neighbour z gives the same |z-x|-|z-y| as
    # the fixed endpoints. Two interior neighbours then cancel too.
    return False


def components(g):
    if len(g) < 4 or min(g) <= 0 or not dispersion(g):
        raise ValueError("positive nonconstant gap list required")
    middle = g[2:-1]
    n = len(middle)
    total = sum(abs(x-y) for x, y in zip(g, g[1:]))
    # Each free entry is first or last with probability 1/n. Each
    # unordered interior pair is adjacent with probability 2/n.
    scaled = (n*abs(g[0]-g[1]) + 2*dispersion(middle)
              + sum(abs(g[1]-x)+abs(g[-1]-x) for x in middle))
    scale = len(g)/(2*dispersion(g))
    return (scale*total-1, scale*scaled/n-1, scale*(n*total-scaled)/n,
            can_change(g))


def synthetic():
    v["_self_test"]()
    rng = np.random.default_rng(4091)
    planted = [(2, 3, 2, 1), (2, 3, 4, 5, 3), (2, 3, 3, 4, 5),
               (4, 1, 3, 1, 2, 4), (1, 2, 5, 5, 5, 7, 8)]
    assert not components(planted[1])[-1] and components(planted[2])[-1]
    for length in range(4, 11):
        for _ in range(20):
            g = tuple(int(x) for x in rng.integers(1, 8, length))
            if len(set(g)) > 1:
                planted.append(g)
    for g in planted:
        c, m, r, change = components(g)
        x, y, active = v["exhaustive"](g)
        assert abs(c-x) < 1e-12 and abs(m-y) < 1e-12
        assert abs(x-y-r) < 1e-12 and active == change
        assert change or r == 0
    print("exhaustive agreement on", len(planted), "planted calls")


PINS = {
    "cohort.py": "27ace3a933867ddfe811cbfe2dfa26ce1192ac4293261cdf0f6162000af579eb",
    "model.py": "ab750a6cee3f32774c5d8fce9f8c84afd8bd767e5495c540a9a2c3d4e142fd2a",
    "motion.py": "d6c80a399945a2c46a42051978521a843b168152ed969c50d7faf6c42dc02c32",
}


def source(parent, directory):
    import hashlib
    parent = Path(parent).resolve()
    for file, digest in PINS.items():
        assert hashlib.sha256((parent/file).read_bytes()).hexdigest() == digest
    sys.path.insert(0, str(parent))
    import cohort
    directory = Path(directory)
    events, streams = cohort.cohort(directory)
    with (directory/cohort.S19).open(encoding="utf-8-sig", newline="") as f:
        lines = dict(enumerate(csv.DictReader(f), 2))
    by_b = {}
    for e in events:
        row = lines[e.a.line]
        raw = [Decimal(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]
        unit = max(-x.as_tuple().exponent for x in raw)
        g = tuple(int(x.scaleb(unit)) for x in raw)
        assert len(g) == len(e.a.gaps)
        c, m, r, change = components(g)
        assert abs(c-cohort.contrast(e.a.gaps)) < 1e-10
        if len(g) <= 10:
            c2, m2, active = v["exhaustive"](g)
            assert abs(c-c2) < 1e-11 and abs(m-m2) < 1e-11 and active == change
        by_b[e.b.line] = g
    assert len(by_b) == len(events)
    return cohort, events, streams, by_b


def boundaries(a, b):
    # Same first and last gaps and exact opening asymmetry.
    return (a[0] == b[0] and a[-1] == b[-1] and
            abs(a[0]-a[1])*(b[0]+b[1]) == abs(b[0]-b[1])*(a[0]+a[1]))


def tv(g):
    return sum(abs(x-y) for x, y in zip(g, g[1:]))


def rearrange(events, by_b, main, show):
    rng = np.random.default_rng(4091)
    rows = sorted((e for e in events if e.day in main), key=lambda e: e.b.line)
    draws = {e.b.line: [] for e in rows}
    counts = np.zeros((len(rows), 3), dtype=int)
    for _ in range(999):
        for j, e in enumerate(rows):
            key = e.b.line
            g = by_b[key]
            whole = tuple(g[i] for i in rng.permutation(len(g)))
            middle = tuple(g[i] for i in rng.permutation(np.arange(2, len(g)-1)))
            alt = g[:2]+middle+g[-1:]
            assert boundaries(g, alt) and sorted(g) == sorted(alt)
            counts[j] += [not boundaries(g, whole), tv(g) != tv(whole), tv(g) != tv(alt)]
            # C and M share the same scale for every restricted ordering.
            n = len(middle)
            m_num = n*abs(g[0]-g[1])+2*dispersion(middle)
            m_num += sum(abs(g[1]-x)+abs(g[-1]-x) for x in middle)
            draws[key].append((n*tv(alt)-m_num)*len(g)/(2*n*dispersion(g)))
    if show:
        print("B-line ordered draws per row 999")
        print("day rows five-click can-change fraction exhaustive-checked")
        for day in (*main, "078"):
            gaps = [by_b[e.b.line] for e in events if e.day == day]
            n = sum(components(g)[3] for g in gaps)
            print(day, len(gaps), sum(len(g) == 4 for g in gaps), n,
                  f"{n/len(gaps):.4f}" if gaps else "NA",
                  sum(len(g) <= 10 for g in gaps))
        for name, col in zip(("free boundary", "free C", "restricted C"), counts.T):
            print(name, "rows ever changed", int((col > 0).sum()), "/", len(rows),
                  "draws changed", int(col.sum()), "/", 999*len(rows),
                  f"{col.mean()/999:.4%}")
        print("restricted boundary or multiset changes 0")
    return draws


def validate(original):
    import hashlib
    src = Path(sys.argv[1]) / "events.csv"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == "7b1a7b0ba90e41542314d261d669cdcf6642d9a9ca9aadfe320952296ecc9456"
    with src.open(newline="", encoding="utf-8") as f:
        main = [r for r in csv.DictReader(f) if r["day"] != "078"]
    assert len(main) == len(original) == 69
    assert all(sum(r["day"] == d for r in main) == n
               for d, n in zip(("119", "090", "091"), (6, 39, 24)))
    for r, p in zip(sorted(main, key=lambda z: int(z["line_B"])), original):
        assert (r["day"], int(r["line_A"]), int(r["line_B"])) == (
            p.row.day, p.row.event.a.line, p.row.event.b.line)
        fields = ("cue_A", "H", "persist", "B_only", "joint", "order",
                  "unrestricted", "joint_sqerr", "order_sqerr")
        values = (p.row.cue, p.row.y, p.row.baseline[3], p.b_only, p.joint,
                  p.prediction, p.free, (p.joint-p.row.y)**2,
                  (p.prediction-p.row.y)**2)
        for col, x in zip(fields, values):
            assert r[col] == f"{x:.10f}", (r["line_B"], col)
        assert r["outcome"] == p.win
    print("matched all 69 main keys, cues, targets, predictions and errors")


def check_fits(out):
    days = sorted({p.row.day for p in out})
    for day in days:
        train = [p.row for p in out if p.row.day != day]
        test = [p for p in out if p.row.day == day]
        count = {d: sum(r.day == d for r in train) for d in days if d != day}
        w = np.asarray([1/(len(count)*count[r.day]) for r in train])
        y = np.asarray([r.y for r in train])
        x = np.asarray([(*r.baseline, r.cue) for r in train])
        z = np.asarray([(*p.row.baseline, p.row.cue) for p in test])
        for width, col in ((8, "b_only"), (-1, "joint"), (x.shape[1], "free")):
            fit, beta = v["predict"](x[:, :width], y, w, z[:, :width])
            assert max(abs(t-getattr(p, col)) for t, p in zip(fit, test)) < 1e-8
            if col == "free":
                assert abs(beta-test[0].slope) < 1e-8
                for f, p in zip(fit, test):
                    alt = f if beta > 0 else p.joint
                    assert abs(alt-p.prediction) < 1e-8


def study(directory, cohort, events, streams, by_b, stress):
    from dataclasses import replace
    import model
    import motion
    rows = motion.measure(events, streams, motion.sensors(Path(directory)))
    core = [r for r in rows if r.day in cohort.MAIN]
    assert all(sum(r.day == d for r in core) >= 5 for d in cohort.MAIN)
    key = lambda r: r.event.b.line
    comp = {k: components(g) for k, g in by_b.items()}
    original = model.forecast(core)
    validate(original)
    check_fits(original)
    def assign(fn):
        return [replace(r, cue=fn(key(r))) for r in core]
    def score(label, records):
        out = model.forecast(records)
        check_fits(out)
        model.summary(label, out)
        for d in cohort.MAIN:
            if part := model.by_day(out, d):
                model.summary(label+" "+d, part)
                print("slope", label, d, "%+.9f" % part[0].slope)
        return out
    residual = assign(lambda k: comp[k][2])
    print("metric cases persistence B_only joint addition unrestricted gain wins/ties/losses")
    enough = all(sum(comp[key(r)][3] for r in core if r.day == d) >= 5
                 for d in cohort.MAIN)
    print("variable order support", "pass" if enough else "fail, descriptive only")
    if not stress:
        score("C", core)
        score("R", residual)
        score("M", assign(lambda k: comp[k][1]))
    else:
        test = model.forecast(residual)
        check_fits(test)
        observed = model.gain(test)
        draws = rearrange(events, by_b, cohort.MAIN, False)
        gains = np.array([model.gain(model.forecast(assign(lambda k: draws[k][i])))
                          for i in range(999)])
        passed = int((gains < observed-1e-12).sum())
        ties = int((abs(gains-observed) <= 1e-12).sum())
        print("R gain %.7f%%" % (100*observed), "strictly beat", passed,
              "ties", ties, "higher", 999-passed-ties)
        print("restricted gain min median max (%)",
              *(f"{x:.7f}" for x in np.percentile(gains*100, [0, 50, 100])))
        for d in cohort.MAIN:
            score("omit "+d, [r for r in residual if r.day != d])
        p, b, j, r, free = model.losses(test)
        improved = [model.gain(model.by_day(test, d)) > 0 for d in cohort.MAIN]
        print("all screens", bool(enough and observed >= .05 and all(improved)
                                  and r < min(p, b) and passed >= 950))
    print("independent augmented least squares agrees within 1e-8")


if __name__ == "__main__":
    mode = sys.argv[-1]
    if mode == "synthetic":
        synthetic()
    elif mode in {"support", "primary", "stress"}:
        parent, inputs = sys.argv[1:3]
        cohort, events, streams, by_b = source(parent, inputs)
        if mode == "support":
            rearrange(events, by_b, cohort.MAIN, True)
        else:
            study(inputs, cohort, events, streams, by_b, mode == "stress")
    else:
        raise ValueError("unknown check")
