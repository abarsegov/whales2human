"""Independent arithmetic and roster checks for DIA; no inferred tracks."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha1
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _read(path, pin):
    data = (HERE / path).read_bytes()
    assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == pin
    with (HERE / path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _key(row):
    return row["recording"], int(row["whale"]), int(row["second"])


def _past(q):
    return q[0], q[1], q[2] - 120


def _units(row, own=False):
    d, v = (("depth_m", "last_rate") if own else
            ("neighbours_depth_m", "neighbours_rate"))
    a, b = Q(row[d]) * 10, Q(row[v]) * 10000
    assert a.denominator == b.denominator == 1 and abs(b) <= 25000
    return int(a), int(b)


def _options(q, rows, graph):
    ids = sorted(graph[q[:2]])
    observed = {i: _units(rows[q[0], i, q[2]], True)
                for i in ids if (q[0], i, q[2]) in rows}
    d, v = _units(rows[q])
    result = set()
    for n in range(1, len(ids) + 1):
        for group in combinations(ids, n):
            s = frozenset(group)
            if not observed.keys() <= s:
                continue
            missing = n - len(observed)
            rate_diff = abs(n * v - sum(x[1] for x in observed.values()))
            if 2 * rate_diff > 50000 * missing + n + len(observed):
                continue
            if not missing and abs(n * d - sum(x[0] for x in observed.values())) > n:
                continue
            result.add(s)
    assert result
    return result


def verify(table, sets):
    """Rebuild guaranteed singletons; check all passed pairs against them."""
    original = _read("adeon/vertical-forecasts.csv", "9a7831161542c6510a4572e4e69661e5f83d4679")
    fixed = _read("adeon/corrected/vertical-forecasts.csv", "0599dcf3f82261d59ea4ca84c8390833a647dc83")
    edges = _read("adeon/heading-pairs.csv", "005a23a981c3627c53d7ec464b07e7dbd4d7c541")
    oldrows = {_key(r): r for r in original}
    newrows = {_key(r): r for r in fixed}
    assert len(oldrows) == len(newrows) == len(table) == 629
    assert oldrows.keys() == newrows.keys() == table.keys()
    graph = defaultdict(set)
    for r in edges:
        f, a, b = r["recording"], int(r["whale_a"]), int(r["whale_b"])
        assert a < b and b not in graph[f, a]
        graph[f, a].add(b)
        graph[f, b].add(a)
    for q in newrows:
        assert graph[q[:2]]
        assert all(str(table[q][k]) == newrows[q][k] for k in newrows[q])
    cases = {q for q in oldrows if _past(q) in oldrows}
    assert len(cases) == 257 and sets.keys() <= cases
    # Independently reproduce the prior numerical reciprocal diagnostic.
    matches = defaultdict(list)
    for q, row in oldrows.items():
        matches[q[0], q[2], _units(row, True)].append(q)
    unique = {}
    for q, row in oldrows.items():
        found = [p for p in matches[q[0], q[2], _units(row)] if p != q]
        if len(found) == 1:
            unique[q] = found[0]
    mutual = {q: p[1] for q, p in unique.items() if unique.get(p) == q}
    reciprocal = {q: mutual[q] for q in cases
                  if q in mutual and mutual[q] == mutual.get(_past(q))}
    assert len(reciprocal) == 58
    opts = {q: _options(q, newrows, graph) for q in newrows}
    forced = {}
    for q in cases:
        before, after = opts[_past(q)], opts[q]
        if len(before) == len(after) == 1 and before == after:
            group = next(iter(before))
            if len(group) == 1:
                forced[q] = next(iter(group))
    assert len(forced) == 32
    for q, (before, after) in sets.items():
        assert isinstance(before, tuple) and isinstance(after, tuple)
        assert len(before) == len(set(before)) and len(after) == len(set(after))
        assert set(before) <= graph[q[:2]] and set(after) <= graph[q[:2]]
        assert frozenset(before) in opts[_past(q)] and frozenset(after) in opts[q]
        if q in forced:
            assert before == after == (forced[q],), q
    return forced


def losses(now, old):
    """Exact squared errors: fresh, projected, history, static memory."""
    v, u, d, y = (Q(now[k]) for k in ("last_rate", "rate_before", "depth_m", "next_rate"))
    a, w = (Q(now[k]) for k in ("neighbours_depth_m", "neighbours_rate"))
    b, z = (Q(old[k]) for k in ("neighbours_depth_m", "neighbours_rate"))
    x, cap = d / 500, min(d, 300) / Q(300)
    history = (290 + 332*v + 189*u - 125*x - 87*cap - 66*x*x) / 1000
    common = 215 + 323*v + 187*u - 35*x - 69*cap - 83*x*x
    def forecast(depth, speed):
        return (common + 10*speed + 128*(depth-d)/500) / 1000
    return tuple((p-y)**2 for p in (forecast(a, w), forecast(b+120*z, z), history, forecast(b, z)))


def _test():
    row = dict(last_rate="0", rate_before="0", depth_m="0", next_rate="0",
               neighbours_depth_m="0", neighbours_rate="0")
    assert losses(row, row) == (Q(215, 1000)**2, Q(215, 1000)**2,
                                Q(290, 1000)**2, Q(215, 1000)**2)
    past = dict(row, neighbours_rate="1")
    f, p, h, m = losses(row, past)
    assert f == Q(215, 1000)**2 and h == Q(290, 1000)**2
    assert p == Q(25572, 100000)**2 and m == Q(225, 1000)**2
    graph = {("f", 0): {1}, ("f", 1): {0}}
    rows = {("f", 0, 0): dict(depth_m="10.0", last_rate="0.1000", neighbours_depth_m="20.0", neighbours_rate="0.2000"),
            ("f", 1, 0): dict(depth_m="20.0", last_rate="0.2000", neighbours_depth_m="10.0", neighbours_rate="0.1000")}
    assert _options(("f", 0, 0), rows, graph) == {frozenset({1})}
    print("dia_verify: synthetic checks passed")


if __name__ == "__main__":
    _test()
