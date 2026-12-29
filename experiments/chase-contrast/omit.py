"""Rebuild both tag roles after a single audited BUZZ record is hidden."""

import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from math import fsum
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score

MODELS = (0, 1, 4)


def identity(c):
    return (c.group, c.b, c.time, c.rows)


def end_table(runs):
    return {r.row: r.end for (_, kind), seq in runs.items() if kind == "RC" for r in seq}


def supporting(c, runs, ends):
    end = ends[c.rows[2]]
    return [r for r in runs[c.b, "BUZZ"] if abs(r.start - end) <= 1000]


def candidates(rows, runs, ends, events):
    keys = {}
    covered = 0
    for c, _ in rows:
        if not c.transition:
            continue
        matched = set()
        for r in supporting(c, runs, ends):
            for a, n, b in events[c.b, "BUZZ"]:
                if r.start <= a and b <= r.end:
                    keys[n] = c.b
                    matched.add(n)
        if not matched:
            raise ValueError("uncovered mark")
        covered += 1
    if covered != 74:
        raise ValueError("coverage")
    return keys


def edited_runs(parent, runs, events, tag, n):
    unique = {}
    for start, row, end in sorted(events[tag, "BUZZ"], key=lambda z: z[1]):
        if n != row:
            unique.setdefault((start, end), row)
    altered = dict(runs)
    altered[tag, "BUZZ"] = parent.merge(unique, Counter())
    return altered


def fit(parent, data):
    with redirect_stdout(StringIO()):
        cases = list(parent.issues(data, 0))
    return score.fit(cases)


def losses(rows):
    groups = score.buckets(rows)
    if len(groups) != 6:
        raise ValueError("lost group coverage")
    return tuple(score.score(groups, j) for j in MODELS)


def gains(rows):
    shared, published, fixed = losses(rows)
    return shared - published, shared - fixed


def relabel(rows, runs, ends):
    return [(c._replace(transition=c.ended and bool(supporting(c, runs, ends))), ps)
            for c, ps in rows]


def csv_check(parent, n):
    original = parent.read

    def filtered(path, digest):
        for number, row in enumerate(original(path, digest), 1):
            if path.endswith("rc_buzz.csv.gz") and number == n:
                if row["label"] != "BUZZ":
                    raise ValueError("wrong row")
                row = dict(row, duration="0")
            yield row

    parent.read = filtered
    try:
        with redirect_stdout(StringIO()):
            data = parent.load()
    finally:
        parent.read = original
    return fit(parent, data)


def prefix_check(prefix, events, minutes, tag, n, ref):
    revised = events.copy()
    revised[tag, "BUZZ"] = [x for x in events[tag, "BUZZ"] if x[1] != n]
    rc = {row: end for tags in prefix.PAIRS for b in tags.split()
          for _, end, row in prefix.prefix(events[b, "RC"], float("inf"))}
    marks = {b: [s for s, _, _ in prefix.prefix(revised[b, "BUZZ"], float("inf"))]
             for tags in prefix.PAIRS for b in tags.split()}
    items = []
    for index, key, x, flags in prefix.independent(revised, minutes):
        cur, old, ended = flags
        marked = any(abs(s - rc[key[2]]) <= 1000 for s in marks[index[1]])
        y = 0 if not ended else 1 if marked else 2
        items.append((index, key, x, y, cur, old))
    refmap = {identity(c): (c, ps) for c, ps in ref}
    if len(refmap) != len(ref):
        raise ValueError("duplicated case")
    errors = defaultdict(list)
    for index, key, x, y, cur, old in items:
        options = sorted((fsum(abs(a - b) for a, b in zip(x, z)), j, (k, u, v))
                         for j, _, z, k, u, v in items if j[0] != index[0])
        if len(options) < 25:
            continue
        c, saved = refmap.pop((*index, key))
        if (score.label(c), c.short, c.stale) != (y, cur, old):
            raise ValueError("changed labels")
        vectors = check.forecasts([item[2] for item in options[:25]], cur, old)
        for j in MODELS:
            if max(abs(float(a) - b) for a, b in zip(vectors[j], saved[j])) > 1e-12:
                raise ValueError("prefix forecast mismatch")
            errors[index[0], j].append(sum((p - int(y == k)) ** 2 for k, p in enumerate(vectors[j])))
    if refmap:
        raise ValueError("missing case")
    for j, value in zip(MODELS, losses(ref)):
        exact = sum((sum(errors[g, j]) / len(errors[g, j]) for g in range(6)), Fraction()) / 6
        if abs(float(exact) - value) > 1e-12:
            raise ValueError("independent loss")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="include aggregate scores per omitted locator")
    args = parser.parse_args()
    parent = score.source()
    with redirect_stdout(StringIO()):
        runs, minutes = parent.load()
    prefix = check.load_parent()
    events, pressure = prefix.tables()
    nominal = fit(parent, (runs, minutes))
    before = {identity(c) for c, _ in nominal}
    ends = end_table(runs)
    targets = candidates(nominal, runs, ends, events)
    print("nominal forecasts, marked cases, distinct source rows", len(before), 74, len(targets))
    print("gains against shared, published and fixed", *(f"{v:+.9f}" for v in gains(nominal)))
    table = {}
    for n, b in sorted(targets.items()):
        changed = edited_runs(parent, runs, events, b, n)
        frozen = relabel(nominal, changed, ends)
        after = fit(parent, (changed, minutes))
        keys = {identity(c) for c, _ in after}
        if len(keys) != len(after):
            raise ValueError("nonunique forecasts")
        v = (*gains(frozen), *gains(after), len(after), len(before - keys), len(keys - before))
        table[n] = v
        if args.all:
            print(n, *(f"{x:+.9f}" for x in v[:4]), *v[4:])
    print("case set changes", sum(bool(v[5] or v[6]) for v in table.values()),
          "n range", min(v[4] for v in table.values()), max(v[4] for v in table.values()))
    print("test nonpositive min max")
    witnesses = set()
    for j, name in enumerate(("frozen-published", "frozen-fixed", "rebuilt-published", "rebuilt-fixed")):
        values = [v[j] for v in table.values()]
        print(name, sum(v <= 0 for v in values), f"{min(values):+.9f} {max(values):+.9f}")
        if j >= 2:
            n = min(table, key=lambda k: (table[k][j], k))
            print("minimum locator", n, targets[n], "lost added", *table[n][5:])
            witnesses.add(n)
    for n in sorted(witnesses):
        rows = csv_check(parent, n)
        if len(rows) != table[n][4] or max(abs(a-b) for a, b in zip(gains(rows), table[n][2:4])) > 1e-12:
            raise ValueError("CSV replay")
        prefix_check(prefix, events, pressure, targets[n], n, rows)
        print("CSV and independent prefix check passed", n, len(rows),
              *(f"{x:.9f}" for x in losses(rows)))


if __name__ == "__main__":
    main()
