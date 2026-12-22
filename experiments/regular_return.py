"""Regular returns after nonfocal codas, see regular-return-plan.md."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from dataclasses import dataclass
from itertools import pairwise, product
from math import fsum
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ongoing_search import CUTS, MAX, MIN, S, cues, ns, trains
from ongoing_clock import pulses

MINUTE = 60*S


def wearer(path, fallback=False):
    by_tag = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not r["Focal"] or float(r["Focal"]) != 1 or int(r["Whale"]) != 1:
                continue
            name = "sw" + r["Date"][-2:] + "_" + r["Tag"][2:]
            if int(r["nClicks"]) > 41:
                # One 54-click wearer row with only 40 interval columns.
                assert name == "sw15_061b" and int(r["nClicks"]) == 54
                if fallback:
                    assert ns(r["Duration"]) > 0
                    by_tag[name].append(ns(r["TsTo"]) + ns(r["Duration"]))
                continue
            intervals = [ns(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
            if len(intervals) < 2 or min(intervals) <= 0:
                continue
            t = ns(r["TsTo"])
            end = t + sum(intervals)
            if name in CUTS:
                cut, shift = CUTS[name]
                if t < cut <= end:
                    continue
                if t >= cut:
                    end += shift
            by_tag[name].append(end)
    return by_tag


def regular(seq):
    run, starts, ends = 0, [], []
    for i, (a, b) in enumerate(pairwise(seq)):
        run = run + 1 if MIN <= b-a <= MAX else 0
        if run >= 5:
            starts.append(seq[i-4])
            ends.append(b)
    return starts, ends


def target(seq, starts, ends, t):
    j = bisect_right(ends, t+MINUTE)
    hit = j > 0 and starts[j-1] > t
    window = seq[bisect_right(seq, t):bisect_right(seq, t+MINUTE)]
    other = any(all(MIN <= b-a <= MAX for a, b in pairwise(window[i:i+6]))
                for i in range(len(window)-5))
    assert hit == other
    return hit


def count(x, t, width):
    return bisect_right(x, t) - bisect_right(x, t-width)


def close_click(seq, row, t):
    for c in row:
        j = bisect_left(seq, c-5_000_000)
        if j < len(seq) and seq[j] <= min(t, c+5_000_000):
            return True
    return False


@dataclass(frozen=True)
class Decision:
    tag: str
    issue: int
    previous: int
    band: int
    active: int
    own: bool
    exposed: bool
    shared: bool
    hit: bool


def decisions(tag, records, others, own, phase=0, cover=60, shift=0):
    bounds = [(0, 10**20)]
    if tag in CUTS:
        cut, jump = CUTS[tag]
        bounds = [(0, cut), (cut+jump, 10**20)]
    for lo, hi in bounds:
        seq = records[bisect_left(records, lo):bisect_left(records, hi)]
        starts, ends = regular(seq)
        if not ends:
            continue
        annotated = sorted((r[-1]+shift*S, r) for r in others
                           if lo <= r[0] and r[-1] < hi)
        times = [a for a, _ in annotated]
        self_times = sorted(t for t in own if lo <= t < hi)
        first = max(ends[0]+MINUTE, lo+90*S)
        grid = first + (phase*S-first) % MINUTE
        for t in range(grid, seq[-1] - cover*S + 1, MINUTE):
            k = bisect_right(ends, t)
            previous = ends[k-1]
            age = t - previous
            if age < MINUTE:
                continue
            band = min(5, (age//MINUTE).bit_length()-1)
            active = count(seq, t-30*S, MINUTE)
            start, stop = bisect_right(times, t-30*S), bisect_right(times, t)
            shared = shift == 0 and any(close_click(seq, r, t) for _, r in annotated[start:stop])
            yield Decision(tag, t, previous, band, int(active > 0) + int(active >= 6),
                           count(self_times, t, 30*S) > 0, stop > start, shared,
                           target(seq, starts, ends, t))


def sample(marks, calls, own, **opts):
    return [row for tag, seq in marks.items()
            for row in decisions(tag, seq, calls[tag], own[tag], **opts)]


def compare(label, rows, include_own=True):
    groups = defaultdict(list)
    for r in rows:
        groups[r.tag, r.band, r.own and include_own, r.active].append(r)
    by_day = defaultdict(list)
    retained, terms = [], defaultdict(list)
    for group in groups.values():
        e = [r for r in group if r.exposed]
        c = [r for r in group if not r.exposed]
        if not e or not c:
            continue
        retained.extend(group)
        day = e[0].tag[:-1]
        pe, pc = (fmean(r.hit for r in arm) for arm in (e, c))
        by_day[day].append((len(e), pc, pe))
        # Estimate again by weighting control rows by the arm size ratio.
        terms[day].extend((r.hit*len(e)/len(c) if not r.exposed else -int(r.hit))
                          for r in group)
    scores, exposed, blank = [], [], []
    for d, tuples in sorted(by_day.items()):
        n = sum(x for x, _, _ in tuples)
        pc = fsum(w*x for w, x, _ in tuples)/n
        pe = fsum(w*x for w, _, x in tuples)/n
        delta = pc-pe
        assert abs(delta - fsum(terms[d])/n) < 1e-12
        scores.append(delta)
        blank.append(pc)
        exposed.append(pe)
        if label == "primary":
            print("date", d, n, len(tuples), pc, pe, delta)
    if not scores:
        print("no comparison", label)
        return None
    number = len(scores)
    diff = fmean(scores)
    tail = sum(fsum(s*x for s, x in zip(signs, scores)) >= fsum(scores)-1e-12
               for signs in product((-1, 1), repeat=number))
    omissions = [fmean(scores[:i]+scores[i+1:]) for i in range(number)] if number > 1 else []
    print("flow", label, len(rows), sum(r.exposed for r in rows),
          sum(map(len, by_day.values())), end=" ")
    for flag in (True, False):
        arm = [r for r in retained if r.exposed == flag]
        print(len(arm), sum(r.hit for r in arm), sum(not r.hit for r in arm),
              len({(r.tag, r.previous) for r in arm}), end=" ")
    print()
    supported = (sum(r.exposed for r in retained) >= 20 and number >= 4
                 and sum(r.hit for r in retained) >= 10
                 and sum(abs(x) > 1e-12 for x in scores) >= 3)
    passed = (supported and diff >= .05 and min(omissions) > 0 and tail/2**number <= .05)
    print("risk", label, number, fmean(blank), fmean(exposed), diff,
          sum(x > 1e-12 for x in scores), tail, 2**number,
          min(omissions, default=None), max(omissions, default=None), supported, passed)
    return diff, supported, passed


def synthetic():
    assert regular([i*MIN for i in range(6)]) == ([0], [5*MIN])
    assert regular([i*MAX for i in range(6)]) == ([0], [5*MAX])
    assert regular([i*(MAX+1) for i in range(7)]) == ([], [])
    t = 120*S
    at_end = [t+MINUTE-i*S for i in reversed(range(6))]
    assert target(at_end, *regular(at_end), t)
    at_start = [t+i*S for i in range(6)]
    assert not target(at_start, *regular(at_start), t)
    initial = [i*S for i in range(55, 61)]
    seq = initial + at_end
    xs = list(decisions("test", seq, [[t-30*S], [t]], [t-30*S]))
    assert len(xs) == 1 and xs[0].issue == t and xs[0].exposed and xs[0].hit
    assert xs[0].active == 2 and not xs[0].own and xs[0].band == 0
    assert not list(decisions("test", seq[:-1], [], []))
    print("synthetic checks passed")


def main(path, click_path):
    eligible, calls, own = cues(path), pulses(path), wearer(path)
    for tag, rows in eligible.items():
        assert rows == [(r[0], r[-1]) for r in calls[tag]]
    marks = trains(click_path, eligible)
    rows = sample(marks, calls, own)
    primary = compare("primary", rows)
    others = []
    for shift in (-300, -120, 120, 300):
        shifted = sample(marks, calls, own, shift=shift)
        assert [(r.tag, r.issue, r.hit) for r in shifted] == [(r.tag, r.issue, r.hit) for r in rows]
        others.append(compare(f"shift{shift:+}", shifted))
    compare("origin30", sample(marks, calls, own, phase=30))
    compare("edge300", sample(marks, calls, own, cover=300))
    compare("no-jumps", [r for r in rows if r.tag not in CUTS])
    compare("no-near", [r for r in rows if not r.shared])
    compare("no-own-control", rows, False)
    alt = sample(marks, calls, wearer(path, fallback=True))
    print("changed wearer flags", sum(r.own != q.own for r, q in zip(rows, alt, strict=True)))
    compare("span-fallback", alt)
    specific = all(x is not None and x[1] for x in others)
    print("shift support", specific)
    if not primary or not primary[1] or not specific:
        verdict = "inconclusive"
    elif primary[2] and all(primary[0] > x[0] for x in others):
        verdict = "candidate"
    else:
        verdict = "retire"
    print("decision", verdict)


if __name__ == "__main__":
    synthetic()
    if len(sys.argv) > 1:
        main(*map(Path, sys.argv[1:]))
