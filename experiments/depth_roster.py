"""DRO. Identify local neighbour sets compatible with strict ADEON forecasts."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha1
from itertools import combinations, accumulate
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean, fmean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dro_verify import verify_options, verify_bounds

PINS = {
    "adeon/heading-pairs.csv": "005a23a981c3627c53d7ec464b07e7dbd4d7c541",
    "adeon/vertical-forecasts.csv": "9a7831161542c6510a4572e4e69661e5f83d4679",
    "adeon/corrected/vertical-forecasts.csv": "0599dcf3f82261d59ea4ca84c8390833a647dc83",
    "adeon/test-files.csv": "79462a9c3fbdcf90aa913ee648c6447fda8c65cd",
    "depth-refresh/score.py": "4c2d6e5a913d5ff0c43c67dc240266076a4c754b",
}


def key(r):
    return (r["recording"], int(r["whale"]), int(r["second"]))


def old(q):
    f, b, t = q
    return f, b, t-120


def integers(r, own=False):
    cols = ("depth_m", "last_rate") if own else ("neighbours_depth_m", "neighbours_rate")
    d, v = (Q(r[s])*m for s, m in zip(cols, (10, 10000)))
    assert d.denominator == v.denominator == 1 and abs(v) <= 25000
    return int(d), int(v)


def reciprocal(rows, cases):
    # The earlier diagnostic is a numerical match, with no graph requirement.
    lookup = defaultdict(list)
    for q, r in rows.items():
        lookup[q[0], q[2], integers(r, True)].append(q)
    unique = {}
    for q, r in rows.items():
        others = [u for u in lookup[q[0], q[2], integers(r)] if u != q]
        if len(others) == 1:
            unique[q] = others[0]
    both = {q: u[1] for q, u in unique.items() if unique.get(u) == q}
    return {q: both[q] for q in cases if q in both and both[q] == both.get(old(q))}


def read():
    for path, pin in PINS.items():
        b = (HERE/path).read_bytes()
        assert sha1(b"blob %d\0" % len(b)+b).hexdigest() == pin, path
    parent = run_path(str(HERE/"depth-refresh/score.py"))
    base = parent["load"]()
    with open(HERE/"adeon/corrected/vertical-forecasts.csv", newline="") as fp:
        fixed = list(csv.DictReader(fp))
    with open(HERE/"adeon/heading-pairs.csv", newline="") as fp:
        edges = defaultdict(set)
        for r in csv.DictReader(fp):
            f = r["recording"]
            a, b = int(r["whale_a"]), int(r["whale_b"])
            assert a < b and b not in edges[f, a]
            edges[f, a].add(b)
            edges[f, b].add(a)
    assert len(base) == len(fixed) == 629
    tables = [{key(r): r for r in rows} for rows in (base, fixed)]
    x, y = tables
    assert len(x) == 629 and x.keys() == y.keys()
    for q in x:
        assert x[q]["station_day"] == y[q]["station_day"]
        assert edges[q[:2]] and q[2] % 60 == 0
    cases = sorted(q for q in x if old(q) in x)
    assert len(cases) == 257 and len({x[q]["station_day"][3:] for q in cases}) == 13
    same = reciprocal(x, cases)
    assert len(same) == 58 and len({x[q]["station_day"][3:] for q in same}) == 9
    may = [key(base[i-2]) for i in (22, 26)]
    assert len(set(may)) == 2 and all(q in cases and q not in same for q in may)
    assert set(may) == {q for q in cases if x[q]["station_day"][3:] == "20200503"}
    return tables, edges, cases, same, may, parent["predict"]


def anchor(tables, edges, cases, same, may, predict):
    print("Five pins verified. All focal IDs covered. Undirected edges", sum(map(len, edges.values()))//2)
    print("Both exports have the same 629 keys, 257 updates, 13 dates")
    print("Original reciprocal matches", len(same), "on 9 dates. Outside", len(cases)-len(same))
    print("Both 3 May updates (original lines 22 and 26) are outside")


def possible(all_ids, present, d, v):
    """Intersect aggregate and contributor intervals in half units."""
    assert 1 <= len(all_ids) <= 18
    must, rest = frozenset(present), sorted(all_ids - set(present))
    result = set()
    for m in range(len(rest)+1):
        n = len(must)+m
        if not n:
            continue
        for j, x in enumerate((d, v)):
            if j == 0 and m:
                continue
            lo = sum(2*pair[j]-1 for pair in present.values()) - m*50000
            hi = sum(2*pair[j]+1 for pair in present.values()) + m*50000
            if lo > n*(2*x+1) or hi < n*(2*x-1):
                break
        else:
            result.update(must.union(group) for group in combinations(rest, m))
    assert result == verify_options(all_ids, present, d, v)
    return result


def memberships(rows, edges):
    options = {}
    for q, r in rows.items():
        f, b, t = q
        adjacent = edges[f, b]
        present = {a: integers(rows[f, a, t], True) for a in adjacent if (f, a, t) in rows}
        options[q] = possible(adjacent, present, *integers(r))
        assert options[q], ("inconsistent", q)
    return options


def category(sets, q):
    current, past = sets[q], sets[old(q)]
    if not current & past:
        return "change"
    if current == past and len(current) == 1:
        return "single" if len(next(iter(current))) == 1 else "group"
    return "open"


def admits_one(sets, q):
    return any(len(s) == 1 for s in sets[q] & sets[old(q)])


def roster(tables, edges, cases, same, may, predict):
    solo = {q for q in cases if len(edges[q[:2]]) == 1}
    print("Degree 1", len(solo), "of", len(cases), "outside reciprocal", len(solo - set(same)))
    print("3 May degrees", [len(edges[q[:2]]) for q in may], "both degree 1", set(may) <= solo)
    print("Maximum focal degree", max(len(edges[q[:2]]) for q in tables[0]))
    classes = []
    for label, rows in zip(("original", "corrected"), tables):
        sets = memberships(rows, edges)
        cat = {q: category(sets, q) for q in cases}
        classes.append(cat)
        assert all(cat[q] == "single" for q in solo)
        print(label, "feasible", len(sets), "rows. Unique sets", sum(len(s)==1 for s in sets.values()))
        for title, keys in (("all", cases), ("inside", same), ("outside", set(cases)-set(same))):
            c = Counter(cat[q] for q in keys)
            print(title, "single/group/change/open", *(c[s] for s in ("single", "group", "change", "open")))
        print("reciprocal IDs feasible at both ends", sum(
            frozenset([a]) in sets[q] & sets[old(q)] for q, a in same.items()))
        for i, q in zip((22,26), may):
            def render(k):
                return sorted(tuple(sorted(ids)) for ids in sets[k])
            print("3 May", i, cat[q], "old", render(old(q)), "current", render(q))
    transitions = Counter((classes[0][q], classes[1][q]) for q in cases)
    print("class transitions", sorted(transitions.items()))


def loss(rows, q, predict):
    p = predict(rows[q], rows[old(q)], 120)
    y = Q(rows[q]["next_rate"])
    return {k: (p[name]-y)**2 - (p["F"]-y)**2
            for k, name in (("P", "projected"), ("M", "M"), ("H", "H"))}


def date(q):
    return q[0].split(".")[1][:8]


def by_day(keys):
    grouped = defaultdict(list)
    for q in sorted(keys):
        grouped[date(q)].append(q)
    return dict(sorted(grouped.items()))


def summary(label, keys, values):
    dates = by_day(keys)
    print(label, "forecasts", len(keys), "recordings", len({q[0] for q in keys}), "dates", len(dates))
    for model in "PMH":
        a = {d: mean(values[q][model] for q in qs) for d, qs in dates.items()}
        if label == "all" and model != "H":
            assert abs(float(mean(a.values()))-{"P": -.000327396, "M": .006556444}[model]) < 1e-6
        no_may = [v for d, v in a.items() if d != "20200503"]
        print(model, f"{float(mean(a.values())):+.9f}", "without May 3",
              f"{float(mean(no_may)):+.9f}" if no_may else "NA")
        if model != "P" or len(dates)<2:
            continue
        x = list(map(float, a.values()))
        n = len(x)
        omit = [fmean(x[:j]+x[j+1:]) for j in range(n)]
        gen = Random(1789)
        draws = sorted(fmean(gen.choices(x, k=n)) for _ in range(20000))
        lo, hi = draws[499], draws[19499]
        direction = "unresolved"
        if n >= 8 and lo > 0 and min(omit)>0:
            direction = "benefit"
        if n >= 8 and hi < 0 and max(omit)<0:
            direction = "cost"
        print("P date wins/ties/losses", sum(v>0 for v in x), sum(v==0 for v in x),
              sum(v<0 for v in x), f"95% [{lo:+.9f}, {hi:+.9f}]",
              f"omit [{min(omit):+.9f}, {max(omit):+.9f}]", direction)


def bounds(a, b):
    def side(sign):
        totals = accumulate(sorted(b, reverse=sign<0), initial=sum(a))
        return sign*min(sign*x/(len(a)+i) for i, x in enumerate(totals))
    pair = (side(1), side(-1))
    assert pair == verify_bounds(a, b)
    return pair


def score(tables, edges, cases, same, may, predict):
    rows = tables[1]
    sets = memberships(rows, edges)
    gains = {q: loss(rows, q, predict) for q in cases}
    direct = [q for q in cases if len(edges[q[:2]])==1]
    solo = [q for q in cases if category(sets, q) == "single"]
    fixed = [q for q in cases if category(sets, q) in ("single", "group")]
    for label, keys in (("all", cases), ("degree one", direct), ("forced single", solo),
                        ("forced same set", fixed)):
        if keys:
            summary(label, keys, gains)
        else:
            print(label, "empty")
    optional = [q for q in cases if q not in solo and admits_one(sets, q)]
    required, extra = by_day(solo), by_day(optional)
    outside = set(extra)-set(required)
    intervals = []
    for d, qs in required.items():
        a = [gains[q]["P"] for q in qs]
        b = [gains[q]["P"] for q in extra.get(d, [])]
        intervals.append(bounds(a, b))
    print("P conditional bound dates", len(required), "required", len(solo),
          "optional on these dates", sum(len(extra.get(d, [])) for d in required))
    print("additional dates with only optional singletons", len(outside),
          "updates", sum(len(extra[d]) for d in outside))
    if intervals:
        lo, hi = map(mean, zip(*intervals))
        print(f"P conditional assignment bounds [{float(lo):+.9f}, {float(hi):+.9f}]")
    print("independent set and bound checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    modes = {"anchor": anchor, "roster": roster, "score": score}
    modes[sys.argv[1]](*read())
