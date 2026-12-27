"""ECS-01. Outside openings at 200 ms, before scoring any prediction."""
import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import log1p
from pathlib import Path
import sys
from typing import NamedTuple

import xlrd
from gqa_benchmark import DIGEST, TAGS
from rmx_forecast import GROUPS, LABELS, history

CUT = F(1, 5)
END = F(1, 2)
MAY = {"140a": "May20", "140b": "May20", "143a": "May23"}
DAYS = tuple(t for t in TAGS if t in LABELS)
DATES = (*GROUPS, "May20", "May23")


class Row(NamedTuple):
    t: F
    who: int
    rec: str
    clicks: tuple


class Trial(NamedTuple):
    tag: str
    group: str
    y: int
    x: tuple
    gap: F
    shared: bool


def read_csv(path):
    assert sha256(Path(path).read_bytes()).hexdigest() == DIGEST
    groups = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["Tag"][2:]
            if tag not in DAYS:
                continue
            t = F(r["TsTo"])
            marks = [t]
            for i in range(1, 41):
                try:
                    gap = F(r["ICI"+str(i)])
                except (ValueError, ZeroDivisionError):
                    break
                if gap <= 0:
                    break
                marks.append(marks[-1]+gap)
            who = {"0.0": 0, "1.0": 1}.get(r["Focal"], -1)
            groups[tag].append(Row(t, who, r["REC"], tuple(marks)))
    assert set(groups) == set(DAYS)
    return [(t, groups[t]) for t in DAYS]


def may_sheets(root):
    root = Path(root)
    manifest = Path(__file__).with_name("inputs.sha256")
    sheets = []
    checked = 0
    for line in manifest.read_text().splitlines():
        if " S04/" not in line:
            continue
        digest, name = line.split()
        f = root/name
        assert sha256(f.read_bytes()).hexdigest() == digest
        checked += 1
        sh = xlrd.open_workbook(str(f)).sheet_by_index(0)
        if set(sh.col_values(1)[1:])-{0, 1} or f.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        rows = []
        for i in range(1, sh.nrows):
            ts = tuple(F(round(x*60000), 60000) for x in sh.row_values(i)[4:] if x != "")
            assert ts and all(x < y for x, y in zip(ts, ts[1:]))
            rows.append(Row(ts[0], int(sh.cell_value(i, 1)), f.stem, ts))
        sheets.append((f.stem[2:6], rows))
    assert (checked, len(sheets), sum(len(v) for _, v in sheets),
            sum(r.who for _, v in sheets for r in v)) == (27, 17, 399, 228)
    return sheets


def features(prev, row, earlier):
    # Earlier series in the same history block supply context. A shared
    # pulse screen can look farther back within the tag or sheet.
    cut = row.t+CUT
    x = history([(r.t, r.who) for r in prev], row.t)
    for role in (0, 1):
        pulses = [p for r in prev if r.who == role for p in r.clicks if p <= cut]
        age = min(60, cut-max(pulses)) if pulses else 60
        x += (log1p(age), log1p(sum(p > cut-1 for p in pulses)), log1p(sum(p > cut-3 for p in pulses)))
    gap = row.clicks[1]-row.t if len(row.clicks) >= 2 and row.clicks[1] <= cut else F(0)
    shared = False
    if gap:
        ix = bisect_right(earlier, cut)
        left = bisect_right(earlier, row.t+gap+F(1, 500), 0, ix)
        shared = bool(left and earlier[left-1] >= row.t+gap-F(1, 500))
    return x, gap, shared


def trials(tag, rows, audit=False):
    rows = sorted(rows, key=lambda r: r.t)
    freq = Counter(r.t for r in rows)
    prev = []
    earlier = []
    anchors = 0
    cases = []
    group = LABELS[tag] if tag in LABELS else MAY[tag]
    for i, r in enumerate(rows):
        good = freq[r.t] == 1 and r.who >= 0
        if not good or (prev and (prev[-1].rec != r.rec or r.t-prev[-1].t > 10)):
            prev = []
        if good and r.who == 0:
            anchors += 1
            cut = r.t+CUT
            if i+1 == len(rows) or rows[i+1].t > cut:
                x, gap, shared = features(prev, r, earlier)
                if audit:
                    def clip(z):
                        return z._replace(clicks=tuple(p for p in z.clicks if p <= cut))
                    assert (x, gap, shared) == features([clip(z) for z in prev], clip(r),
                                                       earlier[:bisect_right(earlier, cut)])
                y = 0
                for s in rows[i+1:]:
                    if s.t > r.t+END:
                        break
                    if s.rec == r.rec and s.who == 1:
                        assert s.t > cut
                        y = 1
                        break
                cases.append(Trial(tag, group, y, x, gap, shared))
        if good:
            prev.append(r)
        # No trigger at a tied start. Only future triggers can use the pulses.
        earlier.extend(r.clicks)
        earlier.sort()
    return anchors, cases


def stats(cases):
    return len(cases), sum(t.gap > 0 for t in cases), sum(t.y for t in cases), sum(t.y for t in cases if t.gap)


def panel(path, root, audit=False):
    counts = {tag: [0]*5 for tag in (*DAYS, *MAY)}
    all_cases = []
    for tag, rows in read_csv(path)+may_sheets(root):
        anchors, cases = trials(tag, rows, audit)
        counts[tag] = [a+b for a, b in zip(counts[tag], (anchors, *stats(cases)))]
        all_cases.extend(cases)
    return all_cases, {k: tuple(v) for k, v in counts.items()}


def report(path, root):
    from ecs_check import reference
    cases, counts = panel(path, root, True)
    check = reference(path, root)
    assert counts == check, {k: (v, check.get(k)) for k, v in counts.items() if v != check.get(k)}
    print("pinned S19A, May sheets checked/retained 27/17 May marks/wearer 399/228")
    print("tag anchors eligible early2 target target_with_early2")
    for tag, values in counts.items():
        print(tag, *values)
    print("group eligible early2 target target_with_early2 support")
    for g in DATES:
        n, second, y, both = stats([t for t in cases if t.group == g])
        print(g, n, second, y, both, min(second, n-second, y) >= 5)
    for name, subset in (("S19A", DAYS), ("S04", MAY)):
        z = [t for t in cases if t.tag in subset]
        a = sum(counts[k][0] for k in subset)
        print(name, "anchors excluded eligible early2 target target_with_early2", a, a-len(z), *stats(z))
    print("PASS independent trigger counts and truncation of future click lists")


if __name__ == "__main__":
    report(*sys.argv[1:])
