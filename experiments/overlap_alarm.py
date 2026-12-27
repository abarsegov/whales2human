"""OA-01. Alarm and exact split with row count unknown on curated click clusters."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys

import alarm_check

PIN = "856e98ea6df29b389f90be3032c409e44bad4cfa690f99251b03c12f96234592"
DEV = "090"
TYPES = ("single", "sequential", "overlapping")
BOTH = ("timing", "pulse")


def sample(value):
    try:
        x = Decimal(value)
    except InvalidOperation:
        return None
    if x.is_finite() and x > Decimal("2.72") and x != 65535:
        return int((x*120).to_integral_value(rounding=ROUND_HALF_UP))


def partition(v, mode):
    """Only time-ordered, unlabelled scalar measurements enter here."""
    n = len(v)
    def cost(a):
        if mode == "timing":
            return sum(abs(v[i]-2*v[j]+v[k]) for i, j, k in zip(a, a[1:], a[2:]))
        z = sorted(v[i] for i in a)
        return sum(abs(x-z[len(z)//2]) for x in z)

    dp = {0: 0}
    for i in range(3, n+1):
        dp[i] = min(dp[j]+cost(range(j, i)) for j in range(i-2) if j in dp)
    low, which = None, None
    for k in range(3, n-2):
        for rest in combinations(range(1, n), k-1):
            a = (0,)+rest
            b = tuple(j for j in range(1, n) if j not in rest)
            if a[-1] < b[0]:
                continue
            z = cost(a)+cost(b)
            if low is None or z < low:
                low, which = z, a
            elif z == low:
                which = None
    return dp[n], low, which


@lru_cache(None)
def score(values, mode):
    result = partition(values, mode)
    assert result == alarm_check.check(values, mode)
    a, b, guess = result
    return a-b, guess


def synthetic():
    alarm_check.selfcheck()
    for v, mode in (((0, 1, 10, 11, 20, 21), "timing"), ((3,)*7, "pulse"),
                    ((5, 7, 5, 7, 5, 7, 5, 7), "pulse"), (tuple(range(10)), "timing")):
        assert score(v, mode) == score(tuple(x+9045 for x in v), mode)
    assert score((3,)*7, "pulse") == (0, None)


def read(reader, path):
    assert sha256(Path(reader).read_bytes()).hexdigest() == PIN
    m = runpy.run_path(reader)
    _, rows, _ = m["load"](path)
    with open(path, encoding="utf-8-sig", newline="") as stream:
        raw = list(csv.DictReader(stream))
    refs, clock = defaultdict(set), {}
    for a, b in m["DEV"]+m["HELD"]:
        delta = m["offset"](rows, a, b)[0]
        clock[a], clock[b] = (delta, 0) if a.startswith("sw078") else (0, -delta)
        for u, v, d in ((a, b, delta), (b, a, -delta)):
            refs[u].update(k for k, value in m["outcomes"](rows, u, v, d).items() if value == "same")
    items = []
    for tag in sorted(clock):
        for cl in m["clusters"](rows, tag):
            ids = cl["rows"]
            if any(rows[i]["maxici"] > 1 for i in ids):
                continue
            kind = m["ctype"](rows, cl)
            times = tuple(round(float(t)*1e6) for t in cl["t"])
            n = len(times)
            view = dict(day=tag[2:5], tag=tag, origin=float(cl["t"][0])+clock[tag],
                        paired=refs[tag].issuperset(ids), kind=kind, overlap=kind==TYPES[2],
                        n=n, allowed=6 <= n <= 16 and len(set(times)) == n, complete=False)
            items.append(view)
            if not view["allowed"]:
                continue
            data = sorted((round(float(t)*1e6), i, j) for i in ids
                          for j, t in enumerate(rows[i]["clicks"], 1))
            assert tuple(t for t, i, j in data) == times
            pulse = tuple(sample(raw[i]["IPI"+str(j)]) for t, i, j in data)
            tracks = m["tracker"](cl["t"], 1.1, .6, .9)
            ta, tb = sorted(tracks, key=min) if len(tracks) == 2 else ((), ())
            tracker = tuple(sorted(ta)) if min(len(ta), len(tb)) >= 3 and max(ta) > min(tb) else None
            target = next(tuple(sorted(t)) for t in cl["truth"] if 0 in t) if len(ids) == 2 else None
            view.update(timing=times, pulse=pulse, complete=None not in pulse, target=target,
                        tracker=tracker)
    return items


def link(items):
    by_date = defaultdict(list)
    for i, v in enumerate(items):
        by_date[v["day"]].append(i)
    parent = list(range(len(items)))
    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for group in by_date.values():
        for i, j in combinations(group, 2):
            a, b = items[i], items[j]
            if a["tag"] != b["tag"] and abs(a["origin"]-b["origin"]) <= .3:
                parent[find(i)] = find(j)
    for i, v in enumerate(items):
        v["link"] = find(i)


def panel(items, complete=True):
    return [v for v in items if v["allowed"] and (v["complete"] or not complete)]


def census(paired):
    for dev, expected in ((True, (216, 12, 56)), (False, (217, 30, 13))):
        a = [x for x in paired if (x["day"] == DEV) == dev]
        counts = lambda g: tuple(sum(v["kind"] == k for v in g) for k in TYPES)
        assert counts(a) == expected
        print("dev" if dev else "held", "single/adjacent/overlap all, eligible timing, complete",
              counts(a), counts(panel(a, False)), counts(panel(a)))
    link(paired)
    groups = defaultdict(list)
    for v in paired:
        groups[v["link"]].append(v)
    print("paired groups, mixed types, repeated tag, span >0.3s", len(groups),
          sum(len({v["kind"] for v in g}) > 1 for g in groups.values()),
          sum(len({v["tag"] for v in g}) < len(g) for g in groups.values()),
          sum(max(v["origin"] for v in g)-min(v["origin"] for v in g) > .3 for g in groups.values()))


def calibrate(views, mode):
    negatives = [v for v in views if not v["overlap"] and v["day"] == DEV]
    margins = [d for v in negatives for d, a in [score(v[mode], mode)] if a is not None]
    return max([0]+margins), max([0]+[v["n"] for v in negatives])


def result(v, mode, gate, rule):
    if rule == "tracker":
        guess = v["tracker"]
    else:
        gain, guess = score(v[mode], mode)
        if rule == "count" and v["n"] <= gate[1] or rule == "alarm" and gain <= gate[0]:
            guess = None
    if guess is None:
        return "-"
    if not v["overlap"]:
        return "S" if v["kind"] == "single" else "Q"
    return "C" if guess == v["target"] else "W"


def summarize(views, mode, gate, rule, weighted=False):
    totals = Counter()
    weights = Counter(v["link"] for v in views) if weighted else None
    for v in views:
        weight = Fraction(1, weights[v["link"]]) if weighted else 1
        totals["N"] += weight
        totals["O"] += weight * v["overlap"]
        totals[result(v, mode, gate, rule)] += weight
    return tuple(totals[k] for k in "NOCSQW")


def show(z):
    return ",".join(map(str, z))


def describe(views, paired):
    rules = ("alarm", "always", "count", "tracker")
    days = sorted({v["day"] for v in paired})
    held = [v for v in views if v["day"] != DEV]
    print("N,overlap,correct,false-single,false-sequential,wrong-split", *rules)
    for mode in BOTH:
        gate = calibrate(views, mode)
        print(mode, "margin and count strict cutoffs", *gate)
        for d in days:
            group = [v for v in views if v["day"] == d]
            print(d, *(show(summarize(group, mode, gate, r)) for r in rules))
        for weighted in (False, True):
            tables = [summarize(held, mode, gate, r, weighted) for r in rules]
            n, o, c, s, q, w = tables[0]
            errors = s+q+w
            hits = []
            for day in ("091", "119"):
                dayset = [v for v in held if v["day"] == day]
                _, total, correct, *_ = summarize(dayset, mode, gate, "alarm", weighted)
                hits.append(total > 0 and 2*correct >= total)
            meets = (all(hits) and c > 0 and c >= 9*errors and
                     all(c >= z[2] and errors <= sum(z[3:]) for z in tables[2:]))
            print("held groups" if weighted else "held views", *(show(z) for z in tables),
                  "pass", meets)
            if not weighted:
                assert (o, tables[1][2], tables[3][2]) == (9, 9 if mode == "timing" else 8, 2)
        dev = [v for v in views if v["day"] == DEV]
        assert summarize(dev, mode, gate, "always")[1:3] == (45, 6 if mode == "timing" else 34)
        assert summarize(dev, mode, gate, "alarm")[3:5] == (0, 0)


def main(reader, path):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    synthetic()
    confirmed = [v for v in read(reader, path) if v["paired"]]
    census(confirmed)
    describe(panel(confirmed), confirmed)
    print("Conditional counts, exact enumeration, shifts and ties verified.")


if __name__ == "__main__":
    main(*sys.argv[1:])
