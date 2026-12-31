"""Independent S132 exact arithmetic; importing this file performs no I/O."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

import numpy as np


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def records(root, panel):
    """Read only the truth and integer rank archive; retain all 48 keys.

    S131 stores delays in milliseconds. Compare directly to the physical
    endpoints without converting to the scorer's microsecond units.
    """
    _require(panel in ('I', 'B'), 'panel must be I or B')
    root = Path(root)
    with (root / 's131-truth.json').open(encoding='utf-8') as handle:
        truth = json.load(handle)
    ranks = np.load(root / 's131-ranks.npy', allow_pickle=False)
    ids = np.asarray(truth['index'])
    _require(ids.shape == (24, 3, 2, 2), 'index shape')
    _require(np.issubdtype(ids.dtype, np.integer), 'integer index required')
    _require(np.array_equal(np.sort(ids.ravel()), np.arange(288)), 'index permutation')
    _require(ranks.ndim == 3 and ranks.shape[:2] == (5, 288)
             and ranks.shape[2] >= 30, 'rank shape')
    _require(np.issubdtype(ranks.dtype, np.integer), 'integer ranks required')
    _require(np.all((ranks >= -23040) & (ranks <= 23040)), 'rank numerator range')
    _require(len(truth['settings']) == 24, 'settings draw count')
    result = {}
    channel = {'B': 0, 'I': 1}[panel]
    for d in range(24):
        _require(len(truth['settings'][d]) == 2, 'settings recording count')
        for r in range(2):
            delay = np.asarray(truth['settings'][d][r]['delays'][channel],
                               dtype=np.float64)
            _require(delay.shape == (30,) and np.isfinite(delay).all(), 'delays')
            groups = tuple([i for i in range(30)
                            if 3 < abs(delay[i]) <= 5 and (delay[i] > 0) == sign]
                           for sign in (False, True))
            pairs = sorted(pair for group in groups for pair in combinations(group, 2))
            votes = np.zeros((len(pairs), 4, 4), dtype=np.int64)
            place = [int(ids[d, channel, p, r]) for p in range(2)]
            scores = np.empty((2, 4, 30), dtype=np.int64)
            for p, row in enumerate(place):
                scores[p, 0] = -ranks[0, row, :30].astype(np.int64)
                scores[p, 1] = np.abs(ranks[2, row, :30].astype(np.int64))
                scores[p, 2] = ranks[4, row, :30]
                scores[p, 3] = scores[p, 0, (np.arange(30) + 15) % 30]
            for e, (i, j) in enumerate(pairs):
                delta = abs(delay[j]) - abs(delay[i])
                _require(delta != 0, 'true magnitude tie')
                direction = 1 if delta > 0 else -1
                # Explicit exact-order and sign-constant control comparisons.
                exact_vote = int(np.sign(delta)) * direction
                constant_vote = int(np.sign(int(np.sign(delay[j])) -
                                            int(np.sign(delay[i])))) * direction
                _require(exact_vote == 1 and constant_vote == 0, 'control failure')
                for m in range(4):
                    a, b = [int(np.sign(int(scores[p, m, j]) -
                                        int(scores[p, m, i]))) * direction
                            for p in range(2)]
                    votes[e, m] = a, b, int(a == b == 1), int(a == b == -1)
            result[d, r] = groups, pairs, votes
    return result


def _edge_votes(votes, method):
    _require(isinstance(votes, np.ndarray) and votes.dtype == np.int64
             and votes.ndim == 3 and votes.shape[1:] == (4, 4), 'vote shape/dtype')
    _require(np.all(np.abs(votes[:, :, :2]) <= 1), 'ternary votes')
    _require(np.array_equal(votes[:, :, 2], np.all(votes[:, :, :2] == 1, axis=2))
             and np.array_equal(votes[:, :, 3], np.all(votes[:, :, :2] == -1, axis=2)),
             'joint vote fields')
    return [(int(a), int(b), int(c) - int(w)) for a, b, c, w in votes[:, method]]


def _subset(edges, k):
    # Elementary symmetric coefficient DP, adding each distinct edge once.
    # This does not group edges by category or use hypergeometric weights.
    levels = [Counter() for _ in range(k + 1)]
    levels[0][0, 0, 0] = 1
    for seen, (a, b, c) in enumerate(edges, 1):
        for size in range(min(k, seen), 0, -1):
            target = levels[size]
            for (x, y, z), multiplicity in levels[size - 1].items():
                target[x + a, y + b, z + c] += multiplicity
    _require(sum(levels[k].values()) == comb(len(edges), k), 'subset mass')
    return levels[k], comb(len(edges), k)


def _triangles(groups, pairs, edges):
    lookup = dict(zip(pairs, edges))
    distributions = []
    for group in groups:
        dist = Counter()
        for triple in combinations(group, 3):
            selected = [lookup[p] for p in combinations(triple, 2)]
            dist[tuple(sum(v[j] for v in selected) for j in range(3))] += 1
        _require(sum(dist.values()) == comb(len(group), 3), 'triangle mass')
        distributions.append(dist)
    answer = Counter()
    for x, nx in distributions[0].items():
        for y, ny in distributions[1].items():
            answer[tuple(a + b for a, b in zip(x, y))] += nx * ny
    denominator = comb(len(groups[0]), 3) * comb(len(groups[1]), 3)
    _require(sum(answer.values()) == denominator, 'triangle joint mass')
    return answer, denominator


def _win(parts):
    # parts are (integer sum distribution, mass, number of selected edges).
    if len(parts) == 1:
        dist, mass, _ = parts[0]
        return Fraction(sum(v for k, v in dist.items() if min(k) > 0), mass)
    _require(len(parts) == 2, 'one or two recordings per draw')
    (left, lm, ln), (right, rm, rn) = parts
    if min(len(left), len(right)) == 1:
        numerator = sum(a * b for x, a in left.items() for y, b in right.items()
                        if all(u * rn + v * ln > 0 for u, v in zip(x, y)))
    else:
        # Orthant counting avoids a pairwise Cartesian product of state tables.
        # Object integers prevent overflow of combinatorial counts.
        _require(rn <= 6, 'nonfixed distribution exceeds six edges')
        side = 2 * rn + 1
        cube = np.zeros((side, side, side), dtype=object)
        for xyz, count in right.items():
            cube[tuple(v + rn for v in xyz)] += count
        for axis in range(3):
            cube = np.flip(np.cumsum(np.flip(cube, axis=axis), axis=axis), axis=axis)
        numerator = 0
        for xyz, count in left.items():
            lower = [(-v * rn) // ln + 1 for v in xyz]
            if any(v > rn for v in lower):
                continue
            index = tuple(max(v, -rn) + rn for v in lower)
            numerator += count * int(cube[index])
    return Fraction(numerator, lm * rm)


def _count_law(probabilities):
    # Newton identities for elementary symmetric coefficients of odds.
    # Deterministic wins are factored out, avoiding division by zero.
    fixed = sum(p == 1 for p in probabilities)
    odds = [p / (1 - p) for p in probabilities if 0 < p < 1]
    base = Fraction(1)
    for p in probabilities:
        if p < 1:
            base *= 1 - p
    powers = [sum((x ** k for x in odds), Fraction())
              for k in range(1, len(odds) + 1)]
    elementary = [Fraction(1)]
    for k in range(1, len(odds) + 1):
        elementary.append(sum(((-1) ** (j - 1) * elementary[k - j] * powers[j - 1]
                               for j in range(1, k + 1)), Fraction()) / k)
    pmf = [Fraction() for _ in range(len(probabilities) + 1)]
    for k, value in enumerate(elementary):
        pmf[k + fixed] = base * value
    _require(all(p >= 0 for p in pmf) and sum(pmf) == 1, 'count law mass')
    _require(sum((k * p for k, p in enumerate(pmf)), Fraction()) == sum(probabilities),
             'count law expectation')
    return pmf


def exact(record_map, design, method):
    """Return draw probabilities, count PMF and expected balanced cc fraction.

    Pass records(root, 'B') for B. Otherwise pass records(root, 'I'). No I/O.
    Empty support yields ({}, [Fraction(1)], Fraction(0)); that zero mean is a
    sentinel, not an estimate. Only H (0) and U (1) are accepted.
    """
    _require(design in ('I', 'B', 'P', 'C', 'CP', 'CT'), 'unknown design')
    _require(method in (0, 1) and isinstance(method, (int, np.integer)), 'method')
    _require(set(record_map) == {(d, r) for d in range(24) for r in range(2)},
             'all 48 recording keys required')
    by_draw, cc_draw = {}, []
    for d in range(24):
        parts, means = [], []
        for r in range(2):
            groups, pairs, votes = record_map[d, r]
            _require(len(groups) == 2 and all(list(g) == sorted(set(g)) for g in groups),
                     'sorted unique groups')
            _require(all(isinstance(i, (int, np.integer)) and 0 <= i < 30
                         for g in groups for i in g) and not set(groups[0]) & set(groups[1]),
                     'group slot indices')
            expected = sorted(p for g in groups for p in combinations(g, 2))
            _require(pairs == expected and len(votes) == len(pairs), 'complete ordered pairs')
            edges = _edge_votes(votes, method)
            if not edges or (design in ('C', 'CP', 'CT') and min(map(len, groups)) < 3):
                continue
            if design == 'CT':
                dist, mass = _triangles(groups, pairs, edges)
                count = 6
                cc = sum((Fraction(sum(int(votes[e, method, 2])
                                       for e, pair in enumerate(pairs)
                                       if pair[0] in group), comb(len(group), 2))
                          for group in groups), Fraction()) / 2
            else:
                count = min(6, len(edges)) if design in ('P', 'CP') else len(edges)
                if count == len(edges):
                    dist = {tuple(sum(v[j] for v in edges) for j in range(3)): 1}
                    mass = 1
                else:
                    dist, mass = _subset(edges, count)
                cc = Fraction(sum(int(v) for v in votes[:, method, 2]), len(edges))
            parts.append((dist, mass, count))
            means.append(cc)
        if parts:
            by_draw[d] = _win(parts)
            cc_draw.append(sum(means, Fraction()) / len(means))
    mean_cc = sum(cc_draw, Fraction()) / len(cc_draw) if cc_draw else Fraction()
    return by_draw, _count_law(list(by_draw.values())), mean_cc
