"""FL253. Shared time changes with an unrestricted origin for each bout."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offsets

RATES = (0, 2, 20)  # per thousand
K = 1000
E = K*offsets.MS     # error in scaled ticks


def choices(clicks, marks, e=E, limit=20):
    # Enumerate triples once at the largest rate. Restrict neighbours
    # by the discrepancy of adjacent gaps, rounded out to whole ticks.
    out = []
    for i, u in enumerate(clicks[:-2]):
        for j in range(i+1, len(clicks)-1):
            v = clicks[j]
            left = v-u
            a = (left*limit+2*e+K-1)//K
            right = [(w, (limit*(w-v)+2*e+K-1)//K) for w in clicks[j+1:]]
            for b, y in enumerate(marks):
                l = bisect_left(marks, y-left-a, 0, b)
                if l == b or marks[l] > y-left+a:
                    continue
                for w, margin in right:
                    r = bisect_left(marks, y+(w-v)-margin, b+1)
                    while r < len(marks) and marks[r] <= y+(w-v)+margin:
                        for h in range(l, bisect_right(marks, y-left+a, l, b)):
                            trip = ((u, K*(marks[h]-u)), (v, K*(y-v)), (w, K*(marks[r]-w)))
                            required = need(trip, e)
                            if required <= limit:
                                out.append((required, trip))
                        r += 1
    return out


def need(points, e):
    # Smallest integer per-thousand rate making all point pairs compatible.
    return max([0]+[(abs(b-a)-2*e+y-x-1)//(y-x)
                    for (x, a), (y, b) in combinations(points, 2)])


def best(chain, rate, e=E):
    # Each stage ends at the last listed click of a row, including skips.
    # State zero permits every offset. Other entries are interval unions.
    if not chain:
        return 0
    prev = chain[0][0]
    states = {}
    for start, end, options in chain:
        assert prev <= start < end
        new = defaultdict(list)
        pad = rate*(end-prev)
        for count, prior in states.items():
            new[count].extend((a-pad, b+pad) for a, b in prior)
        for required, trip in options:
            if required > rate:
                continue
            # First do the update from unrestricted count 0. For nonzero
            # histories restrict it by every incoming reachable component.
            t0, d0 = trip[0]
            # Skip components that cannot reach even the first match.
            for count, prior in [(0, [(d0-e, d0+e)]), *states.items()]:
                radius = e+rate*(t0-prev)
                j = bisect_left(prior, d0-radius, key=lambda p: p[1])
                while j < len(prior) and prior[j][0] <= d0+radius:
                    l, h = prior[j]
                    j += 1
                    now = prev
                    for t, delta in trip:
                        stretch = (t-now)*rate
                        l, h = max(l-stretch, delta-e), min(h+stretch, delta+e)
                        if l > h:
                            break
                        now = t
                    else:
                        extra = (end-now)*rate
                        new[count+1].append((l-extra, h+extra))
        states = {c: offsets.union(iv) for c, iv in new.items() if iv}
        prev = end
    return max(states, default=0)


def score(items, rate):
    bouts = defaultdict(list)
    for name, _, row in items:
        bouts[name].append(row)
    chains = []
    for rows in bouts.values():
        active = []
        for row in sorted(rows, key=lambda r: r[0]):
            for chain in active:
                if chain[-1][1] <= row[0]:
                    chain.append(row)
                    break
            else:
                active.append([row])
        chains.extend(active)
    independent = sum(any(q <= rate for q, _ in row[2]) for _, _, row in items)
    shared = sum(best(chain, rate) for chain in chains)
    assert shared <= independent <= len(items)
    return len(chains), shared, independent


def brute(calls, marks, rate, e):
    # On small cases enumerate even impossible assignments, then check
    # all pairs across all assigned marks, without propagating intervals.
    options = [[()]+[tuple((t, (z-t)*K) for t, z in zip(c, m))
                     for c in combinations(xs, 3) for m in combinations(marks, 3)]
               for xs in calls]
    top = 0
    for decision in product(*options):
        n = sum(map(bool, decision))
        if n <= top:
            continue
        pts = [p for selected in decision for p in selected]
        if all(abs(b-a) <= 2*e+rate*(y-x) for (x, a), (y, b) in combinations(pts, 2)):
            top = n
    return top


def fixtures():
    c = [[0, 100, 200], [500, 600, 700]]
    y = [12, 114, 216, 522, 624, 726]
    rows = [(x[0], x[-1], choices(x, y, 0)) for x in c]
    assert best(rows, 20, 0) == 2 and best(rows, 19, 0) == 0
    # Two disjoint patterns each have a translation but no shared one.
    marks = [0, 100, 200, 525, 625, 725]
    z = [(x[0], x[-1], choices(x, marks, K)) for x in c]
    assert best(z, 20, K) == 1
    rand = Random(253)
    for _ in range(24):
        c = [sorted(rand.sample(range(s, s+120), 4)) for s in (0, 200)]
        y = sorted(rand.sample(range(365), 5))
        e = K*rand.randint(2, 16)
        rows = [(x[0], x[-1], choices(x, y, e)) for x in c]
        for rate in RATES:
            assert best(rows, rate, e) == brute(c, y, rate, e)


def main(args):
    fixtures()
    cases, streams = offsets.read(*map(Path, args))
    print("side subset rows chains shared/free at 0 2 20 per thousand")
    for side in ["own", "other"]:
        items = []
        for name, robust, clicks in cases:
            tag = name[0] if side == "own" else ("b" if name[0] == "a" else "a")
            options = choices(clicks, streams[tag])
            items.append((name, robust, (clicks[0], clicks[-1], options)))
        for group in ["all", "robust", *sorted({r[0] for r in items})]:
            match = [r for r in items if group == "all" or r[0] == group
                     or (group == "robust" and r[1])]
            results = [score(match, rate) for rate in RATES]
            for column in zip(*results):
                assert sorted(column) == list(column)
            expected = (1, 10) if group in ("all", "a2872") else (0, 0)
            assert results[0][1:] == expected
            print(side, group, len(match), results[0][0],
                  *(f"{shared}/{free}" for _, shared, free in results))
    print("passed exact zero-rate ceilings, planted and brute-force checks")


if __name__ == "__main__":
    main(sys.argv[1:])
