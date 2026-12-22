"""68e15cdc. python -I midpoint_transfer.py MIDPOINT.py S01.csv ROLES.csv INPUTS.sha256 MAY_DIR"""
from collections import Counter
from contextlib import redirect_stdout
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from itertools import pairwise
from pathlib import Path
from statistics import mean
import sys

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import midpoint_sensitivity as ms
from midpoint_scalar import decision
from midpoint_transfer_check import verify

DAYS = ("091", "097", "100", "103", "115", "133", "134")
MAY = ("140", "143")
ROLES = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
INVENTORY = "1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b"


def micro(s):
    return round(Decimal(str(s))*1000000)


def mapped(mp, roles, inventory, root):
    assert sha256(roles.read_bytes()).hexdigest() == ROLES
    assert sha256(inventory.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == INVENTORY
    calls, bad, counts = [], set(), Counter()
    def keep(row, rec, tagrole, t, truncated):
        if not t or not tagrole or truncated:
            bad.add(rec)
        if not t:
            counts["empty"] += 1
            return None
        counts["truncated"] += int(truncated)
        counts["neutral"] += int(not tagrole)
        return mp.Call(row, rec, tagrole, tuple(y-x for x, y in pairwise(t)), tuple(t))

    with roles.open(encoding="utf-8-sig", newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            tag = r["Tag"]
            if tag[2:5] not in DAYS:
                continue
            counts["S19A raw"] += 1
            if tag == "sw133b":
                assert not r["Focal"].strip()
                counts["sw133b"] += 1
                continue
            rec = r["REC"]
            assert rec.startswith(tag)
            role = int(float(r["Whale"])) if r["Whale"].strip() else 0
            if role <= 0 or not r["Focal"].strip() or float(r["Focal"]) != int(role == 1):
                role = 0
            n = int(r["nClicks"])
            t = [micro(r["TsTo"])] if n and r["TsTo"].strip() else []
            for j in range(1, min(n, 41)):
                gap = micro(r[f"ICI{j}"] or "0")
                if gap <= 0 or not t:
                    break
                t.append(t[-1]+gap)
            c = keep(f"S19A-{i}", rec, role, t, len(t) != n)
            if c is not None:
                calls.append(c)
    items = [line.split() for line in inventory.read_text().splitlines() if "  S04/" in line]
    assert len(items) == 27
    for digest, key in sorted(items):
        path = root/key
        assert sha256(path.read_bytes()).hexdigest() == digest
        rec = path.stem
        s = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            counts["S04 set aside files"] += 1
            continue
        rows, valid = [], False
        for j in range(1, s.nrows):
            v = s.row_values(j)
            counts["S04 raw remaining"] += 1
            role = {1: 1, 0: 2}.get(v[1], 0)
            n, t = int(v[0]), []
            for z in v[4:4+n]:
                if z == "" or (t and micro(z) <= t[-1]):
                    break
                t.append(micro(z))
            if role and len(t) == n >= 2:
                valid = True
            c = keep(f"{rec}-{j+1}", rec, role, t, len(t) != n)
            if c is not None:
                rows.append(c)
        if valid:
            calls.extend(rows)
        else:
            counts["no valid calls files"] += 1
    assert len(calls) == len({c.row for c in calls})
    print("mapping", dict(counts), "kept", len(calls), "flagged recordings", len({c.rec for c in calls}&bad))
    return calls, bad


def independent_windows(targets):
    selected, used = set(), set()
    for g in sorted(targets, key=lambda v: (v.b.rec, v.cutoff, v.b.row)):
        if g.a.row in used or g.b.row in used:
            continue
        selected.add(g)
        used.update((g.a.row, g.b.row))
    return selected


def summary(mp, label, scores, f, outcomes=None):
    if not scores:
        print(label, "unsupported 0")
        return
    if outcomes is None:
        outcomes = [g.y for g in scores]
    days = sorted({g.b.day for g in scores})
    def mae(model):
        return mean(mean(abs(y-f[g][model])/1000 for g, y in zip(scores, outcomes) if g.b.day == d)
                    for d in days)
    values = [mae(m) for m in ("history", "midpoint", "reverse", "repeat")]
    if len(scores) >= 30 and len(days) >= 4:
        state, gain = decision(mp, scores, f, outcomes)
        assert abs(values[0]-values[1]-gain) < 1e-8
    else:
        state = "unsupported"
    print(label, len(scores), len(days), *(round(v, 5) for v in values),
          round(values[0]-values[1], 5), state)


def run(source, csv_file, roles, inventory, root):
    mp, _, _ = ms.read(source, csv_file)
    with redirect_stdout(StringIO()):
        _, train = mp.opportunities(list(mp.read_calls(csv_file)))
    origdays = set(mp.DATES.values())
    assert set(mp.DATES).isdisjoint(DAYS+MAY)
    mp.DATES.update({k: ("S19A-" if k in DAYS else "S04-")+k for k in DAYS+MAY})
    calls, bad = mapped(mp, roles, inventory, root)
    assert {g.b.day for pool in train.values() for g in pool} == origdays
    assert origdays.isdisjoint(c.day for c in calls)
    targets, unused = mp.opportunities(calls)
    independent = independent_windows(targets)
    print("date tag mapped opportunities support before labels")
    for d in DAYS+MAY:
        group = [c for c in calls if c.tag[2:5] == d]
        n = Counter(c.tag for c in group if c.role == 1)
        tag = min(n, key=lambda t: (-n[t], t)) if n else "-"
        print(d, tag, len(group), sum(g.b.tag == tag for g in targets))
    out = StringIO()
    with redirect_stdout(out):
        scores, f = mp.evaluate(targets, train, False)
    print("separate reconstruction agreed", verify(calls, train, targets, f))
    print(out.getvalue().split("adjusted repetition")[0].rstrip())
    print("panel n dates history midpoint reverse repeat gain decision")
    summary(mp, "primary", scores, f)
    for name, filt in (("S19A", lambda g: g.b.tag[2:5] in DAYS),
                       ("S04", lambda g: g.b.tag[2:5] in MAY),
                       ("strictREC", lambda g: g.b.rec not in bad),
                       ("noReuse", lambda g: g in independent),
                       ("lead50", lambda g: .75*g.p-g.x >= 50000),
                       ("noReuseLead50", lambda g: g in independent and .75*g.p-g.x >= 50000)):
        summary(mp, name, [g for g in scores if filt(g)], f)
    if len(scores) >= 30 and len({g.b.day for g in scores}) >= 4:
        planted = [g.bound(g.y+f[g]["midpoint"]-f[g]["history"]) for g in scores]
        summary(mp, "fixed-panel full shift", scores, f, planted)
    else:
        print("fixed-panel sensitivity unsupported")
    print("row locators and errors only")
    print("date,B,A,k,status,history_abs_ms,midpoint_abs_ms")
    for g in targets:
        state = ("missing" if g.y is None else "late" if g.y > 500000 else
                 "no-donors" if g not in f else "scored")
        err = [round(abs(g.y-f[g][m])/1000, 6) if state == "scored" else "" for m in ("history", "midpoint")]
        print(g.b.day, g.b.row, g.a.row, g.k, state, *err, sep=",")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
