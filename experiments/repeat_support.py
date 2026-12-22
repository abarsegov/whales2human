"""One tag per date. See repeat-support-plan.md for scope and interpretation."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import file_digest
from itertools import product
from math import log, prod
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

PINS = {
    "inputs.sha256": "1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b",
    "masked.py": "f36036750c6a4dcd8d44408b327ede3f1f626b4b608b943ee7f1e68a422ae590",
    "silent_repeat.py": "d77a704c20979a91c8b375f68cef0b96d0cdd2d5b6bd6395ea6bc86e0f777642",
    "slower_retries.py": "94194e47081f610a6489a4d3ec7474bd55c2169e6c3cc2f719b67d14d91ef929",
}


def imports(src):
    for name, expected in PINS.items():
        with (src / name).open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != expected:
                raise ValueError(name)
    sys.path.insert(0, str(src.resolve()))
    import masked as m
    import slower_retries as r
    import silent_repeat as s
    return m, r, s


def candidates(r, groups, primary):
    # Enumerate independently and check the original rule on every potential pair.
    edges = defaultdict(list)
    for key, rows in groups.items():
        tag = key[1][:6]
        for a, b in product(rows, repeat=2):
            if a.marked or not b.marked:
                continue
            endpoints = frozenset(a.ids + b.ids)
            valid = (len(endpoints) == 4 and abs(log(a.gap / b.gap)) <= .5
                     and abs(log(a.first / b.first)) <= .1
                     and all(abs(x - y) <= .05 for x, y in zip(a.shape, b.shape))
                     and all(abs(x - y) <= 2 for x, y in zip(a.activity, b.activity)))
            assert valid == bool(list(r.pair({key: [a, b]})))
            if valid:
                # Never optimize outcomes on a secondary view.
                gain = r.gain(a, b) if tag in primary else 0.
                edges[tag].append((endpoints, gain))
    return edges


def exact(edges):
    # Each feasible set appears in exactly one branch at each split.
    # Map size to number of sets, smallest and largest total change.
    neighbors = [sum(1 << j for j, (ids, _) in enumerate(edges) if ids & target)
                 for target, _ in edges]

    @cache
    def solve(mask):
        if not mask:
            return {0: (1, 0., 0.)}
        i = max((j for j in range(len(edges)) if mask & (1 << j)),
                key=lambda j: (neighbors[j] & mask).bit_count())
        scores = solve(mask ^ (1 << i)).copy()
        delta = edges[i][1]
        for n, (count, lo, hi) in solve(mask & ~neighbors[i]).items():
            old, a, b = scores.get(n + 1, (0, np.inf, -np.inf))
            scores[n + 1] = old + count, min(a, lo + delta), max(b, hi + delta)
        return scores

    return solve((1 << len(edges)) - 1)


def check_by_calls(edges, scores, test_sizes):
    # Separate formulation. One binary variable per comparison, capacity
    # one per individual wearer onset. Check fixed-size extrema too.
    if not edges:
        assert max(scores) == 0
        return
    keys = sorted({k for ids, _ in edges for k in ids})
    mat = np.array([[int(k in ids) for ids, _ in edges] for k in keys])
    gain = np.array([g for _, g in edges])
    assert np.all(mat.sum(0) == 4)
    one = np.ones(len(edges))

    def run(cost, n=None):
        constraints = [LinearConstraint(mat, 0, 1)]
        if n is not None:
            constraints.append(LinearConstraint(one, n, n))
        res = milp(cost, integrality=one, bounds=Bounds(0, 1), constraints=constraints,
                   options={"mip_rel_gap": 0.})
        assert res.success
        x = np.rint(res.x)
        assert np.all(mat @ x <= 1) and (n is None or x.sum() == n)
        return cost @ x

    assert -run(-one) == max(scores)
    for n in test_sizes:
        _, lo, hi = scores[n]
        np.testing.assert_allclose([run(gain, n), -run(-gain, n)], [lo, hi],
                                   atol=1e-9, rtol=0)


def anchors(groups):
    # A stratum survives iff an opposite-context partner exists.
    counts = defaultdict(Counter)
    retained = set()
    for k, rows in groups.items():
        if len({x[0] for x in rows}) == 2:
            counts[k[1][:6]].update(x[0] for x in rows)
            retained.update(x[2] for x in rows)
    explicit = {x[2] for k, rows in groups.items() for x in rows
                if any(y[0] != x[0] and x[2] != y[2] for y in rows)}
    assert explicit == retained and len(explicit) == sum(sum(c.values()) for c in counts.values())
    return counts


def verify_published(r, s, folder, rg, sg):
    pairs = list(r.pair(rg))
    r.check(folder, pairs)
    n = Counter()
    by_date = defaultdict(list)
    for d, rec, _, a, b in pairs:
        n[rec[:6]] += 1
        by_date[d].append(r.gain(a, b))
    observed = mean(map(mean, by_date.values()))
    assert len(pairs) == 16 and abs(observed + .01025602) < 5e-9
    assert len({k for *_, a, b in pairs for k in a.ids + b.ids}) == 64
    arms = Counter()
    diffs = defaultdict(list)
    for k, rows in sg.items():
        flags, outcomes, _, _ = zip(*rows)
        if len(set(flags)) == 2:
            arms.update((x, y == 'repeat') for x, y in zip(flags, outcomes))
            diffs[k[0]].append(s.contrast(flags, outcomes))
    diff = mean(map(mean, diffs.values()))
    assert arms == {(False, True): 11, (False, False): 3, (True, True): 16, (True, False): 3}
    assert len(diffs) == 4 and round(100 * diff, 2) == -13.57
    print("published", n, observed, arms, diff)
    return n


def bounds(label, counts, solutions):
    daily = [(size, solutions[tag][size]) for tag, size in counts.items() if size]
    print("bound", label, sum(n for n, _ in daily), len(daily),
          prod(v[0] for _, v in daily), mean(x / n for n, (_, x, _) in daily),
          mean(y / n for n, (_, _, y) in daily))


def main(src, folder):
    m, r, s = imports(src)
    primary = m.PRIMARY.copy()
    published = m.data(folder, False)
    labels = r.types(folder)
    nr = verify_published(r, s, folder, r.collect(published, labels),
                          s.collect(published, s.types(folder)))

    names = sorted({rec[:6] for rec, _ in m.read_table(
        folder, 'S01/sperm-whale-dialogues.csv', 'S01', m.DAYS, 28)})
    # m.data screens all recordings together before choosing views. Both
    # studies match only inside REC, so solve independently for each tag.
    assert set(primary) <= set(names)
    m.PRIMARY = names
    try:
        all_views = m.data(folder, False)
    finally:
        m.PRIMARY = primary
    assert published == {k: v for k, v in all_views.items() if k[1][:6] in primary}
    groups = r.collect(all_views, labels)
    edges = candidates(r, groups, primary)
    counts = anchors(s.collect(all_views, s.types(folder)))
    solutions, sizes = {}, {}
    for tag in names:
        sol = solutions[tag] = exact(edges[tag])
        sizes[tag] = max(sol)
        check_by_calls(edges[tag], sol, {nr[tag], max(sol)} if tag in primary else set())
        print("view", tag, tag in primary, len(edges[tag]), nr[tag] if tag in primary else "-",
              max(sol), sol[max(sol)][0], counts[tag][False], counts[tag][True])
    bounds("published-counts", nr, solutions)
    bounds("maximum", {tag: sizes[tag] for tag in primary}, solutions)

    choices = [[tag for tag in names if tag[2:5] == d] for d in m.DAYS]
    totals = Counter()
    for roster in product(*choices):
        pairs = sum(sizes[tag] for tag in roster)
        days_r = sum(sizes[tag] > 0 for tag in roster)
        days_s = sum(bool(counts[tag]) for tag in roster)
        a, b = (sum(counts[tag][flag] for tag in roster) for flag in (False, True))
        totals[days_r, pairs, days_s, a, b] += 1
    assert totals.total() == prod(map(len, choices))
    print("choices", totals.total(), "distinct", len(totals))
    for row, num in sorted(totals.items()):
        print("support", *row, num)
    print("ceiling", max(p for (d, p, _, _, _) in totals if d >= 4),
          max(min(a, b) for (_, _, d, a, b) in totals if d >= 4))
    print("sufficient", sum(n for (d, p, _, _, _), n in totals.items() if d >= 4 and p >= 20),
          sum(n for (_, _, d, a, b), n in totals.items() if d >= 4 and min(a, b) >= 20))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
