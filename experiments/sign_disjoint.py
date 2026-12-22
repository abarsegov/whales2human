"""All largest disjoint selections and the placement of A signs. Same inputs as shared_sign.py."""
import itertools
import math
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_sign as first


def paths(turns):
    edges = [set() for t in turns]
    owners = defaultdict(list)
    for i, t in enumerate(turns):
        for row in t.lines:
            for j in owners[row]:
                assert turns[j].a.rec == t.a.rec
                edges[i].add(j)
                edges[j].add(i)
            owners[row].append(i)
    assert max(map(len, edges)) <= 2
    seen = set()
    for root, nbrs in enumerate(edges):
        if root in seen or len(nbrs) > 1:
            continue
        path = []
        node = root
        while True:
            seen.add(node)
            path.append(node)
            forward = edges[node] - seen
            if not forward:
                break
            node, = forward
        yield path
    assert len(seen) == len(turns)


def limits(path, gain):
    # State is (cardinality, count, total gain over all choices, low witness, high witness).
    prev = last = (0, 1, 0., (0., ()), (0., ()))
    for i in path:
        n, cnt, total, lo, hi = prev
        include = (n+1, cnt, total+gain[i]*cnt,
                   (lo[0]+gain[i], lo[1]+(i,)), (hi[0]+gain[i], hi[1]+(i,)))
        best = max(include[0], last[0])
        options = [x for x in (last, include) if x[0] == best]
        prev, last = last, (best, sum(v[1] for v in options), sum(v[2] for v in options),
                            min(v[3] for v in options), max(v[4] for v in options))
    n, count, total, low, high = last
    # A path with 2k+1 vertices has one maximum set. A 2k path can switch parity once.
    m = len(path)
    sets = [path[::2]] if m % 2 else [path[:j:2]+path[j+1::2] for j in range(0, m+1, 2)]
    assert n == (m+1)//2 and len(sets) == count
    if m < 15:
        brute = {tuple(path[i] for i in s) for s in itertools.combinations(range(m), n)
                 if all(b-a > 1 for a, b in zip(s, s[1:]))}
        assert brute == set(map(tuple, sets))
    scores = [sum(gain[s]) for s in sets]
    assert np.allclose([low[0], total/count, high[0]], [min(scores), np.mean(scores), max(scores)],
                       atol=1e-12, rtol=0)
    return n, count, np.array([low[0], total/count, high[0]]), low[1], high[1]


def disjoint(turns, gain):
    size, count, totals = Counter(), 1, defaultdict(lambda: np.zeros(3))
    witnesses = [[], []]
    lengths = Counter()
    for path in paths(turns):
        lengths[len(path)] += 1
        n, ways, bounds, lo, hi = limits(path, gain)
        date = turns[path[0]].a.tag
        size[date] += n
        count *= ways
        totals[date] += bounds
        witnesses[0].extend(lo)
        witnesses[1].extend(hi)

    def score(indices):
        used = [line for i in indices for line in turns[i].lines]
        assert len(set(used)) == len(used)
        assert Counter(turns[i].a.tag for i in indices) == size
        return sum(gain[i]/size[turns[i].a.tag] for i in indices)/len(size)

    daily = np.array([totals[k]/n for k, n in sorted(size.items())])
    low, center, high = daily.mean(axis=0)
    omit = (daily.sum(axis=0)-daily)/(len(size)-1)
    assert np.allclose([score(s) for s in witnesses], [low, high], atol=1e-12, rtol=0)
    print("component lengths", sorted(lengths.items()), "max triples", sum(size.values()), "selections", count)
    print("gain min mean max %.9f %.9f %.9f" % (low, center, high))
    print("deletion lower %.9f upper %.9f" % (omit[:, 0].min(), omit[:, 2].max()))
    for direction in ("forward", "reverse"):
        chosen, seen = [], set()
        sequence = sorted(range(len(turns)), key=lambda i: (turns[i].a.tag, turns[i].a.t, turns[i].a.line),
                          reverse=direction == "reverse")
        for i in sequence:
            if not seen.intersection(turns[i].lines):
                seen.update(turns[i].lines)
                chosen.append(i)
        print(direction, "n", len(chosen), "gain %.9f" % score(chosen))
    print("all pass", bool(low >= .005 and omit[:, 0].min() > 0))


def rotations(turns, own, observed):
    counts = Counter(t.a.tag for t in turns)
    roles = defaultdict(list)
    for i, t in enumerate(turns):
        roles[t.a.rec, t.a.role].append(i)
    grid, movable = [], 0
    for key in sorted(roles):
        ids = roles[key]
        a, b, y = [np.asarray(v) for v in zip(*[(turns[i].a.sign, turns[i].b.sign, turns[i].y)
                                                for i in ids])]
        p = own[ids]
        n = counts[turns[ids[0]].a.tag]
        movable += len(a)*(len(set(a)) > 1)
        grid.append(np.array([sum((y-p)**2-(y-.9*p-.1*(np.roll(a, k) != b))**2)
                              for k in range(len(a))])/(n*len(counts)))
    actual = sum(v[0] for v in grid)
    assert abs(actual-observed) < 1e-12
    possibilities = math.prod(map(len, grid))
    if possibilities <= 1000000:
        null = np.zeros(1)
        for v in grid:
            null = np.add.outer(null, v).ravel()
        correction = 0
    else:
        rng = np.random.default_rng(27048)
        null = sum(v[rng.integers(len(v), size=99999)] for v in grid)
        correction = 1
    upper = (correction + sum(null >= actual-1e-12))/(correction+len(null))
    print("rotation combinations", possibilities, "samples", len(null), "movable", movable)
    print("actual %.9f threshold95 %.9f upper %.8f" % (actual, np.quantile(null, .95), upper))


def main(args):
    p, root, records, _ = first.inputs(*args)
    for labels in (p.DEV, p.LATER):
        data = first.cohort(p, root, records, labels)
        turns = list(data)
        own = np.array([v[1] for v in data.values()])
        y = np.array([t.y for t in turns])
        d = np.array([t.d for t in turns])
        gain = (y-own)**2 - (y-.9*own-.1*d)**2
        days = Counter(t.a.tag for t in turns)
        average = sum(s/days[t.a.tag] for s, t in zip(gain, turns))/len(days)
        disjoint(turns, gain)
        rotations(turns, own, average)


if __name__ == "__main__":
    main(list(map(Path, sys.argv[1:])))
