"""Endpoint sensitivity for 602dec64, frozen plan 7ee92b5f."""
from itertools import combinations, product
from math import fsum, isclose
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pitch_late import average, by_date, group, rows_from


def report_boundary(rows):
    days = group(rows, "day")
    assert len(days) == 8 and len(rows) == 487
    inside = [r for r in rows if r["covered"]]
    assert len(inside) == 408
    assert set(group(rows, "tag")) == set(group(inside, "tag"))
    print("day n beyond full insideContribution outsideContribution insideRebalanced")
    for label, cases in [*sorted(days.items()), ("overall", rows)]:
        within = [r for r in cases if r["covered"]]
        full = average(cases, lambda r: r["delta"])
        part = average(cases, lambda r: r["delta"]*r["covered"])
        end = average(cases, lambda r: r["delta"]*(not r["covered"]))
        balanced = average(within, lambda r: r["delta"])
        assert isclose(full, part+end, abs_tol=1e-12)
        print(label, len(cases), len(cases)-len(within),
              *(f"{x:+.8f}" for x in (full, part, end, balanced)))
    mass = average(rows, lambda r: float(r["covered"]))
    constant = average(rows, lambda r: r["delta"]*r["covered"])/mass
    # First normalize just once, then fix relative tag weights within date,
    # then equalize the date weights. All tags and dates remain represented.
    date_mean = by_date(inside, lambda r: r["delta"])
    date_mass = by_date(rows, lambda r: float(r["covered"]))
    aligned = sum(date_mean[d]*date_mass[d] for d in days)/sum(date_mass.values())
    final = mean(date_mean.values())
    print("retained weight normalized tagRestored dateRestored tagChange dateChange",
          *(f"{x:+.8f}" for x in (mass, constant, aligned, final,
                                  aligned-constant, final-aligned)))
    for name, data in [("full", rows), ("inside", inside)]:
        vals = [average([r for r in data if r["day"] != d], lambda r: r["delta"]) for d in days]
        print("date out", name, sum(x > 0 for x in vals), f"{min(vals):+.8f}", f"{max(vals):+.8f}")


def record(table, k, val, dropped, high):
    if k not in table or (val > table[k][0] if high else val < table[k][0]):
        table[k] = val, dropped


def tag_table(rows, field, high):
    required = [r[field] for r in rows if r["covered"]]
    optional = sorted((r[field], r["i"]) for r in rows if not r["covered"])
    if not high:
        optional.reverse()  # to minimize, remove the largest first
    result = {}
    values = [v for v, _ in optional]
    for k in range(len(optional)+1):
        retain = required+values[k:]
        val = mean(retain) if retain else None
        result[k] = val, tuple(i for _, i in optional[:k])
        if len(optional) <= 12 and retain:
            possible = (fsum(list(part)+required)/len(retain)
                        for part in combinations(values, len(optional)-k))
            assert abs(val-(max if high else min)(possible)) < 1e-12
    return result


def date_table(rows, field, high):
    assert any(r["covered"] for r in rows)
    tables = [tag_table(g, field, high) for g in group(rows, "tag").values()]
    result = {}
    for choice in product(*(table.values() for table in tables)):
        score = mean(v for v, _ in choice if v is not None)
        out = tuple(i for _, indices in choice for i in indices)
        record(result, len(out), score, out, high)
    return result


def combine(days, high):
    best = {0: (0., ())}
    for table in days:
        nxt = {}
        for a, (score, selected) in best.items():
            for b, (val, add) in table.items():
                record(nxt, a+b, score+val, selected+add, high)
        best = nxt
    return {k: (v/len(days), ids) for k, (v, ids) in best.items()}


def interval(rows, field):
    tables = []
    for high in (False, True):
        daily = {d: date_table(g, field, high) for d, g in group(rows, "day").items()}
        path = combine(list(daily.values()), high)
        assert set(path) == set(range(49))
        for n, (v, omit) in path.items():
            omit = set(omit)
            assert len(omit) == n and not any(r["covered"] and r["i"] in omit for r in rows)
            keep = [r for r in rows if r["i"] not in omit]
            assert abs(v-average(keep, lambda r: r[field])) < 1e-12
        tables.append((daily, path))
    low, upper = (t[1] for t in tables)
    print("field", field, "none and all removed", f"{low[0][0]:+.8f} {low[48][0]:+.8f}")
    for name, func, path in (("lower", min, low), ("upper", max, upper)):
        k = func(path, key=lambda j: path[j][0])
        print(name, "score and n omitted", f"{path[k][0]:+.8f}", k)
    bad = [k for k, (v, _) in low.items() if v <= 0]
    print("first nonpositive", min(bad, default="none"))
    for d in sorted(tables[0][0]):
        vals = []
        for (daily, _), func in zip(tables, (min, max)):
            vals.append(mean(func(v for v, _ in t.values()) for key, t in daily.items() if key != d))
        print("omit", d, *(f"{v:+.8f}" for v in vals))
    bounds = [func(v for v, _ in tag_table(rows, field, high).values())
              for func, high in [(min, False), (max, True)]]
    print("pool", *(f"{v:+.8f}" for v in bounds))


def run(rows):
    report_boundary(rows)
    sample = [r for r in rows if not r["own"]]
    for i, r in enumerate(sample):
        r["i"] = i
    assert len(sample) == 227 and sum(r["covered"] for r in sample) == 179
    print("no-wearer sample by day and tag, optional/total")
    for tag, g in sorted(group(sample, "tag").items()):
        print(g[0]["day"], tag, sum(not r["covered"] for r in g), len(g))
    for field in ("late", "delta"):
        interval(sample, field)


if __name__ == "__main__":
    run(rows_from(Path(sys.argv[1]), list(map(Path, sys.argv[2:]))))
