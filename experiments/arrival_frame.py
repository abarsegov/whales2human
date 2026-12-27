"""AF3748-01. Run with the pinned chase-side score.py and S299R CSV."""
from dataclasses import replace
from hashlib import sha256
from itertools import product
from math import atan2, cos, degrees, dist, hypot, isfinite, radians, sin
from pathlib import Path
import runpy
from statistics import mean
import sys
from types import SimpleNamespace as Bag

SOURCE = "9172212b306578352362f681afb36b029042cfd46c3971a3b9e6758bc97b807d"
SWITCHES = {42681, 46702, 61572, 62261}
FRAMES = ("II", "IE", "EI", "EE")  # position then heading (I issue, E estimated arrival)


def load(name):
    if sha256(Path(name).read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Use the pinned score.py, LF endings")
    return Bag(**runpy.run_path(name))


def lateral(b, a, h):
    if not a:
        return float("nan")
    # Check against the original two-component implementation below.
    north = 6371000 * radians(a.lat - b.lat)
    east = 6371000 * radians(a.lon - b.lon) * cos(radians((a.lat + b.lat) / 2))
    return hypot(north, east) * sin(atan2(east, north) - radians(h))


def sgn(x):
    return int(x > 2000) - int(x < -2000)


def eligible(rows, when):
    return next((x for x in reversed(rows) if 0 <= when - x.start <= 180000), None)


def panel(sc, tracks, day, shift):
    calls, grades = sc.run(tracks, day, offset=shift)
    selected = [c for c in calls.values() if c.buzz]
    lo, hi, _ = (n * 1000 for n in sc.WINDOW[day])
    marks = {}
    for tag in (day + "a", day + "b"):
        dt = 1000 * shift if tag.endswith("b") else 0
        marks[tag] = [replace(m, start=m.start + dt, end=m.end + dt)
                      for m in tracks[tag] if lo <= m.start + dt < hi]
    cases = []
    for c in selected:
        if c.key not in grades:
            continue
        other = marks[day + ("b" if c.tag.endswith("a") else "a")]
        a = next(m for m in other if m.key == c.source)
        rc = next((m for m in reversed(other) if m.start < a.start and not m.buzz), None)
        b = marks[c.tag]
        i = next(m for m in b if m.key == c.key)
        prior = [m for m in b if m.start < i.start]
        start = eligible(prior, a.start)
        if start is None:
            continue
        slant = hypot(*sc.vector(start, a), start.depth - a.depth)
        if not isfinite(slant):
            continue
        when = a.end + slant / 1.5  # metres to milliseconds
        e = eligible(prior, when)
        if e is None or not sc.valid(e) or not sc.side(e, a):
            continue
        cases.append(Bag(i=i, e=e, a=a, rc=rc, grade=grades[c.key],
                         age=(when - e.start) / 1000, initial=c.site, early=sc.side(e, a)))
    return len(selected), sum(c.key in grades for c in selected), cases


def compute(sc, r):
    markers = {"I": r.i, "E": r.e}
    r.side, r.margin = {}, {}
    for f, src in product(FRAMES, ("buzz", "ordinary")):
        pos, heading = markers[f[0]], markers[f[1]].h
        a = r.a if src == "buzz" else r.rc
        x = lateral(pos, a, heading)
        check = sc.side(replace(pos, h=heading), a) if a else 0
        if sgn(x) != check:
            raise RuntimeError("Bearing cross-check failed")
        r.side[f, src] = check
        r.margin[f, src] = x
    if (r.side["II", "buzz"], r.side["EE", "buzz"]) != (r.initial, r.early):
        raise RuntimeError("Reference frame mismatch")
    r.flip = r.initial != r.early


def saving(sc, r, frame):
    pred = r.grade.call.predictions()[0]
    error = sc.wrap(r.grade.actual - pred)
    return abs(error) - abs(sc.wrap(error - 10 * r.side[frame, "buzz"]))


def detail(sc, r):
    if not r.rc:
        print(r.i.key, "no prior ordinary")
        return
    gap = max(dist(sc.vector(r.i, r.a), sc.vector(b, a))
              for b, a in product((r.i, r.e), (r.a, r.rc)))
    floor = [min(r.margin[p + h, s] * ref - 2000
                 for p, s in product("IE", ("buzz", "ordinary")))
             for h, ref in (("I", r.initial), ("E", r.early))]
    turn = abs(sc.wrap(r.i.h - r.e.h))
    print("switch", r.i.key, "heading_change_deg %.2f early_age_s %.2f max_offset_m %.2f" %
          (turn, r.age, gap), "margin_I_E_m %.2f %.2f" % tuple(floor))


def summarize(sc, day, shift, paneldata):
    issued, graded, rows = paneldata
    for r in rows:
        compute(sc, r)
    flipped = [r for r in rows if r.flip]
    stable = [r for r in rows if not r.flip]
    print(day, "shift", shift, "issued graded comparable switches unique_sources",
          issued, graded, len(rows), len(flipped), len({r.a.key for r in flipped}))
    # An indeterminate vote never agrees with the defined endpoints.
    for label, group in (("switch", flipped), ("stable", stable)):
        print(label, "heading_recovers_E position_keeps_I both",
              sum(r.side["IE", "buzz"] == r.early for r in group),
              sum(r.side["EI", "buzz"] == r.initial for r in group),
              sum(r.side["IE", "buzz"] == r.early and r.side["EI", "buzz"] == r.initial
                  for r in group), "RC_different", *(sum(
                      r.side[f, "buzz"] != r.side[f, "ordinary"] for r in group) for f in FRAMES))
        print(label, "buzz_zero", *(sum(not r.side[f, "buzz"] for r in group) for f in FRAMES),
              "RC_zero", *(sum(not r.side[f, "ordinary"] for r in group) for f in FRAMES))
    if rows:
        print("mean_saving_deg", *("%.5f" % mean(saving(sc, r, f) for r in rows) for f in FRAMES))
    if not shift:
        for r in flipped:
            detail(sc, r)


def main():
    if not __debug__:
        raise RuntimeError("Use assertions")
    sc = load(sys.argv[1])
    tracks = sc.read(Path(sys.argv[2]))
    original = {d: panel(sc, tracks, d, 0) for d in ("182", "186")}
    totals = [sum(v[j] for v in original.values()) for j in (0, 1)]
    rows = [r for _, _, group in original.values() for r in group]
    ids = {r.i.key for r in rows if r.initial != r.early}
    print("original", *totals, len(rows), "switches", *sorted(ids))
    if totals != [21, 13] or len(rows) != 12 or ids != SWITCHES:
        raise RuntimeError("Stop before decomposition")
    print("frames II IE EI EE (B position first, then heading), zero means no side")
    for shift in (0, -2, -1, 1, 2):
        for day in original:
            sample = panel(sc, tracks, day, shift) if shift else original[day]
            summarize(sc, day, shift, sample)


if __name__ == "__main__":
    main()
