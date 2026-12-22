"""4bcc89d3: look for recorded wearer starts across existing annotation exports."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
import sys
from typing import NamedTuple

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pitch_forecast as pf
import pitch_late as pl

S81A = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TOL = D(".002")


class Mark(NamedTuple):
    tag: str
    rec: str
    role: int
    t: D
    clicks: tuple
    key: int | None


def mark(r):
    tag = (r.get("Tag") or r["REC"][:6])[2:]
    start = D(str(r["TsTo"]))
    assert start.is_finite()
    n = int(r["nClicks"])
    gaps = [D(str(r.get(f"ICI{k}") or 0)) for k in range(1, 5)]
    prefix = tuple(accumulate(gaps, initial=start)) if n >= 5 and min(gaps) > 0 else ()
    key = int(r["codaNUM2018"]) if r.get("codaNUM2018") else None
    return Mark(tag, r["REC"], int(r["Whale"]), start, prefix, key)


def load(csv19, book, csv01):
    for path, digest in ((csv19, pf.S19A), (book, S81A), (csv01, S01)):
        pf.verify(path, digest)
    with csv19.open(encoding="utf-8-sig", newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    all19 = {i: mark(r) for i, r in rows.items()}
    with csv01.open(encoding="utf-8-sig", newline="") as f:
        s01 = [mark(r) for r in csv.DictReader(f)]
    x = openpyxl.load_workbook(book, read_only=True, data_only=True)
    raw = x["AllCodas"].values
    header = next(raw)
    workbook = [dict(zip(header, row)) for row in raw]
    x.close()
    s81 = [mark(r) for r in workbook if r["codaNUM2018"] is not None]
    a, b = {m.key for m in s81}, {m.key for m in all19.values()}
    assert (len(a), len(b), len(a-b), len(b-a)) == (3948, 3933, 15, 0)
    print("keys S81A S19A workbookOnly", len(a), len(b), len(a-b))
    return rows, all19, {"S81A": s81, "S01": s01}


def targets(scores, folders, rows, original):
    out = {}
    index = 0
    for filename in sorted(pf.S06):
        tag = filename[5:9]
        lines = [(i, r) for i, r in rows.items() if original[i].tag == tag]
        path = next(d/filename for d in folders if (d/filename).exists())
        a = pf.loadmat(path, variable_names=["pitch"], squeeze_me=True)["pitch"]
        x = a[:min(len(a), pf.RELEASE.get(tag, 10**8)*10)-300]
        for tick, i in pf.select(lines, False)[0]:
            v, _ = pf.score(x, tick)
            if v is None:
                continue
            score = scores[index]
            index += 1
            t = D(tick)/10
            assert v[-1] == score["original"] and tag == score["tag"]
            seq = [m for m in original.values() if m.tag == tag]
            assert score["own"] == any(t <= m.t < t+12 and m.role == 1 for m in seq)
            assert score["covered"] == (t+12 <= max(m.t for m in seq if m.rec == original[i].rec))
            label = "known" if score["own"] else "inside" if score["covered"] else "beyond"
            out[i] = t, label, score
    assert len(out) == index == len(scores) == 487
    assert Counter(r[1] for r in out.values()) == dict(known=260, inside=179, beyond=48)
    return out


def inventory(marks):
    by = defaultdict(list)
    for m in marks:
        by[m.tag].append(m)
    return by


def check(view, data, original, cases):
    src = inventory(original.values())
    dst = inventory(data)
    supported = set()
    stats = defaultdict(Counter)
    for i, (t, label, _) in cases.items():
        a = original[i]
        g = stats[label]
        g["n"] += 1
        tag = a.tag
        assert len(a.clicks) == 5

        def close(m, other, offset):
            return (m.clicks and other.clicks and abs(m.t+offset-other.t) <= TOL and
                    all(abs(x+offset-y) <= TOL for x, y in zip(m.clicks, other.clicks)))

        def anchor(offset):
            cand = [b for b in dst[tag] if close(a, b, offset)]
            if len(cand) != 1:
                return None
            b, = cand
            if sum(bool(close(c, b, offset)) for c in src[tag]) != 1:
                return None
            return b

        for z in (-1, 1):
            g[str(z)] += int(anchor(z) is not None)
        b = anchor(0)
        ok = b is not None and (view != "S81A" or b.key == a.key)
        g["timing"] += int(ok)
        g["REC"] += int(ok and b.rec == a.rec)
        good = ok and b.role == a.role
        g["role"] += int(good)
        wear = [m for m in dst[tag] if m.role == 1]
        loose = [m for m in wear if t-TOL <= m.t < t+12+TOL]
        exact = [m for m in loose if t <= m.t < t+12]
        safe = [m for m in exact if t+TOL <= m.t <= t+12-TOL]
        g["expanded"] += bool(loose)
        g["raw"] += bool(exact)
        g["edge"] += bool(loose and not safe)
        g["guarded"] += bool(safe)
        g["onSupport"] += int(good and bool(safe))
        g["other"] += any(t <= m.t < t+12 and m.role != 1 for m in dst[tag])
        g["conflict"] += any(abs(z.t-m.t) <= TOL and z.role != 1 for m in safe for z in src[tag])
        if good and safe and label != "known":
            supported.add(i)
    keys = "n timing REC role -1 1 expanded raw guarded edge onSupport other conflict".split()
    print(view, *keys)
    for name in ("known", "inside", "beyond"):
        print(name, *(stats[name][k] for k in keys))
    return supported


def run(csv19, book, csv01, *folders):
    rows, original, exports = load(csv19, book, csv01)
    cases = targets(pl.rows_from(csv19, folders), folders, rows, original)
    changed = set.union(*(check(name, data, original, cases) for name, data in exports.items()))
    for name in ("inside", "beyond"):
        print("joint additions", name, sum(cases[i][1] == name for i in changed))
    pl.subset("remaining", [r for i, (t, label, r) in cases.items() if label != "known" and i not in changed])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
