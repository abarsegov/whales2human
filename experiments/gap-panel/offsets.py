"""All constant camera offsets, including individual ties. See GAP29-02 in plan.md."""

from collections import namedtuple
from fractions import Fraction
from math import isfinite
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import PAIRS, UNIT, TICK, Window, WEAR, inputs, windows, panel, limits


def breaks(pair, cues, records):
    day, a, b, central, margin = pair
    low, high = (central-margin)*UNIT, (central+margin)*UNIT
    points = {low, central*UNIT, high}
    for cue in cues[day]:
        caller, other, sign = (a, b, -1) if cue.tag == a else (b, a, 1)
        if not records[caller].valid(cue.end):
            continue
        track = records[other]
        # Coordinates are placed on the other wearer's elapsed-time axis.
        outside = (cue.end-cue.start, track.on+90*UNIT, track.off-60*UNIT, track.last-60*UNIT)
        for target in outside:
            d = sign*(target-cue.end)
            if low <= d <= high:
                points.add(d)
        left, right = sorted((cue.end+sign*low, cue.end+sign*high))
        tick = left//TICK*TICK + TICK//2
        while tick <= right:
            if tick >= left:
                points.add(sign*(tick-cue.end))
            tick += TICK
    return sorted(points)


def cells(points):
    for left, right in zip(points, points[1:]):
        yield left, "point"
        if (right-left) % 2:
            raise ArithmeticError("increase internal scale to represent midpoint exactly")
        yield (left+right)//2, "interval"
    yield points[-1], "point"


def independently(pair, delta, cues, records):
    # Rational times. Check each endpoint separately with Python's ties-to-even round.
    # Use actual slices, then substitute one measured endpoint at a time.
    day, a, b, _, _ = pair
    offset = Fraction(delta, UNIT)
    result = {}
    for cue in cues[day]:
        tag = cue.tag
        second = b if tag == a else a
        start = Fraction(cue.start, UNIT)
        end = Fraction(cue.end, UNIT)
        shift = -offset if tag == a else offset
        if start+shift < 0 or 10*(end+shift) > len(records[second].p)-1:
            continue
        samples = {}
        centers = {}
        for name, t in [(tag, end), (second, end+shift)]:
            low, high = WEAR[name]
            trace = records[name].p
            if not (low <= t-90 and t+60 < high and 10*(t+60) <= len(trace)-1):
                break
            i, j, k, last = [round(10*(t+h)) for h in (-90, -60, 0, 60)]
            if i < 0 or not np.all(np.isfinite(trace[i:last+1])):
                break
            centers[name] = k
            before, now, later = map(float, trace[[j,k,last]])
            samples[name] = (before, now, max(now + (now-before), 0.), later)
        if len(samples) < 2:
            continue
        u, v = samples[tag], samples[second]
        sep = abs(u[1]-v[1])
        if min(u[1],v[1]) < 5 or sep < 10:
            continue
        gaps = [[abs(x-y) for y in v[2:]] for x in u[2:]]
        change = mean(row[0]-row[1] for row in gaps)
        result[cue.row] = Window(cue.row, centers[a], centers[b], gaps[1][1] <= sep-10, change,
                                 gaps[0][0] <= sep-10, gaps[1][0] <= sep-10,
                                 abs(u[0]-v[0]) >= sep+10)
    return result


def compare(pair, d, cues, records):
    actual = windows(pair, d, cues, records)
    alt = independently(pair, d, cues, records)
    if len(actual) != len(alt):
        raise ValueError("coverage disagreement")
    for row in actual:
        ref = alt[row.row]
        if row[:4] != ref[:4] or row[5:] != ref[5:] or abs(row.share-ref.share) > 1e-8:
            raise ValueError("endpoint disagreement")
    for group in (actual, [r for r in actual if r.closed]):
        panel(group, 1500, check=True)


Report = namedtuple("Report", "offset kind n closed miss_pp miss_op miss_prior "
                    "size lo hi low_share high_share size_closed low_closed high_closed")


def at_offset(pair, d, kind, cues, records):
    rows = windows(pair, d, cues, records)
    closures = [r for r in rows if r.closed]
    a = panel(rows, 1500, check=False)
    b = panel(closures, 1500, check=False)
    def maybe(p):
        return limits(p) if p.size else (float("nan"), float("nan"))
    return Report(d, kind, len(rows), len(closures), sum(not r.both for r in closures),
                  sum(not r.caller for r in closures), sum(not r.before for r in closures),
                  a.size, a.lo, a.hi, *maybe(a), b.size, *maybe(b))


def scan(pair, cues, records):
    day, _, _, base, margin = pair
    events = breaks(pair, cues, records)
    stats = [at_offset(pair, d, k, cues, records) for d, k in cells(events)]
    to_check = {(base+k*margin)*UNIT for k in (-1,0,1)}
    print(day, "points intervals", len(events), len(events)-1)
    bounds = {}
    for metric in Report._fields[2:]:
        missing = [r for r in stats if not isfinite(getattr(r, metric))]
        if missing:
            print(metric, "incomplete coverage")
            to_check.add(missing[0].offset)
            continue
        x = min(stats, key=lambda r:getattr(r, metric))
        y = max(stats, key=lambda r:getattr(r, metric))
        to_check.update([x.offset, y.offset])
        low, high = getattr(x, metric), getattr(y, metric)
        bounds[metric] = low, high
        if isinstance(low, float):
            print(metric, f"{low:+.6f} {high:+.6f}")
        else:
            print(metric, low, high)
        if metric.startswith("miss") and high:
            print("witness", metric, str(Fraction(y.offset-base*UNIT, UNIT)), y.kind)
    for d in sorted(to_check):
        compare(pair, d, cues, records)
    print("rational and graph checks at", len(to_check), "offsets")
    return bounds


def main():
    cues, records = inputs(*map(Path, sys.argv[1:]))
    bounds = [scan(p, cues, records) for p in PAIRS]
    print("independent offsets by date")
    for metric in ("n","closed","miss_pp","miss_op","miss_prior","size","size_closed"):
        print(metric, *(sum(day[metric][i] for day in bounds) for i in (0,1)))
    print("selected closures", sum(day["lo"][0] for day in bounds),
          sum(day["hi"][1] for day in bounds))
    for sample in ("share","closed"):
        a, b = "low_"+sample, "high_"+sample
        if all(a in day and b in day for day in bounds):
            lo, hi = mean(day[a][0] for day in bounds), mean(day[b][1] for day in bounds)
            print("equal-date", sample, f"{lo:+.6f} {hi:+.6f}", "uniform positive", lo > 1e-8)
        else:
            print("equal-date", sample, "incomplete coverage")


if __name__ == "__main__":
    main()
