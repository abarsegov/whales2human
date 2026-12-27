"""One clock per uninterrupted deployment segment. Only aggregate output."""
from collections import defaultdict, deque
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
import sys


if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def load(name, filename):
    spec = spec_from_file_location(name, Path(__file__).resolve().with_name(filename))
    mod = module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


te = load("terminal_edges", "terminal_edges.py")
t = te.t
check = load("ts_check", "ts_check.py").check


def constraints(points, edges):
    """Take the shortest comparison counts in each connected component."""
    graph = defaultdict(set)
    for i, j in edges:
        graph[i].add(j)
        graph[j].add(i)
    pairs = []
    for i in graph:
        queue, d = deque([i]), {i: 0}
        while queue:
            j = queue.popleft()
            for k in graph[j]:
                if k not in d:
                    d[k] = d[j] + 1
                    queue.append(k)
        x, y = points[i]
        for j in d:
            if i < j:
                u, v = points[j]
                pairs.append((u - x, v - y, d[j]))
    return pairs


def feasible(pairs, e, ppm, limit):
    """Intersect the affine inequalities in s. Each radius is e*(1+s)."""
    lo, hi = 1 - F(ppm, 10**6), 1 + F(ppm, 10**6)
    for dx, dy, hops in pairs:
        radius = hops * limit + 2 * e
        for coef, rhs in ((dx - 2*e, dy + radius), (-dx - 2*e, radius - dy)):
            if coef > 0:
                hi = min(hi, rhs / coef)
            elif coef < 0:
                lo = max(lo, rhs / coef)
            elif rhs < 0:
                return False
        if lo > hi:
            return False
    return True


def evaluate(points, edges, e, ppm):
    pairs = constraints(points, edges)
    ok = feasible(pairs, e, ppm, F(10))
    assert ok == check(points, edges, e, ppm, F(10))
    lo, hi = -1, 10000
    while not feasible(pairs, e, ppm, F(hi, 1000)):
        hi *= 2
    while hi > lo + 1:
        mid = (hi + lo) // 2
        if feasible(pairs, e, ppm, F(mid, 1000)):
            hi = mid
        else:
            lo = mid
    assert ok == (hi <= 10000)
    assert check(points, edges, e, ppm, F(hi, 1000))
    assert lo < 0 or not check(points, edges, e, ppm, F(lo, 1000))
    return ok, hi


def fixtures():
    def case(label, values, edges, e, ppm, limit, expected):
        points = {i: (F(x), F(y)) for i, (x, y) in enumerate(values)}
        assert expected == feasible(constraints(points, edges), e, ppm, F(limit))
        assert expected == check(points, edges, e, ppm, F(limit))
        print(label, "feasible" if expected else "infeasible")

    path = [(0, 1), (1, 2)]
    affine = [(0, 3000), (1000000, 1003050), (2000000, 2003100)]
    case("exact drift at 50 ppm", affine, path, 0, 50, 0, True)
    case("drift exceeds limit", affine, path, 0, 49, 0, False)
    middle = [(0, 0), (100, 113), (200, 226)]
    for edge in path:
        case("one side alone", middle, [edge], 1, 0, 10, True)
    case("same middle mark", middle, path, 1, 0, 10, False)
    case("boundary equality", middle, path, 1, 0, 11, True)
    opposite = [(0, 0), (10**6, 1000040), (0, 300), (10**6, 1000260)]
    for edge in [(0, 1), (2, 3)]:
        case("one rate alone", opposite, [edge], 1, 50, 10, True)
    case("disconnected opposite slopes", opposite, [(0, 1), (2, 3)], 1, 50, 10, False)
    case("no edges", opposite, [], 1, 50, 0, True)
    assert evaluate({k: (F(x), F(y)) for k, (x, y) in enumerate(middle)},
                    path, 1, 0) == (False, 11000)
    print("Both exact implementations agree, chain minimum 11.000 ms")


def roster(path):
    blocks, attach, links, marks, pulse = te.prepare(path)
    by_segment = defaultdict(dict)
    for n, a in links.items():
        b = marks[n]
        if not t.attached(b.tag, b.start, b.end, attach):
            continue
        x, y = next((tag1, tag2) for tag1, tag2 in t.TAGS if {tag1, tag2} == {a.tag, b.tag})
        first, second = (a, b) if a.tag == x else (b, a)
        segment = x[:3]
        if x == "091a":
            segment += "-late" if first.start >= 6432 else "-early"
        by_segment[segment][n] = (1000 * F(first.end), 1000 * F(second.end))
    assert sum(map(len, by_segment.values())) == 134
    graphs = {}
    for segment, points in by_segment.items():
        full, local = [], []
        for i, j in combinations(sorted(points, key=lambda k: marks[k].start), 2):
            b, d, a, c = marks[i], marks[j], links[i], links[j]
            if b.tag != d.tag or d.start <= b.end or c.start <= a.end:
                continue
            assert t.attached(b.tag, b.start, d.end, attach)
            assert t.attached(a.tag, a.start, c.end, attach)
            full.append((i, j))
            if d.start - b.start <= 30:
                local.append((i, j))
        graphs[segment] = (points, full, local)
    assert sum(len(v[1]) for v in graphs.values()) == 2134
    assert sum(len(v[2]) for v in graphs.values()) == 314
    return graphs, blocks, attach, links, marks, pulse


def test_graph(label, points, edges):
    primary, stress = (evaluate(points, edges, e, ppm) for e, ppm in [(1, 50), (5, 100)])
    involved = {n for edge in edges for n in edge}
    print(label, len(involved), len(edges),
          *(f"{hi/1000:.3f} {'yes' if ok else 'no'}" for ok, hi in (primary, stress)))
    assert stress[1] <= primary[1]
    return primary[0]


def decide(points, edges):
    ok = feasible(constraints(points, edges), 1, 50, F(10))
    assert ok == check(points, edges, 1, 50, F(10))
    return ok


def joint(path):
    graphs, _, _, _, marks, _ = roster(path)
    print("134 cues, 314 local and 2134 full contrasts. Two exact solvers.")
    print("segment pool involved edges primary_ceil_ms fits10 stress_ceil_ms fits10")
    for segment, (points, full, local) in sorted(graphs.items()):
        test_graph(segment + " local", points, local)
        fits = test_graph(segment + " full", points, full)
        tags = sorted({marks[i].tag for i, j in full})
        separate = [decide(points, [(i, j) for i, j in full if marks[i].tag == tag])
                    for tag in tags]
        print("  directions fitting separately:", sum(separate), "of", len(tags))
        if not fits:
            involved = {n for edge in full for n in edge}
            restored = sum(decide(points, [edge for edge in full if k not in edge])
                           for k in sorted(involved))
            print("  single deletions restoring fit:", restored, "of", len(involved))



def first_start(cue, blocks, attach):
    if not cue.rec or not cue.bout:
        return None
    group = blocks[cue.tag, cue.rec, cue.bout]
    for other in group:
        if other.line == cue.line:
            continue
        if cue.start <= other.end and other.start <= cue.end:
            if not (other.focal == 1 and other.clicks and other.start > cue.start):
                return None
    later = [m for m in group if m.start > cue.start]
    if not later or (len(later) > 1 and later[0].start == later[1].start):
        return None
    start = later[0]
    if not start.clicks or start.focal != 1 or not cue.end < start.start <= cue.end + 8:
        return None
    if not t.attached(cue.tag, cue.start, start.start, attach):
        return None
    return start.line


def restricted(path):
    graphs, blocks, attach, links, marks, pulse = roster(path)
    starts = {i: first_start(marks[i], blocks, attach) for i in links}
    print("segment filter involved edges primary_ceil_ms fits10 stress_ceil_ms fits10")
    print("An empty graph has no information. Its constraint is vacuously feasible.")
    for segment, (points, full, _) in sorted(graphs.items()):
        pools = {label: [] for label in ["interval", "starts", "both", "both+pulse"]}
        for i, j in full:
            pair = te.contrast(marks[i], marks[j], links, pulse)
            ok = starts[i] is not None and starts[j] is not None and starts[i] != starts[j]
            if pair.consistent:
                pools["interval"].append((i, j))
            if ok:
                pools["starts"].append((i, j))
            if ok and pair.consistent:
                pools["both"].append((i, j))
                if pair.pulse:
                    pools["both+pulse"].append((i, j))
        for name, edges in pools.items():
            test_graph(segment + " " + name, points, edges)



if __name__ == "__main__":
    _, file, mode = sys.argv
    if mode == "fixtures":
        fixtures()
    elif mode == "joint":
        joint(Path(file))
    elif mode == "masks":
        restricted(Path(file))
    else:
        raise SystemExit("Choose fixtures, joint or masks")
