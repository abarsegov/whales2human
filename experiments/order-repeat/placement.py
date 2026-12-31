"""FL259. Keep first and third clicks fixed during a placement audit."""
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import typical as t

o = t.o
GAP = Q(15, 1000)
LEVELS = (-2, -1, 1, 2)


def box(a, b, radius, mode):
    # Independent current and previous second-mark shifts u, v.
    x = 0 if mode == "previous" else radius
    y = 0 if mode == "current" else radius
    left, right = max(-x, GAP-a[0]), min(x, a[1]-GAP)
    low, high = max(-y, GAP-b[0]), min(y, b[1]-GAP)
    assert left <= 0 <= right and low <= 0 <= high
    bounds = [(-1, 0, -left), (1, 0, right), (0, -1, -low), (0, 1, high)]
    for sign, p, q in zip((1, -1), a, b):
        bounds.extend([(4*sign, -5*sign, 5*q-4*p), (-5*sign, 4*sign, 5*p-4*q)])

    def hit(u, v):
        return all(m*u+n*v <= z for m, n, z in bounds)

    def direct(u, v):
        return all(Q(4, 5) <= (p+s*u)/(q+s*v) <= Q(5, 4)
                   for s, p, q in zip((1, -1), a, b))

    corners = list(product([left, right], [low, high]))
    assert hit(Q(0), Q(0)) == direct(Q(0), Q(0))
    for corner in corners:
        assert direct(*corner) == hit(*corner)
    if hit(0, 0):
        return not all(hit(*p) for p in corners)
    # Any nonempty intersection of closed half planes inside the
    # bounded box has a vertex. Include ties and degenerate dimensions.
    for (m, n, z), (p, q, w) in combinations(bounds, 2):
        det = m*q-n*p
        if det:
            u, v = Q(z*q-n*w)/det, Q(m*w-z*p)/det
            if hit(u, v):
                assert direct(u, v)
                return True
    return False


def rosters(p, calls):
    cases, _ = p.enumerate_cases(calls)
    return [row for row in cases if p.scored(row, "V")]


def inputs(raw, rows):
    by_line = {r.line:r for stream in raw.values() for r in stream}
    pairs = []
    for row in rows:
        current = by_line[row["anchor"]]
        previous = max((by_line[i] for i in row["prior"] if by_line[i].role == current.role),
                       key=lambda a:a.onset)
        pairs.append((current, previous))
    return pairs


def perturb(row, ms):
    e = Q(ms, 1000)
    gaps = (row.gaps[0]+e, row.gaps[1]-e, *row.gaps[2:])
    clicks = (row.onset, row.clicks[1]+e, *row.clicks[2:])
    assert min(gaps) > 0 and sum(gaps) == sum(row.gaps)
    return replace(row, gaps=gaps, clicks=clicks)


def signature(row):
    return (row["anchor"], tuple(row["prior"]), tuple(row["target"]),
            row["V"]["issue"], row["V"]["y"])


def matrix(raw, rows):
    pairs = inputs(raw, rows)
    # Compare exact gaps using common integer time ticks.
    from math import lcm
    denom = lcm(*(v.denominator for pair in pairs for r in pair for v in r.gaps[:2]))
    ticks = np.array([[[int(q*denom) for q in r.gaps[:2]] for r in pair]
                      for pair in pairs], dtype=np.int64 if denom < 10**16 else object)
    a, b = ticks[:, 0, None, :], ticks[None, :, 1, :]
    assert int(np.max(ticks)) < 2**60 or ticks.dtype == object
    m = np.all((4*a <= 5*b) & (4*b <= 5*a), axis=2).astype(float)
    assert np.array_equal(np.diag(m), [r["V"]["x"][21] for r in rows])
    return m


def detailed(p, raw, rows, m, name):
    for (a, b), row in zip(inputs(raw, rows), rows):
        x, y = a.gaps[:2], b.gaps[:2]
        def flag(u, v):
            return int(all(4*t <= 5*z and 4*z <= 5*t for t, z in zip(u, v)))
        row["bits"] = dict(R=flag(x, y), U=flag(sorted(x), sorted(y)), reverse=flag(x, y[::-1]))
    assert np.array_equal(t.match_matrix(raw, rows), m)
    _, _, predictions = o.calculate(p, rows, "V")
    o.verify(p, rows, "V", predictions)
    print(name, "gain", "%.9f" % t.fit(p, rows, m, "V"))


def audit(p, rows, m):
    dates = np.array([r["date"] for r in rows])
    y = np.array([r["V"]["y"] for r in rows])
    g = np.array([r["V"]["x"][:21] for r in rows])
    w = o.weights(dates)
    gain = np.full(len(rows), np.nan)
    for day in sorted(set(dates)):
        test = dates == day
        train = ~test
        a = np.hstack((g, t.typicality(m, train, dates, dates)))
        b = np.column_stack((a, np.diag(m)))
        truth = y[test]
        errors = [(o.parameters(x[train], y[train], o.weights(dates[train]))(x[test])-truth)**2
                  for x in (a, b)]
        gain[test] = errors[0]-errors[1]
    assert abs(w@gain-t.fit(p, rows, m, "V")) < 1e-10
    vals = [gain[dates == d].mean() for d in sorted(set(dates))]
    lo, hi = p.uncertainty(vals)
    def omit(excluded):
        keep = np.array([v not in excluded for v in dates])
        return t.fit(p, [r for r, k in zip(rows, keep) if k], m[np.ix_(keep, keep)], "V")
    deleted = [omit([date]) for date in set(dates)]
    print("interval, min and max deletion, linked dropped", *(f"{v:.9f}" for v in
          (lo, hi, min(deleted), max(deleted), omit(p.LINKED_DATES))))


def main(reader, csv):
    p, panels = o.load(reader, csv)
    assert p.GAP == GAP
    raw, _ = p.catalogue(Path(csv))
    base = panels["V"]
    keys = list(map(signature, base))
    pairs = inputs(raw, base)
    tags = {r.line:r.tag for pair in pairs for r in pair}
    lines = sorted(tags)
    m = matrix(raw, base)
    detailed(p, raw, base, m, "original")
    assert round(t.fit(p, base, m, "V"), 9) == .007739863
    assert round(t.fit(p, base, m, "V", linked=True), 9) == .007505669
    print("unique marks", len(lines), "mismatches", len(m)-int(m.trace()))
    for radius in (1, 2):
        for mode in ("current", "previous", "both"):
            flips = [box(a.gaps[:2], b.gaps[:2], Q(radius, 1000), mode) for a, b in pairs]
            ix = np.flatnonzero(flips)
            print(radius, mode, "changeable, old mismatch, dates", len(ix),
                  sum(m[i, i] == 0 for i in ix), len({base[i]["date"] for i in ix}))

    def scenario(line, offset, full=False):
        edit = {line} if line else set(lines)
        group = {tags[i] for i in edit}
        shifted = {k: [perturb(a, offset) if a.line in edit else a for a in v]
                   for k, v in raw.items() if k in group}
        if full:
            rows = rosters(p, {**raw, **shifted})
        else:
            local = rosters(p, shifted)
            sets = {k:[] for k in raw}
            for r in base:
                if r["tag"] not in group:
                    sets[r["tag"]].append(r)
            for r in local:
                sets[r["tag"]].append(r)
            rows = [r for group in sets.values() for r in group]
        return {**raw, **shifted}, rows

    scores, status = [], defaultdict(Counter)
    for line in [*lines, None]:
        for offset in LEVELS:
            mode = "single" if line else "joint"
            changes = status[mode, offset]
            moved, rows = scenario(line, offset)
            ids = list(map(signature, rows))
            if keys != ids:
                assert set(keys) != set(ids)
                changes["altered"] += 1
                changes["lost"] += len(set(keys)-set(ids))
                changes["added"] += len(set(ids)-set(keys))
                continue
            match = matrix(moved, rows)
            change = int(np.sum(np.diag(match) != np.diag(m)))
            changes["retained"] += 1
            changes["any-flip"] += int(change > 0)
            changes["flips"] += change
            gain = t.fit(p, rows, match, "V")
            linked = t.fit(p, rows, match, "V", linked=True)
            scores.append((gain, linked, line, offset, change))
    for (mode, offset), counter in status.items():
        print(mode, offset, sorted(counter.items()))
        selected = [s for s in scores if bool(s[2]) == (mode == "single") and s[3] == offset]
        if selected:
            vals = np.asarray([s[:2] for s in selected])
            print("gain min max, linked min max", *(f"{v:.9f}" for v in
                  (vals[:, 0].min(), vals[:, 0].max(), vals[:, 1].min(), vals[:, 1].max())))
    assert scores
    worst = min(range(len(scores)), key=lambda i: scores[i][0])
    for j in sorted({f(range(len(scores)), key=lambda i:scores[i][k])
                     for f in (min, max) for k in (0, 1)}):
        gain, linked, line, offset, changes = scores[j]
        moved, rows = scenario(line, offset, True)
        assert keys == list(map(signature, rows))
        match = matrix(moved, rows)
        print("extreme", "single" if line else "joint", offset, "bits", changes,
              "primary linked", "%.9f %.9f" % (gain, linked))
        detailed(p, moved, rows, match, "replayed")
        assert abs(t.fit(p, rows, match, "V")-gain) < 1e-12
        if j == worst:
            audit(p, rows, match)


if __name__ == "__main__":
    main(*sys.argv[1:])
