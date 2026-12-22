"""Post-screen challenge to feasibility only. See ongoing-clock-plan.md."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from itertools import pairwise
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ongoing_search import CUTS, S, cues, direct, intervals, ns, trains

RADII = (0, S//10, 2*S, 12*S)


def pulses(path):
    by_tag = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["Focal"] and float(row["Focal"]) == 0 and int(row["Whale"]) > 1:
                name = "sw" + row["Date"][-2:] + "_" + row["Tag"][2:]
                ts = [ns(row["TsTo"])]
                for i in range(1, int(row["nClicks"])):
                    ts.append(ts[-1] + ns(row["ICI" + str(i)]))
                if len(ts) < 3 or any(a >= b for a, b in pairwise(ts)):
                    continue
                if name in CUTS:
                    cut, shift = CUTS[name]
                    if ts[0] < cut <= ts[-1]:
                        continue
                    if ts[0] >= cut:
                        ts = [t + shift for t in ts]
                by_tag[name].append(ts)
    return by_tag


def spaced(ends):
    ordered = sorted(ends)
    last, n, dp = -10**30, 0, [0]
    for j, t in enumerate(ordered):
        if t - last >= 10*S:
            n += 1
            last = t
        k = bisect_right(ordered, t - 10*S, 0, j)
        dp.append(max(dp[-1], dp[k] + 1))
    assert n == dp[-1]
    return n


def sweep(ends, seq, tag):
    left, right = intervals(seq, tag)
    limit = max(RADII)
    events = defaultdict(list)
    events[-limit], events[limit+1] = [], []
    for i, t in enumerate(ends):
        lo = bisect_left(right, t-limit)
        hi = bisect_right(left, t+limit)
        for j in range(lo, hi):
            events[max(-limit, left[j]-t)].append((i, True))
            events[min(limit, right[j]-t)+1].append((i, False))
    active, states = set(), []
    for a, b in pairwise(sorted(events)):
        for i, on in events[a]:
            assert (i in active) != on
            if on:
                active.add(i)
            else:
                active.remove(i)
        # Tag-wide shifts preserve the spacing between any two cues.
        closest = min(max(a, 0), b-1)
        states.append((abs(closest), spaced(ends[i] for i in active), closest))
    best = {}
    for radius in RADII:
        size, _, shift = max((n, -d, s) for d, n, s in states if d <= radius)
        assert spaced(t + shift for t in ends if direct(seq, tag, t+shift)[1]) == size
        best[radius] = size
    return best, states


def challenge(rows, seq, tag):
    groups = defaultdict(list)
    for ts in rows:
        t, end = ts[0], ts[-1]
        before = direct(seq, tag, t)[1]
        if before:
            groups["start"].append(end)
        if not direct(seq, tag, end)[1]:
            continue
        groups["end"].append(end)
        if before:
            groups["both"].append(end)
        j = bisect_left(seq, end)
        history = seq[j-6:j]
        if history[-1] < t:
            assert before
            groups["strict"].append(end)
        close = any(abs(a-b) <= 5_000_000 for a in history for b in ts)
        groups["close" if close else "retained"].append(end)
    return {k: (len(v), spaced(v)) for k, v in groups.items()}


def main(coda_path, click_path):
    by_tag = cues(coda_path)
    marks = trains(click_path, by_tag)
    raw = pulses(coda_path)
    results = defaultdict(Counter)
    totals = defaultdict(Counter)
    maxima = defaultdict(Counter)
    states = defaultdict(list)
    for tag, rows in sorted(by_tag.items()):
        assert rows == [(ts[0], ts[-1]) for ts in raw[tag]]
        best, feasible = sweep([end for _, end in rows], marks[tag], tag)
        day = tag[:-1]
        states[day].append(feasible)
        maxima[day].update(best)
        checks = challenge(raw[tag], marks[tag], tag)
        assert best[0] == checks.get("end", (0, 0))[1]
        for key, (n, k) in checks.items():
            totals[key][day] += n
            results[key][day] += k
        if best[max(RADII)]:
            print("tag", tag, *best.values(), "both", checks.get("both", (0, 0)),
                  "close", checks.get("close", (0, 0)))
    for key in ("end", "start", "both", "strict", "close", "retained"):
        print("history", key, totals[key].total(), results[key].total(),
              sum(k >= 5 for k in results[key].values()))
    assert totals["end"].total() == 49 and results["end"].total() == 25
    for r in RADII:
        nums = [c[r] for c in maxima.values()]
        print("envelope", r/S, sum(nums), sum(n > 0 for n in nums), sum(n >= 5 for n in nums))
    # Smallest common radius allowing >=5 on each date, with each tag
    # using one shift throughout. Counts change at finitely many endpoints.
    needs = []
    for day, lists in sorted(states.items()):
        options = sorted({d for v in lists for d, _, _ in v})
        for radius in options:
            k = sum(max(n for d, n, _ in v if d <= radius) for v in lists)
            if k >= 5:
                needs.append(radius)
                print("minimum", day, radius/S)
                break
    print("fourth date radius", sorted(needs)[3]/S if len(needs) >= 4 else "over 12 s")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
