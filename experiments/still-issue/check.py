"""Post-result pressure index and ordering checks, governed by check-plan.md."""
import math
import sys
from collections import Counter
from itertools import product

from inputs import data, off, pressure, screen, s06
from issue import BREAK, select


def patched_indices(path, fs):
    patched = set()
    wide = round(fs)
    for a, b in s06.FAULTS.get(s06.tag_of(path), []):
        patched.update(range(max(0, round(a * fs) - wide), round(b * fs) + wide + 1))
    return patched


def touched_at(t, fs, patched):
    grid = range(math.ceil(t - 30 - 1e-12), math.floor(t) + 1)
    k = math.floor(t * fs)
    hits = ({math.floor(j * fs) for j in grid} | {k}) & patched
    later = False
    for i in hits:
        right = i + 1
        while right in patched:
            right += 1
        later |= right > k
    return bool(hits), later


def main(args):
    paths, dates, rows, bad = data(args)
    cells = list(product((False, True), (True, False), (False, True)))
    diff = {key: Counter() for key in cells}
    total = Counter()
    why = Counter()
    for tag in sorted(rows):
        rec = pressure(paths[tag])
        fs = rec[1]
        patched = patched_indices(paths[tag], fs)
        boundary = BREAK.get(tag, -float("inf"))
        streams = {k: [] for k in product((False, True), repeat=2)}
        for x in sorted(rows[tag], key=lambda c: (c.end, c.uid)):
            t = x.end
            accept = x.other and not off(tag, t)
            touch = ok = current = False
            if accept:
                label, current = screen(rec, t)
                ok = label == "pass"
                touch, later = touched_at(t, fs, patched)
                total["touch"] += touch
                total["later"] += later
                total["touch_pass"] += touch and ok
            clean = accept and x.uid not in bad and not (t - 30 < boundary <= t)
            for (strict, drop), st in streams.items():
                st.append((x.uid, x.start, t, clean if strict else accept,
                           ok and (not strict or current) and not (drop and touch)))
        for key in cells:
            strict, isolate, first = key
            a, b = [set(select(streams[strict, drop], isolate, first)[0]) for drop in (False, True)]
            diff[key].update(kept=len(a), lost=len(a-b), added=len(b-a))
        # Order diagnostic only. Future coverage and band are read on the reference roster.
        last = -math.inf
        before = {}
        same_order = set()
        for x in sorted(rows[tag], key=lambda c: (c.start, c.end)):
            t = x.end
            if not x.other or off(tag, t) or t - last < 60:
                continue
            last = t
            before[x.uid] = screen(rec, t, future=True)[0]
            if screen(rec, t)[0] == "pass":
                same_order.add(x.uid)
        ref = {k for k, v in before.items() if v == "pass"}
        why.update(before[k] for k in same_order - ref)
        new_order = set(select(streams[False, False], False, False)[0])
        total.update(reference=len(ref), start_order=len(same_order), end_order=len(new_order),
                     depth_lost=len(ref - same_order), depth_added=len(same_order - ref),
                     order_lost=len(same_order - new_order), order_added=len(new_order - same_order))
        del rec
    print(" ".join(f"{k}={v}" for k, v in total.items()))
    print("new past-only passes by previous reason", sorted(why.items()))
    print("strict isolate depth_first | original lost added when masking repaired depths")
    for key, c in diff.items():
        print(*(int(v) for v in key), "|", c["kept"], c["lost"], c["added"])


if __name__ == "__main__":
    main(sys.argv[1:])
