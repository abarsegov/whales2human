"""Partition return gains retrospectively using worksheet coincidences."""
from collections import defaultdict
from functools import lru_cache
from itertools import permutations
from math import factorial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acoustic_return as w
import xlrd

e, MS = w.e, w.MS
A, B, OTHER, UNMATCHED, AMBIG = 1, 2, 4, 8, 16
ALL = 31
NAMES = {A:"nonfocal", B:"focal", OTHER:"interior", UNMATCHED:"unmatched", AMBIG:"ambiguous"}


def mark_type(peak, calls):
    kinds = set()
    for c in calls:
        if abs(c.t-peak) <= e.TOL:
            kinds.add(A if c.role == 0 else B)
        if any(abs(peak-t) <= e.TOL for t in c.times[1:]):
            kinds.add(OTHER)
    return next(iter(kinds)) if len(kinds) == 1 else AMBIG if kinds else UNMATCHED


def day_score(blocks, phase, day):
    total = sum(row.hit for _, rows in blocks for row, _ in rows)
    @lru_cache(None)
    def cost(key, mode):
        result = 0.
        for clip, rows in blocks:
            if key is not None and key != clip:
                continue
            hit, weights = [], []
            for row, seen in rows:
                active = (row.cue if mode == "original" else
                          row.cue and seen if mode == "common" else
                          row.cue or seen if mode == "either" else
                          seen & mode)
                hit.append(row.hit)
                weights.append(row.weights[2]*(1.5 if active else 1))
            result += w.loss(hit, weights)
        return result/total

    def gain(mode):
        return cost(None, 0)-cost(None, mode)

    expected = {0: [.0551306, .0021719], 300: [.0470421, .0021719]}
    j = 0 if day == "2018-05-20" else 1
    assert abs(gain(ALL)-expected[phase][j]) < 1e-7
    assert round(gain("original"), 5) == [.03793, -.01046][j]
    print("grid date hits original blind", phase//MS, day, total, round(gain("original"), 7),
          round(gain(ALL), 7))
    contrib = defaultdict(float)
    for order in permutations(NAMES):
        subset = 0
        for flag in order:
            contrib[flag] += (gain(subset | flag)-gain(subset))/factorial(len(order))
            subset |= flag
    assert abs(sum(contrib.values())-gain(ALL)) < 1e-10
    flat = [z for _, rows in blocks for z in rows]
    for flag, label in NAMES.items():
        active = [row for row, seen in flat if seen & flag]
        print(label, len(active), sum(row.hit for row in active), "alone without contribution",
              *(round(x, 7) for x in [gain(flag), gain(ALL ^ flag), contrib[flag]]))
    print("mixed", sum(seen.bit_count()>1 for row, seen in flat))
    for a, b, label in [(1, 1, "common"), (1, 0, "removed"), (0, 1, "added")]:
        keep = [row for row, seen in flat if bool(row.cue) == a and bool(seen) == b]
        print(label, len(keep), sum(row.hit for row in keep))
    removed = (gain("common")-gain("original")+gain(ALL)-gain("either"))/2
    added = (gain("either")-gain("original")+gain(ALL)-gain("common"))/2
    assert abs(removed+added-(gain(ALL)-gain("original"))) < 1e-10
    print("change due to removed and added", round(removed, 7), round(added, 7))
    pieces = {k: cost(k, 0)-cost(k, ALL) for k in sorted({k for k, rows in blocks})}
    assert abs(sum(pieces.values())-gain(ALL)) < 1e-10
    top = max(pieces, key=pieces.get)
    bottom = min(pieces, key=pieces.get)
    print("top bottom", top, round(pieces[top], 7), bottom, round(pieces[bottom], 7), flush=True)


def run(info, root, sets, phase):
    alarm = w.alerts(info, root, phase)["any"]
    byday = defaultdict(list)
    for key, (groups, starts) in sets.items():
        sheet = xlrd.open_workbook(str(info[3][key].with_suffix(".xls"))).sheet_by_index(0)
        calls = []
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            assert r[1] in (0., 1.)
            marks = tuple(round(e.HZ*t) for t in r[4:] if t != "")
            calls.append(info[0]["Mark"](key, i+1, r[1], marks))
        classified = [(k, mark_type(k, calls)) for k in alarm[key][0]]
        for step, group in groups.items():
            data = []
            for row in group:
                t = starts[row.row]+step*200*MS
                seen = 0
                for k, flag in classified:
                    if 200*MS <= t-k < 800*MS:
                        seen |= flag
                data.append((row, seen))
            byday[info[4][key]].append((key, data))
    for day, blocks in sorted(byday.items()):
        day_score(blocks, phase, day)


if __name__ == "__main__":
    score, manifest, script, *paths = map(Path, sys.argv[1:])
    root = paths[0] if len(paths) == 1 else e.ea.Source(*paths)
    info = e.inventory(script, root, score, manifest)
    grouped = w.roster(info, root, score.with_name("files.sha256"))
    for phase in (0, 5*MS):
        run(info, root, grouped, phase)
