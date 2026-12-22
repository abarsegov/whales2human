"""Post hoc isolated coincidences. Never infers a clock offset."""
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import accumulate
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ongoing_marks import MS, SHIFTS, cues, pulses, rec_keys, trains


def count(seq, rows, recs, width):
    tol = width * MS
    grid = sorted(SHIFTS)
    # Difference array, count each distinct time once within each shift.
    diff = [0] * (len(grid)+1)
    marks = sorted(set(seq))
    calls = sorted(t for row in rows for t in row)
    margin = max(grid) + tol
    for t in marks:
        lo = bisect_left(calls, t-margin)
        hi = bisect_right(calls, t+margin)
        last = 0
        for c in reversed(calls[lo:hi]):
            left = max(last, bisect_left(grid, t-c-tol))
            right = bisect_right(grid, t-c+tol)
            if right > left:
                diff[left] += 1
                diff[right] -= 1
                last = right
    curve = list(accumulate(diff))[:-1]

    # Reverse the join, from each click to nearby marks.
    nearby = [(c, marks[i:j]) for c in calls
              if (j := bisect_right(marks, c+margin)) > (i := bisect_left(marks, c-margin))]
    for shift, n in zip(grid, curve, strict=True):
        found = {m for c, options in nearby for m in options if abs(m-c-shift) <= tol}
        assert len(found) == n

    roles, used, matches = Counter(), set(), set()
    for ts, rec in zip(rows, recs, strict=True):
        for i, c in enumerate(ts):
            local = marks[bisect_left(marks, c-tol):bisect_right(marks, c+tol)]
            if local:
                used.add(rec)
                matches.update(local)
                position = "first" if i == 0 else "last" if i == len(ts)-1 else "inside"
                roles[position] += 1
    assert len(matches) == curve[grid.index(0)]
    return curve, len(used), roles


def summarize(width, label, curve):
    j = sorted(SHIFTS).index(0)
    nominal = curve[j]
    controls = curve[:j] + curve[j+1:]
    assert len(controls) == 982
    at_least = sum(n >= nominal for n in controls)
    print("stat", width, label, nominal, at_least, max(controls))
    return at_least


def main(path, click_path):
    by_tag = cues(path)
    data, recs = pulses(path), rec_keys(path)
    mark = trains(click_path, by_tag)
    j = sorted(SHIFTS).index(0)
    for width in (5, 3, 1):
        stats = {t: count(mark[t], data[t], recs[t], width) for t in by_tag}
        for t, (curve, nrec, positions) in sorted(stats.items()):
            if curve[j]:
                print("tag", width, t, curve[j], nrec, dict(positions))
        peak = list(map(max, zip(*(s[0] for s in stats.values()))))
        rank = summarize(width, "max", peak)
        enough = any(c[j] == peak[j] and n >= 2 for c, n, _ in stats.values())
        print("gate", width, peak[j] >= 3 and enough and rank < .05*982)
        for label in ("all", "no-April-1"):
            curves = [s[0] for t, s in stats.items() if label == "all" or t[:-1] != "sw15_091"]
            summarize(width, label, list(map(sum, zip(*curves))))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
