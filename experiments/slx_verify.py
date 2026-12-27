"""Independent scalar audit for gap-transfer models."""
from bisect import bisect_right
from collections import defaultdict
import math
import statistics

import numpy as np

_A = (0.05, 0.10, 0.20, 0.40)
_Q = (0.5, 0.8, 1.25, 2.0)


def _event(g, j):
    previous = g[j - 1]
    return (bisect_right(_A, previous),
            bisect_right(_Q, previous / statistics.median(g[:j - 1])),
            bisect_right(_Q, previous / g[j - 2])), bisect_right(_Q, g[j] / previous)


def _counts(rows):
    counts = [defaultdict(lambda: [0] * 5) for _ in range(4)]
    for _, _, n, _, gaps in rows:
        for j in range(2, n - 1):
            x, y = _event(gaps, j)
            for level in range(4):
                counts[level][x[:level]][y] += 1
    return counts


def _probabilities(counts, x):
    global_counts = counts[0].get((), [0] * 5)
    total = sum(global_counts)
    p = [(c + 1) / (total + 5) for c in global_counts]
    result = [p]
    for level in range(1, 4):
        c = counts[level].get(x[:level])
        if c is not None:
            total = sum(c)
            p = [(c[i] + 10 * p[i]) / (total + 10) for i in range(5)]
        result.append(p)
    return result


class Audit:
    def __init__(self, train):
        rows = list(train)
        self._true = _counts(rows)
        self._decoys = []
        for b in range(16):
            shuffled = [(k, date, n, kind, tuple(np.random.default_rng(
                20261227 + 100000 * b + k).permutation(gaps)))
                for k, date, n, kind, gaps in rows]
            self._decoys.append(_counts(shuffled))
        self._cache = {}

    def score(self, g, j):
        x, y = _event(g, j)
        if x not in self._cache:
            true = _probabilities(self._true, x)
            decoys = [_probabilities(c, x)[3] for c in self._decoys]
            mean_decoy = [sum(p[i] for p in decoys) / 16 for i in range(5)]
            self._cache[x] = true, mean_decoy
        true, mean_decoy = self._cache[x]
        probabilities = [p[y] for p in true] + [0.9 if y == 2 else 0.025, mean_decoy[y]]
        return x, y, tuple(-math.log2(p) for p in probabilities)


def _test():
    assert [bisect_right(_Q, x) for x in (0.49, 0.5, 0.8, 1.25, 2.0)] == [0, 1, 2, 3, 4]
    assert [bisect_right(_A, x) for x in (0.049, 0.05, 0.1, 0.2, 0.4)] == [0, 1, 2, 3, 4]
    empty = Audit([])
    x, y, loss = empty.score((0.1, 0.1, 0.1), 2)
    assert x == (2, 2, 2) and y == 2
    assert all(math.isclose(v, math.log2(5)) for v in loss[:4] + loss[5:])
    assert math.isclose(loss[4], -math.log2(.9))
    rows = [(7, 'd', 5, 't', (.1, .1, .1, .1, .1))]
    audit = Audit(rows)
    x, y, loss = audit.score((.1, .1, .1, 9., 10.), 2)
    assert (x, y, loss) == audit.score((.1, .1, .1, 900., .001), 2)
    assert math.isclose(loss[0], -math.log2(3 / 7))
    p = 3 / 7
    for level in range(1, 4):
        p = (2 + 10 * p) / 12
        assert math.isclose(loss[level], -math.log2(p))
    assert math.isclose(loss[5], loss[3])
    _, y, loss = audit.score((.1, .1, .3), 2)
    assert y == 4 and math.isclose(loss[4], -math.log2(.025))
    missing = _probabilities(audit._true, (4, 4, 4))
    assert missing[0] == missing[1] == missing[2] == missing[3]
    assert all(math.isclose(sum(p), 1.0) for p in missing)
    print('slx_verify: synthetic tests passed')


if __name__ == '__main__':
    _test()
