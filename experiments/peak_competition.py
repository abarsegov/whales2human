"""Attribute missing scan peaks using the #1033 annotations for diagnosis only."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_alarms as a

MS = 60
TOL = 5*MS
SHIFTS = (-100, -50, 50, 100)


def first(c):
    return round(c.t_start*60000/10**9)


def local(dx, t, phase):
    lo = max(75*MS+1, t-2*TOL)
    c = lo+(phase-lo) % (10*MS)
    while c <= t+2*TOL and c+25*MS < len(dx):
        cut = 12*max(1., np.median(dx[c-75*MS:c-25*MS]))
        grid = np.arange(c-25*MS, c+25*MS+1)
        yield grid, dx[grid], cut, (abs(grid-t) <= TOL), (abs(grid-c) <= TOL)
        c += 10*MS


def match(parts, ignored=(), radius=3, drop_level=False, drop_others=False):
    out = set()
    for grid, peak, limit, protect, central in parts:
        if drop_others:
            keep = protect & central
        else:
            keep = np.ones(len(grid), bool)
            for k in ignored:
                if grid[0]-radius*MS <= k <= grid[-1]+radius*MS:
                    keep &= (abs(grid-k) > radius*MS) | protect
        pos = np.argmax(np.where(keep, peak, -1))
        if (keep[pos] and central[pos] and protect[pos] and
                peak[pos] >= (1 if drop_level else limit)):
            out.add(int(grid[pos]))
    return out


def evaluate(dx, calls, pairs, phase, b):
    cache = {c.row_id: list(local(dx, first(c), phase)) for c in calls}
    raw = {row: match(parts) for row, parts in cache.items()}
    peaks = sorted(set().union(*raw.values()))
    ids = a.matches(calls, peaks, b, 0)
    assert min(ids, default=0) >= 0
    seen = set(ids)
    assert len(seen) == len(peaks)
    ambiguous = {row for row, values in raw.items() if values and row not in seen}
    out = []
    for p in pairs:
        earlier, target = p.a, p.b
        ql = p.dl_db > 0
        interior = [round(t*60000/10**9) for t in earlier.ts[1:]]
        parts = cache[target.row_id]
        hit = target.row_id in seen
        row = dict(stem=p.stem, group=p.date_cl, win=p.window, id=id(p), ql=ql,
                   quiet=int((earlier.row_id if ql else target.row_id) in seen),
                   lead=int(earlier.row_id in seen), hit=int(hit), overlaps=p.overlapping,
                   contested=target.row_id in ambiguous,
                   protected=any(abs(k-first(target)) <= TOL for k in interior))
        modes = {"full": dict(drop_others=True, drop_level=True),
                 "peaks": dict(drop_others=True), "threshold": dict(drop_level=True)}
        for radius in (1, 3, 5):
            modes["width"+str(radius)] = dict(ignored=interior, radius=radius)
        for shift in SHIFTS:
            modes[str(shift)] = dict(ignored=[t+shift*MS for t in interior])
        for label, args in modes.items():
            row[label] = int(not hit and not row["contested"] and bool(match(parts, **args)))
        row["adv"] = row["width3"]-sum(row[str(s)] for s in SHIFTS)/len(SHIFTS)
        assert row["width3"] <= row["peaks"] <= row["full"]
        assert row["threshold"] <= row["full"]
        out.append(row)
    return out, len(ambiguous), len(seen)


def totals(rows):
    return {k: sum(x[k] for x in rows) for k in ("lead", "hit", "quiet", "contested", "protected",
            "width1", "width3", "width5", *map(str, SHIFTS), "peaks", "threshold", "full", "adv")}


def summary(rows, label):
    first_q = [x for x in rows if x["ql"]]
    second_q = [x for x in rows if not x["ql"]]
    a0, b0 = totals(first_q), totals(second_q)
    gap = a0["quiet"]/len(first_q)-b0["quiet"]/len(second_q)
    left = gap-b0["width3"]/len(second_q)
    low = min(sum(r["adv"] for r in second_q if r["group"] != g) for g in {r["group"] for r in rows})
    print(label, "QL n first second rescued", len(first_q), a0["lead"], a0["hit"], a0["width3"],
          "LQ n first second rescued", len(second_q), b0["lead"], b0["hit"], b0["width3"],
          "gap left min-net", *(round(x, 6) for x in (gap, left, low)))
    if label == "join":
        ok = (left <= gap/2 and low > 0 and b0["width3"] > max(b0[str(k)] for k in SHIFTS))
        print("explains most", ok)
    if label in ("join", "ctrl"):
        for name, sample in (("QL", first_q), ("LQ", second_q)):
            stat = totals(sample)
            print(label, name, " ".join(f"{k}={v}" for k, v in stat.items()))
            for overlap in (False, True):
                part = [r for r in sample if r["overlaps"] == overlap]
                if part:
                    acc = totals(part)
                    print(label, name, "overlap", overlap, "n hit recovered", len(part), acc["hit"], acc["width3"])
    return a0["quiet"], b0["quiet"]


def run(root, r, b):
    a.audit(root, r)
    calls, all_pairs = a.roster(root, r)
    by_key, results = defaultdict(list), defaultdict(list)
    n, ambiguous = Counter(), Counter()
    for p in all_pairs:
        if abs(p.dl_db) >= 6 and p.window in ("join", "ctrl"):
            by_key[p.stem].append(p)
    disjoint = {id(p) for p in r.disjoint_nearest(
        [p for pp in by_key.values() for p in pp if p.window == "join"])}
    for k, rows in calls.items():
        _, v = a.wave(root/"Remote"/(k+".WAV"))
        dx = np.abs(np.diff(v.astype(np.int32), prepend=np.int32(0)))
        for phase in (0, 5*MS):
            part, num, count = evaluate(dx, rows, by_key[k], phase, b)
            results[phase].extend(part)
            n[phase] += count
            ambiguous[phase] += num
        del v, dx
    for phase, rows in results.items():
        print("phase coverage contested", phase//MS, n[phase], ambiguous[phase])
        assert n[phase] == (1015 if phase else 1010)
        close = [r0 for r0 in rows if r0["win"] == "join"]
        ctrl = [r0 for r0 in rows if r0["win"] == "ctrl"]
        assert summary(close, "join") == ((27, 31) if phase else (26, 25))
        assert summary(ctrl, "ctrl") == ((90, 102) if phase else (88, 100))
        summary([r0 for r0 in close if r0["id"] in disjoint], "disjoint")
        for stem in ("CETI22-027", "CETI23-070"):
            summary([r0 for r0 in close if r0["stem"] != stem], "omit-"+stem)


if __name__ == "__main__":
    src, root, tag = map(Path, sys.argv[1:])
    r, b = a.modules(src, tag)
    run(root, r, b)
