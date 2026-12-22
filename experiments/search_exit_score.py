"""527ae38c. Same arguments as search_exit_clock.py."""
from bisect import bisect_right
from collections import Counter
from math import isfinite
from pathlib import Path
from statistics import mean
from typing import NamedTuple
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search_exit_clock as audit


class Risk(NamedTuple):
    tag: str
    grid: int
    tag_a_end: int
    track: list
    index: int
    features: tuple
    delay: int
    stop: int


def panel(src, data, day, shift):
    lo, hi, active, lag = (1000*n for n in src.SCHEDULE[day])
    tracks = {day+"a": data[day+"a"], day+"b": [
        z._replace(start=z.start+shift*1000, end=z.end+shift*1000) for z in data[day+"b"]]}
    out = []
    for tag in sorted(tracks):
        B, A = tracks[tag], tracks[next(x for x in tracks if x != tag)]
        astarts = [r.start for r in A]
        for i, b in enumerate(B):
            if b.label != "RC" or b.start < lo:
                continue
            first = ((b.start+5000+14999)//15000)*15000
            for s in range(first, min(b.end, hi-15000+1), 15000):
                j = bisect_right(astarts, s)-1
                if j < 0:
                    continue
                a = A[j]
                if a.label != "RC" or a.start < lo or not a.start+5000 <= s < a.end:
                    continue
                if not all(isfinite(v) for v in (a.depth, a.pitch, b.depth, b.pitch)):
                    continue
                x = src.history(B, i, s, lo)[1:]+src.history(A, j, s, lo)+(int(s >= active),)
                out.append(Risk(tag, s, a.end, B, i, x, lag, hi))
    assert [(v.tag, v.grid) for v in out] == sorted({(v.tag, v.grid) for v in out})
    return out


def materialize(src, r, u, guard):
    b = r.track[r.index]
    t = r.grid+u+r.delay+guard
    if b.end <= t or t+91000 > r.stop:
        return None
    x = (min(t-b.start, 300000)/120000,)+r.features
    event, gap = src.outcome(r.track, r.index, t, r.stop)
    # Neither the next A event nor the control flag enters the training distances.
    return src.Case(r.tag, r.grid, t, -1, b.row, r.tag_a_end <= r.grid+u,
                    False, False, event, gap, x)


def train_at(src, panel, u, guard):
    return [c for r in panel if (c := materialize(src, r, u, guard)) is not None]


def validate(src, tracks, panels, shift):
    orig = {d: src.collect(tracks, d, shift, 0) for d in panels}
    rebuilt = {d: train_at(src, p, 15000, 0) for d, p in panels.items()}
    for d, other in (("182", "186"), ("186", "182")):
        assert len(orig[d]) == len(rebuilt[d])
        losses = []
        for p, q in zip(orig[d], rebuilt[d]):
            assert p._replace(arow=-1, aswitch=False, early=False) == q
            if p.cue:
                old, new = src.forecast(p, orig[other]), src.forecast(q, rebuilt[other])
                assert old == new
                losses.append(src.error(q, new))
        result = list(map(mean, zip(*losses)))
        print("grid", shift, d, len(losses), src.fmt(result))
        if not shift:
            assert abs(result[1]-result[0]-(.008337 if d == "182" else -.039369)) < 1e-6


class Scored(NamedTuple):
    w: object
    case: object
    forecasts: tuple
    loss: tuple
    controls: int


def evaluate(src, tracks, xyz, panels, day, other, shift, g):
    grid = {(r.tag, r.grid): r for r in panels[day]}
    issued = []
    for w in audit.warnings(src, tracks, day, shift):
        u = w.a.end-w.grid
        assert 0 < u <= 15000
        case = materialize(src, grid[w.tag, w.grid], u, g*1000)
        status = w.outcome(w.earlier+g*1000)
        if case is None:
            assert status not in audit.EXIT
            continue
        assert case.cue and case.brow == w.b.row and case.event == status
        train = train_at(src, panels[other], u, g*1000)
        probs = src.forecast(case, train)
        losses = src.error(case, probs)
        issued.append(Scored(w, case, probs, losses, sum(not c.cue for c in train)))
    return sorted(issued, key=lambda v: (v.case.b, v.case.t, v.case.s))


def gain_terms(r):
    d, o, _ = r.forecasts[1]
    return o, 2*(int(r.case.event == "direct")-int(r.case.event == "other")-d+o)


def envelope(rows):
    terms = list(map(gain_terms, rows))
    cuts = sorted({0., 1.} | {v[0] for v in terms})
    candidates = set(cuts)
    for a, b in zip(cuts, cuts[1:]):
        active = [slope for cap, slope in terms if cap > a]
        if active:
            vertex = mean(active)/4
            if a <= vertex <= b:
                candidates.add(vertex)

    def gain(u):
        result = mean(slope*min(cap, u)-2*min(cap, u)**2 for cap, slope in terms)
        direct = []
        for r in rows:
            d, o, cont = r.forecasts[1]
            amt = min(o, u)
            loss = sum((x-int(y == r.case.event))**2
                       for x, y in zip((d+amt, o-amt, cont), audit.EXIT))
            direct.append(r.loss[1]-loss)
        assert abs(result-mean(direct)) < 1e-12
        return result

    assert abs(gain(.05)-mean(v.loss[1]-v.loss[0] for v in rows)) < 1e-12
    return max((gain(u), u) for u in sorted(candidates))


def summarize(src, label, rows):
    if not rows:
        print(label, "empty")
        return
    sizes = [len({r.w.identity for r in rows if r.case.event == k}) for k in audit.EXIT]
    counts = [sum(r.case.event == k for r in rows) for k in audit.EXIT]
    n = len({r.w.identity for r in rows})
    scores = tuple(map(mean, zip(*(r.loss for r in rows))))
    print(label, len(rows), n, *counts, *sizes, src.fmt(scores), src.fmt([scores[1]-scores[0]]))
    return n, sizes, scores


def audit_panel(src, rows, xyz, day, shift, g):
    print("pair shift guard", day, shift, g)
    n, sizes, score = summarize(src, "issued", rows)
    minimum = min(v.controls for v in rows)
    best, arg = envelope(rows)
    hours = sorted({v.case.t//3600000 for v in rows})
    by_hour = [mean(v.loss[1]-v.loss[0] for v in rows if v.case.t//3600000 != h) for h in hours]
    print("minimum controls, omit-hour range, best saving and transfer",
          minimum, src.fmt([min(by_hour), max(by_hour), best, arg]))
    first = {}
    for r in rows:
        first.setdefault(r.w.identity, r)
    summarize(src, "first", list(first.values()))
    summarize(src, "common", [v for v in rows if v.w.outcome(v.w.standard) in audit.EXIT])
    summarize(src, "recovered", [v for v in rows if v.w.outcome(v.w.standard) == "early"])
    summarize(src, "possible", [v for v in rows if audit.possible(v.w, v.case.t, xyz)])
    for tag in (day+"a", day+"b"):
        summarize(src, tag, [v for v in rows if v.case.b == tag])
    supported = len(rows) >= 30 and minimum >= 30 and n >= 20 and min(sizes[:2]) >= 5
    passed = score[1]-score[0] >= .002 and score[0] < min(score[2:]) and min(by_hour) > 0
    print("support, score criteria", supported, passed)
    return sizes[0], score[1]-score[0], supported and passed


def main(code, file):
    src, tracks, xyz = audit.load(code, file)
    print("group n unique, direct other continue, unique per class, losses update shared B reverse, shared gain")
    results = {}
    for h in (0, -2, 2):
        panels = {d: panel(src, tracks, d, h) for d in src.SCHEDULE}
        validate(src, tracks, panels, h)
        for g in ((0, 1, 5) if h == 0 else (0,)):
            for d, other in (("182", "186"), ("186", "182")):
                rows = evaluate(src, tracks, xyz, panels, d, other, h, g)
                results[d, h, g] = audit_panel(src, rows, xyz, d, h, g)
    prim = all(results[d, 0, 0][2] for d in src.SCHEDULE)
    robust = all(n >= 5 and gain > 0 for (d, h, g), (n, gain, passed) in results.items() if g <= 1)
    print("both primary, robust positive recovery", prim, prim and robust)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
