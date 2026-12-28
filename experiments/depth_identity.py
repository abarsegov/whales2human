"""DIA-02/03. Retain the original estimates unless the plan specifies an intersection."""
from collections import defaultdict
import csv
from datetime import datetime
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dia_gate import checks, compare, load_inputs, minus, recover, selected_edges, signature
from dsc_verify import trace
from dia_verify import verify, losses

predict = run_path(str(HERE/"depth-refresh/score.py"))["predict"]
CATEGORIES = ("singleton", "multiple", "overlap", "disjoint")


def classify(left, right):
    a, b = set(left), set(right)
    assert a and b and len(a) == len(left) and len(b) == len(right)
    if a == b:
        return "singleton" if len(a) == 1 else "multiple"
    return "overlap" if a & b else "disjoint"


def original(table, q):
    return table[q], table[minus(q)]


def score(now, old):
    p = predict(now, old, 120)
    y = Q(now["next_rate"])
    e = tuple((p[k]-y)**2 for k in ("F", "projected", "H", "M"))
    assert e == losses(now, old) and all(isinstance(v, Q) for v in e)
    return e


def means(row, near, keep):
    # Match the producer's order, units and formatting, including depth /500.
    w = np.mean([near[i][0] for i in sorted(keep)])
    d = np.mean([near[i][1] for i in sorted(keep)]) / 500
    return dict(row, neighbours_rate=f"{w:.4f}", neighbours_depth_m=f"{500*d:.1f}")


def measures(f, t, depth):
    out = {}
    for i, x in enumerate(f["whales"]):
        far = checks.range_before(x, t, True)
        if far is None:
            continue
        z = checks.move(x, depth, t-66, t-6, far)
        if np.isfinite(z[0]):
            assert np.isfinite(z[1])
            out[i] = z
    return out


def memberships(f, wanted, table, depth, challenge):
    targets = sorted({k for q in wanted for k in (q, minus(q))})
    traced = trace(checks, [f], targets)
    points = {}
    offsets = (-6, 0, 6) if challenge else (0,)
    for t in sorted({q[2]+d for q in targets for d in offsets}):
        points[t] = measures(f, t, depth)
    nearby = {}
    for q in targets:
        _, b, t = q
        for shift in offsets:
            available = points[t+shift]
            near = {i: z for i, z in available.items() if i != b and f["apart"][i, b]}
            nearby[q, shift] = b in available, near
            if shift:
                continue
            assert b in available and tuple(near) == traced[q]
            assert means(table[q], near, near) == table[q]
            v, d = available[b]
            assert (f"{v:.4f}", f"{500*(d/500):.1f}") == (table[q]["last_rate"], table[q]["depth_m"])
    return traced, nearby


def recover_all(cal, cache, receipt, challenge):
    info, table, pairs = load_inputs(cal)
    with open(receipt, newline="", encoding="utf-8-sig") as src:
        audit = list(csv.DictReader(src))
    assert [r["recording"] for r in audit] == list(info)
    assert sum(int(r["updates"]) for r in audit) == 257
    assignments, robust, common, errors = {}, {}, {}, {}
    for r in audit:
        name = r["recording"]
        wanted = [q for q in pairs if q[0] == name]
        assert int(r["updates"]) == len(wanted)
        if r["status"] != "pass":
            assert r["status"] in ("fail", "missing")
            continue
        fit, z, _ = info[name]
        dest = cache/(Path(name).stem+".npz")
        assert signature(dest) == (int(r["clicks"]), r["sha256_d_noise"])
        f = recover(dest, fit, z)
        result = compare(f, name, table, selected_edges(name))
        assert not any(result[2:5]) and result[:2] == (int(r["edges"]), int(r["rows"]))
        tr, near = memberships(f, wanted, table, z, challenge)
        for q in wanted:
            h = minus(q)
            left, right = tr[h], tr[q]
            assignments[q] = left, right
            errors[q] = score(*original(table, q))
            if not challenge:
                continue
            robust[q] = all(near[k, s][0] and tuple(near[k, s][1]) == tr[k]
                            for k in (q, h) for s in (-6, 0, 6))
            keep = set(left) & set(right)
            if keep:
                common[q] = score(*(means(table[k], near[k, 0][1], keep) for k in (q, h)))
                if left == right:
                    assert common[q] == errors[q]
    expected = {("AMAR705.20200503T153956Z.flac", 0, 240): ((1,), (1,)),
                ("AMAR705.20200503T155956Z.flac", 0, 300): ((1, 5), (2,))}
    for q in assignments.keys() & expected.keys():
        assert assignments[q] == expected[q]
    forced = verify(table, assignments)
    print("Exact recordings", len({q[0] for q in assignments}), "/52, pairs", len(errors),
          "/257, prior forced recovered", len(forced.keys() & assignments.keys()), "/32")
    print("Verified contributor sets and means, known May cases, graph bounds and exact loss formulas")
    raw = json.dumps([[q, *assignments[q]] for q in sorted(assignments)], separators=(",", ":"))
    print("Assignment fingerprint", sha256(raw.encode()).hexdigest())
    return table, pairs, assignments, errors, robust, common


def block_ids(days):
    codes = {}
    previous, group = None, 0
    for date in sorted(set(days)):
        day = datetime.strptime(date, "%Y%m%d")
        if previous is None or (day-previous).days > 1:
            group += 1
        codes[date] = group
        previous = day
    return codes


def average(values):
    return sum(values, Q(0))/len(values)


def daily(rows, dates):
    pool = defaultdict(list)
    for q in sorted(rows):
        pool[dates[q]].append(rows[q])
    return {d: tuple(average(col) for col in zip(*pool[d])) for d in sorted(pool)}


def display(label, rows, dates, blocks, detail=False):
    if not rows:
        print(label, "empty")
        return
    days = daily(rows, dates)
    e = tuple(average(col) for col in zip(*days.values()))
    f, p, h, m = e
    delta = p-f
    shown = np.array([[float(x) for x in v] for v in days.values()])
    rng = np.random.default_rng(178926)
    draws = rng.integers(len(days), size=(20000, len(days)))
    boot = shown[draws].mean(axis=1)
    gain = boot[:, 1]-boot[:, 0]
    interval = np.percentile(gain, [2.5, 97.5])
    assert p > 0 and np.all(boot[:, 1] > 0)
    pct = np.percentile(100*gain/boot[:, 1], [2.5, 97.5])
    diffs = {d: v[1]-v[0] for d, v in days.items()}
    contributions = defaultdict(list)
    for d, v in diffs.items():
        contributions[blocks[d]].append(v)
    lodo = [average([v for d, v in diffs.items() if d != drop]) for drop in days if len(days) > 1]
    block = average([average(v) for v in contributions.values()])
    print(label, "n/files/dates/blocks", len(rows), len({k[0] for k in rows}), len(days), len(contributions))
    print("  MSE F P H M", *(f"{float(z):.9f}" for z in e))
    print("  P-F", f"{float(delta):+.9f}", "95%", *(f"{z:+.9f}" for z in interval),
          "relative %", f"{float(100*delta/p):+.4f}", "95%", *(f"{z:+.4f}" for z in pct))
    print("  H-F M-F", f"{float(h-f):+.9f}", f"{float(m-f):+.9f}",
          "P-F wins ties losses", *(sum(np.sign(float(v)) == sign for v in diffs.values())
                                     for sign in (1, 0, -1)))
    print("  P-F block", f"{float(block):+.9f}", "date deletion range",
          *(["NA"] if not lodo else [f"{float(z):+.9f}" for z in (min(lodo), max(lodo))]))
    if detail:
        for day, v in diffs.items():
            print("   ", day, "n", sum(dates[q] == day for q in rows), "P-F", f"{float(v):+.9f}")
    return dict(delta=delta, lower=interval[0], relative=delta/p, history=h-f,
                deletion=min(lodo) if lodo else None, block=block, blocks=len(contributions))


def subset(errors, keys):
    return {k: errors[k] for k in sorted(keys)}


def totals(categories, errors, dates):
    # Additive decomposition uses full date denominators, even if a category is absent.
    days = daily(errors, dates)
    n = {day: sum(dates[q] == day for q in errors) for day in days}
    check = [Q(0), Q(0)]
    for g in CATEGORIES:
        rows = [q for q in errors if categories[q] == g]
        values = [sum(((errors[q][i]-errors[q][0])/n[dates[q]] for q in rows), Q(0))/len(n)
                  for i in (1, 3)]
        print("Contribution P-F M-F", g, *(f"{float(x):+.9f}" for x in values))
        check = [v+x for v, x in zip(check, values)]
    assert check == [average([a[i]-a[0] for a in days.values()]) for i in (1, 3)]


def run(mode, *args):
    assert mode in ("primary", "challenge")
    table, pairs, sets, errors, stable, common = recover_all(*args, mode == "challenge")
    dates = {q: table[q]["station_day"][3:] for q in pairs}
    blocks = block_ids(dates.values())
    categories = {q: classify(*ids) for q, ids in sets.items()}
    assert set(categories) == set(errors)
    keys = {g: {q for q, a in categories.items() if a == g} for g in CATEGORIES}
    assert sum(map(len, keys.values())) == len(sets)
    singles = subset(errors, keys["singleton"])
    print("Complete coverage", len(errors) == len(pairs))
    if not errors:
        print("No attribution")
        return
    if mode == "primary":
        display("Overall", errors, dates, blocks)
        for g in CATEGORIES:
            display(g, subset(errors, keys[g]), dates, blocks, g == "singleton")
        totals(categories, errors, dates)
        return
    assert common.keys() == (set(sets)-keys["disjoint"])
    whole = display("Primary", singles, dates, blocks)
    robust = display("Both shifts", subset(errors, [q for q in singles if stable[q]]), dates, blocks)
    outside = display("Without 3 May", subset(errors, [q for q in singles if dates[q] != "20200503"]),
                      dates, blocks)
    display("Any overlap, original", subset(errors, common), dates, blocks)
    fixed = display("Any overlap, shared tracks only", common, dates, blocks)
    display("Changed overlap, original", subset(errors, keys["overlap"]), dates, blocks)
    display("Changed overlap, shared tracks only", subset(common, keys["overlap"]), dates, blocks)
    tests = [whole, robust, outside, fixed]
    passed = (len(errors) == len(pairs) and all(t and t["delta"] > 0 for t in tests)
              and whole["blocks"] >= 8 and whole["relative"] >= Q(1, 100)
              and whole["lower"] > 0 and whole["history"] > 0
              and whole["deletion"] > 0 and whole["block"] > 0)
    print("Promising by all gates", bool(passed))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
