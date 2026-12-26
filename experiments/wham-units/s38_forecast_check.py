"""Independent verification of the S38 prequential forecast table."""
from functools import lru_cache
import math

import numpy as np

DIFFERENCES = []


@lru_cache(maxsize=1)
def _transition():
    angles = (np.arange(192) + 0.5) * (2.0 * math.pi / 192)
    delta = (angles[:, None] - angles[None, :] - 2.0 * math.pi / 3.0 + math.pi) % (2.0 * math.pi) - math.pi
    matrix = np.exp(-0.5 * (delta / 0.14) ** 2)
    return matrix / matrix.sum(axis=0, keepdims=True)


@lru_cache(maxsize=4096)
def _wave(signs, bridge):
    prior = np.full(192, 1.0 / 192)
    positive = np.arange(192) < 96
    total = 0.0
    transition = _transition()
    for j, sign in enumerate(signs):
        likelihood = np.where(positive == (sign == 1), 0.99, 0.01)
        prob = float(prior @ likelihood)
        if j >= bridge:
            total += math.log(prob)
        prior = transition @ (prior * likelihood / prob)
    return total


def _calculate(signs, bridge, L):
    scores = []
    for k in (2, 3, 4):
        for a in range(k):
            for q in (-1, 1):
                total = 0.0
                for j, sign in enumerate(signs):
                    prob = 0.5
                    if (L + j - a) % k == k - 1 and j >= k - 1:
                        prediction = q * math.prod(signs[j - k + 1:j])
                        prob = 0.9 if sign == prediction else 0.1
                    if j >= bridge:
                        total += math.log(prob)
                scores.append(total)
    scores.append((len(signs) - bridge) * math.log(0.5))
    scores.append(sum(math.log(0.5 if j == 0 else (0.8 if signs[j] == signs[j - 1] else 0.2))
                      for j in range(bridge, len(signs))))
    scores.append(_wave(signs, bridge))
    return scores


def check_forecast(signs, bridge, L, k, a, q, row):
    """Assert CSV forecast values against an independent calculation; return True."""
    assert isinstance(signs, tuple) and all(type(s) is int and s in (-1, 1) for s in signs)
    assert type(bridge) is int and 0 <= bridge <= len(signs)
    assert type(L) is int and L >= 0
    assert k in (0, 2, 3, 4)
    if k:
        assert type(a) is int and 0 <= a < k and q in (-1, 1)
    N = len(signs) - bridge
    assert int(row['N']) == N
    scores = _calculate(signs, bridge, L)
    observed = [float(x) for x in row['scores'].split()]
    assert len(observed) == 21
    DIFFERENCES.append(max(abs(x-y) for x,y in zip(observed,scores)))
    assert all(math.isfinite(x) and math.isclose(x, y, rel_tol=0.0, abs_tol=1e-8)
               for x, y in zip(observed, scores))
    fields = ('margin', 'vs_fair', 'vs_wave', 'vs_shift', 'vs_partition')
    if not k:
        assert all(row[field] == '' for field in fields)
        transfer = False
    else:
        partitions = [(width, offset, orientation) for width in (2, 3, 4)
                      for offset in range(width) for orientation in (-1, 1)]
        idx = partitions.index((k, a, q))
        score = scores[idx]
        other = [scores[i] for i in range(21) if i != idx]
        shifts = [scores[i] for i, (width, offset, _) in enumerate(partitions)
                  if width == k and offset != a]
        other_partitions = [scores[i] for i in range(18) if i != idx]
        expected = (score - max(other), score - scores[18], score - scores[20],
                    score - max(shifts), score - max(other_partitions))
        for field, value in zip(fields, expected):
            actual = float(row[field])
            assert math.isfinite(actual) and math.isclose(actual, value, rel_tol=0.0, abs_tol=1e-8), field
        transfer = N >= 48 and expected[0] >= math.log(100.0)
    assert row['transfer'] in ('0', '1') and int(row['transfer']) == int(transfer)
    return True


def toy():
    """Check causality, periodic phase ambiguity, and orientation on synthetic marks."""
    prefix = (1, 1, -1, -1, 1, -1, 1, -1, -1)
    future_a = (1, -1, 1, 1)
    future_b = (-1, 1, -1, -1)
    # Differences in later marks cannot change the already accumulated scores.
    for end in range(len(prefix) + 1):
        assert _calculate((prefix + future_a)[:end], 0, 0) == _calculate((prefix + future_b)[:end], 0, 0)
    ambiguous = _calculate((1, 1, -1) * 30, 3, 0)
    assert abs(ambiguous[4] - ambiguous[6]) < 1e-8
    assert abs(ambiguous[4] - ambiguous[8]) < 1e-8
    opposite = _calculate((1, 1, -1) * 30, 0, 0)
    assert opposite[4] > opposite[5]
    return True
