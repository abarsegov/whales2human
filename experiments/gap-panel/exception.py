"""Locate exceptional substitutions by inverting the sample cells. See exception-plan.md."""

from collections import namedtuple
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
from types import ModuleType
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panels as p
from offsets import breaks, cells

PR = "7cda93e3c4a761d2c5c39233138016cbb1dd8779"
Interval = namedtuple("Interval", "lo left hi right")
ExceptionCell = namedtuple("ExceptionCell", "row interval reason values")


def original():
    # Use only the pinned, reviewed PR blobs and the same local metadata.
    for short, name in (("settings", "settings"), ("score", "pinned_dga")):
        rel = f"experiments/deep-coda-gap-attribution/{short}.py"
        data = subprocess.check_output(["git", "cat-file", "blob", f"{PR}:{rel}"], cwd=p.ROOT)
        mod = ModuleType(name)
        mod.__file__ = str(p.ROOT / rel)
        sys.modules[name] = mod
        exec(compile(data, rel, "exec"), mod.__dict__)
    return mod


def subset(i, x):
    return (i.lo < x or (i.left and x == i.lo)) and (x < i.hi or (i.right and x == i.hi))


def fmt(i):
    return ("[" if i.left else "(") + str(i.lo) + ", " + str(i.hi) + ("]" if i.right else ")")


def union(intervals):
    merged = []
    for v in sorted(intervals, key=lambda t: (t.lo, not t.left)):
        if merged:
            u = merged[-1]
            if v.lo < u.hi or (v.lo == u.hi and (v.left or u.right)):
                merged[-1] = Interval(u.lo, u.left, max(u.hi, v.hi),
                                      (u.right and u.hi >= v.hi) or (v.right and v.hi >= u.hi))
                continue
        merged.append(v)
    return merged


def trace_ok(x, i):
    return i >= 900 and i+600 < len(x) and np.isfinite(x[i-900:i+601]).all()


def invert(pair, cues, records):
    day, a, b, center, width = pair
    out = []
    for cue in cues[day]:
        tag = cue.tag
        recipient, sign = (b, -1) if tag == a else (a, 1)
        tc = F(cue.end, p.UNIT)
        duration = F(cue.end-cue.start, p.UNIT)
        cp, rp = records[tag].p, records[recipient].p
        on, off = p.WEAR[tag]
        if not (on <= tc-90 and tc+60 < off and 10*(tc+60) <= len(cp)-1):
            continue
        ic = round(10*tc)
        if not trace_ok(cp, ic) or cp[ic] < 5:
            continue
        t0 = tc + sign*center
        on, off = p.WEAR[recipient]
        # Inclusive lower bounds, exclusive wear end and inclusive repaired record end.
        start = max(t0-width, duration, F(on+90))
        stop = min(t0+width, F(off-60), F(len(rp)-1, 10)-60)
        if start > stop:
            continue
        for ir in range(round(10*start)-1, round(10*stop)+2):
            lower = F(2*ir-1, 20)
            upper = F(2*ir+1, 20)
            lo, hi = max(start, lower), min(stop, upper)
            left = lo != lower or ir % 2 == 0
            right = hi < off-60 and (hi != upper or ir % 2 == 0)
            if lo > hi or (lo == hi and not (left and right)):
                continue
            if not trace_ok(rp, ir) or rp[ir] < 5:
                continue
            sep = abs(cp[ic]-rp[ir])
            if sep < 10:
                continue
            caller = max(0., 2*cp[ic]-cp[ic-600])
            other = max(0., 2*rp[ir]-rp[ir-600])
            values = (sep-abs(caller-other), sep-abs(cp[ic+600]-other),
                      sep-abs(cp[ic+600]-rp[ir+600]), abs(cp[ic-600]-rp[ir-600])-sep)
            if values[2] < 10:
                continue
            reason = tuple(k for k in (0,1,3) if values[k] < 10)
            if not reason:
                continue
            offsets = (Interval(lo-t0, left, hi-t0, right) if sign > 0 else
                       Interval(t0-hi, right, t0-lo, left))
            out.append(ExceptionCell(cue.row, offsets, reason, values))
    return out


def scan_again(pair, cues, records, found):
    base = pair[3]*p.UNIT
    count = 0
    for point, _ in cells(breaks(pair, cues, records)):
        shift = F(point-base, p.UNIT)
        expected = sorted((v.row, v.reason) for v in found if subset(v.interval, shift))
        observed = []
        for r in p.windows(pair, point, cues, records):
            if r.closed and not (r.both and r.caller and r.before):
                observed.append((r.row, tuple(j for j, ok in ((0, r.both), (1, r.caller),
                                                               (3, r.before)) if not ok)))
        if sorted(observed) != expected:
            raise ValueError("sample inversion disagrees with sweep")
        count += 1
    return count


def main(csv, folder):
    cues, records = p.inputs(csv, folder)
    upstream = original()
    upstream.require_pin(csv, upstream.cfg.S19A)
    marked, _ = upstream.read_codas(csv)
    traces = upstream.read_records(folder)
    for pair in p.PAIRS:
        day, _, _, _, width = pair
        found = invert(pair, cues, records)
        count = scan_again(pair, cues, records, found)
        print(day, "checked", count, "sample cells with an exception", len(found))
        if not found:
            continue
        spans = union(v.interval for v in found)
        print("relative seconds", *(fmt(i) for i in spans))
        print("total width", str(sum(i.hi-i.lo for i in spans)),
              "singleton cells", sum(v.interval.lo == v.interval.hi for v in found))
        print("metrics in metres: both continued, caller recorded, observed, prior")
        print("reason indices 0 both continued, 1 caller recorded, 3 prior")
        checked = set()
        for v in found:
            i = v.interval
            print("row", v.row, "reason", v.reason, "offset", fmt(i))
            if i.lo == i.hi:
                print("tie only")
                continue
            grid = [F(x,10) for x in range(-10*width,10*width+1) if i.lo < F(x,10) < i.hi]
            print("strict interior tenth-second offsets", len(grid))
            mid = (i.lo+i.hi)/2
            for d in sorted(set([mid, F(-width), F(0), F(width)]+grid)):
                if (v.row, d) in checked:
                    continue
                checked.add((v.row,d))
                _, eligible = upstream.screens(marked, traces, float(d/width))
                key = day, v.row
                if key not in eligible:
                    if i.lo < d < i.hi:
                        raise ValueError("interior row missing")
                    print("PR", v.row, float(d), "not eligible")
                    continue
                clipped = upstream.scores({key:eligible[key]}, floor=True)[key]
                raw = upstream.scores({key:eligible[key]}, floor=False)[key]
                vector = [clipped[j] for j in (0,1,3,6)]
                if i.lo < d < i.hi:
                    if max(abs(u-w) for u,w in zip(vector,v.values)) > 1e-7:
                        raise ValueError("PR replay mismatch")
                    print("margin", *(f"{m-10:+.6f}" for m in vector))
                print("PR", v.row, f"{float(d):+.9f}", *(f"{m:+.6f}" for m in vector),
                      "unclipped", *(f"{raw[j]:+.6f}" for j in (0,1)))
    print("sample inversion and PR checks passed")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
