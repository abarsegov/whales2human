"""Run after roster.py. No post-cue depth or later annotation enters the decision."""
from collections import Counter, defaultdict
from itertools import groupby, product
from pathlib import Path
import sys

from fl64_issue_oracle import audit
from inputs import data, off, pressure, screen, s06

BREAK = {"sw091a": 6432, "sw078c": 16346}


def select(stream, isolate, first):
    # One previous distinct end suffices. All completions update history.
    prev = last = -float("inf")
    winners = []
    available = 0
    spent = 0
    for t, group in groupby(stream, key=lambda v: v[2]):
        for uid, _, _, accept, depth in group:
            if not accept or (isolate and prev > t - 30):
                continue
            available += int(depth)
            if (first and not depth) or t - last < 60:
                continue
            last = t
            spent += 1
            if depth:
                winners.append(uid)
        prev = t
    return tuple(winners), available, spent


def main(args):
    if not Path(__file__).with_name("roster.txt").exists():
        raise SystemExit("Run and verify roster.py first")
    paths, dates, rows, bad = data(args)
    cells = list(product((False, True), (True, False), (False, True)))
    totals = defaultdict(Counter)
    counts = defaultdict(Counter)
    diagnostics = Counter()
    agreements = 0
    for tag in sorted(rows):
        rec = pressure(paths[tag])
        boundary = BREAK.get(tag, -float("inf"))
        faults = s06.FAULTS.get(s06.tag_of(paths[tag]), [])
        streams = {False: [], True: []}
        for c in sorted(rows[tag], key=lambda x: (x.end, x.uid)):
            t = c.end
            accept = c.other and not off(tag, t)
            marked = c.uid in bad
            across = t - 30 < boundary <= t
            ok = current = False
            if accept:
                label, current = screen(rec, t)
                ok = label == "pass"
                diagnostics["candidates"] += 1
                diagnostics["depth_pass"] += ok
                diagnostics["marked"] += marked
                diagnostics["across"] += across
                diagnostics["range_changed"] += ok and not current
                diagnostics["near_repair"] += any(a - 1 <= t and b + 1 >= t - 30 for a, b in faults)
            streams[False].append((c.uid, c.start, t, accept, ok))
            streams[True].append((c.uid, c.start, t, accept and not marked and not across,
                                  ok and current))
        del rec
        for key in cells:
            strict, isolate, first = key
            stream = streams[strict]
            selected, ready, spent = select(stream, isolate, first)
            check, maximum = audit(stream, isolate, first)
            assert check == selected
            assert len(selected) <= maximum
            if first:
                assert len(selected) == maximum == spent
            agreements += 1
            totals[key].update(ready=ready, spent=spent)
            if selected:
                counts[key][dates[tag]] += len(selected)
    print("all candidates before isolation", " ".join(f"{k}={v}" for k, v in diagnostics.items()))
    print("prefix ID agreement", agreements, "latest-first maximum agreement", agreements // 2)
    print("screen prior order | eligible_before_spacing consumed issued dates | busiest count remaining dates")
    for key in cells:
        strict, isolate, first = key
        hist = counts[key]
        top = max(hist.values(), default=0)
        peak = ",".join(sorted(d for d in hist if hist[d] == top)) or "-"
        n = sum(hist.values())
        print("strict" if strict else "base", "yes" if isolate else "no",
              "depth" if first else "spacing", "|", totals[key]["ready"], totals[key]["spent"],
              n, len(hist), "|", peak, top, n - top, max(0, len(hist) - 1))
        print("  dates", " ".join(f"{d}={v}" for d, v in sorted(hist.items())) or "-")
    primary = counts[False, True, False]
    print("primary meets 20 cues on 4 dates", sum(primary.values()) >= 20 and len(primary) >= 4)


if __name__ == "__main__":
    main(sys.argv[1:])
