"""Coverage of a compulsory half-update contradiction under possible second-click exchanges."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha1
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import latency_by_tag as lat
from asg_verify import min_cost


class Pair(NamedTuple):
    tag: str
    d: F
    lag: F
    stereo: bool
    deployment: bool
    safe: bool


def collect(path):
    source = (HERE/"stereo_caller_label.py").read_bytes().replace(b"\r\n", b"\n")
    header = f"blob {len(source)}\0".encode()
    assert sha1(header + source).hexdigest() == "55ed60fe0b00aa7446f3b03ed0e4a8a1bea7d7ff"
    assert b"STEREO_LINES = range(2, 220)" in source
    mapped = set(range(2, 220))
    table = lat.table(path, lat.RETAG)
    tags = {table[line-2]["Tag"] for line in mapped}
    assert len(mapped) == 218 and len(tags) == 1
    # Hook the screen only to keep the source rows together with the prior nominations.
    nominations = []
    original = lat.screen

    def record(a, b, linked):
        nominations.append((a, b))
        return original(a, b, linked)

    try:
        lat.screen = record
        rows = lat.build(path)
    finally:
        lat.screen = original
    assert len(nominations) == len(rows) == 138
    panels = {"screened": [], "wider": []}
    for (a, b), (_, tag, d, lag, margin, screened) in zip(nominations, rows):
        x, y = (lat.ms(r["ICI1"]) for r in (a, b))
        assert tag == a["Tag"] == b["Tag"] and d == b["start"]-a["start"]
        assert lag == d+y-x
        if margin <= 2:
            continue
        # A's second moves by lag, B's by -lag. All later timestamps stay fixed.
        safe = True
        for r, delta, first in [(a, lag, x), (b, -lag, y)]:
            safe &= first + delta >= 17
            if lat.num(r["nClicks"]) > 2:
                next_gap = lat.ms(r["ICI2"])
                safe &= next_gap is not None and next_gap-delta >= 17
        hit = bool(mapped.intersection([a["line"], b["line"]]))
        pair = Pair(tag, d, lag, hit, tag in tags, safe)
        assert not hit or pair.deployment
        panels["wider"].append(pair)
        if screened:
            panels["screened"].append(pair)
    return panels


def bad(p, t, reverse=False):
    lag = -p.lag if reverse else p.lag
    return 2*lag-p.d+6 < t <= lag-2


def cuts(pairs):
    # At any open left edge the new interval is still absent. Include right
    # edges and interiors as well to handle arbitrary protected sets explicitly.
    edges = {F(0), F(50)}
    for p in pairs:
        for t in (2*p.lag-p.d+6, p.lag-2):
            if 0 < t < 50:
                edges.add(t)
    ordered = sorted(edges)
    return ordered + [(a+b)/2 for a, b in zip(ordered, ordered[1:])]


def moves(pairs, can_change):
    best = None
    for t in cuts(pairs):
        hit = [p for p in pairs if bad(p, t)]
        if not all(can_change(p) for p in hit):
            continue
        if best is None or len(hit) < best:
            assert all(not bad(p, t, reverse=bad(p, t)) for p in pairs)
            best = len(hit)
    return best


def certificate(pairs, protected):
    # Work backwards from each possible covered right edge. Adjacent pieces
    # are allowed to touch because the first one includes its right endpoint.
    intervals = [(2*p.lag-p.d+6, min(F(50), p.lag-2), int(not protected(p)))
                 for p in pairs]
    cost = {}
    for left, right, charge in sorted(intervals, key=lambda v: v[1]):
        if right < 0 or left >= right:
            continue
        options = [0] if left < 0 else [c for r, c in cost.items() if left <= r < right]
        if options:
            cost[right] = min(cost.get(right, len(pairs)+1), min(options)+charge)
    result = cost.get(50)
    assert result == min_cost(intervals, 50)
    return result


def total(values):
    vals = list(values)
    return None if None in vals else sum(vals)


def study(path):
    jobs = []
    for panel, rows in collect(path).items():
        by_tag = defaultdict(list)
        for p in rows:
            by_tag[p.tag].append(p)
        screened = panel == "screened"
        assert len(rows) == (97 if screened else 136)
        for name, groups in (("tag", list(by_tag.values())), ("one", [rows])):
            prior = sum(moves(g, lambda p: True) for g in groups)
            assert prior == (1 if screened or name == "tag" else 3)
            jobs.append((panel, rows, name, groups, prior))
    print("panel latency n original reach covered unaffected_need extra_confirm outside_swaps guarded_swaps")
    for panel, rows, name, groups, prior in jobs:
        for reach in ("stereo", "deployment"):
            protected = lambda p: getattr(p, reach)
            left = sum(moves([p for p in g if not protected(p)], lambda p: True) for g in groups)
            more = min(v for g in groups if (v := certificate(g, protected)) is not None)
            swaps = total(moves(g, lambda p: not protected(p)) for g in groups)
            assert (swaps is None) == (more == 0)
            guarded = "-"
            if panel == "screened":
                guarded = total(moves(g, lambda p: not protected(p) and p.safe) for g in groups)
            print(panel, name, len(rows), prior, reach, sum(map(protected, rows)),
                  left, more, swaps, guarded)
            if panel == "screened" and name == "tag" and reach == "stereo":
                print("primary prediction survives", left > 0 and more > 0 and guarded is not None)


if __name__ == "__main__":
    if sys.argv[1] != "coverage":
        raise ValueError("use coverage")
    study(Path(sys.argv[2]))
