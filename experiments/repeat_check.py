"""Independent fractional-cover upper bound for weighted disjoint pairs."""

from fractions import Fraction
from itertools import combinations
import math

import numpy as np
from scipy.optimize import linprog


def upper(edges, budget=None):
    """Bound matching weight using a feasible fractional vertex cover."""
    if not edges or budget == 0:
        return 0.0
    if budget is not None and (not isinstance(budget, int) or budget < 0):
        raise ValueError("budget must be a nonnegative integer")
    vertices = sorted({v for i, j, _ in edges for v in (i, j)})
    index = {v: k for k, v in enumerate(vertices)}
    n = len(vertices)
    c = np.ones(n + (budget is not None))
    if budget is not None:
        c[-1] = budget
    a = np.zeros((len(edges), len(c)))
    for row, (i, j, w) in enumerate(edges):
        if i == j or not math.isfinite(w) or w <= 0:
            raise ValueError("edges must join distinct vertices with positive finite weights")
        a[row, index[i]] = a[row, index[j]] = -1
        if budget is not None:
            a[row, -1] = -1
    result = linprog(c, A_ub=a, b_ub=[-w for _, _, w in edges],
                     bounds=(0, None), method="highs")
    if not result.success:
        raise RuntimeError(f"fractional cover failed: {result.message}")
    prices = [max(0.0, float(x)) for x in result.x]
    # Check using exact representations of the floats, repairing every deficit.
    exact = Fraction.from_float
    for i, j, w in edges:
        k = index[i]
        while exact(prices[k]) + exact(prices[index[j]]) + (
            exact(prices[-1]) if budget is not None else Fraction(0)
        ) < exact(float(w)):
            deficit = exact(float(w)) - exact(prices[k]) - exact(prices[index[j]])
            if budget is not None:
                deficit -= exact(prices[-1])
            prices[k] = math.nextafter(prices[k] + float(deficit), math.inf)
    objective = sum((exact(x) for x in prices[:n]), Fraction(0))
    if budget is not None:
        objective += budget * exact(prices[-1])
    bound = float(objective)
    if exact(bound) < objective:
        bound = math.nextafter(bound, math.inf)
    return bound


def selfcheck():
    def enumerate_best(edges, budget=None):
        best = 0.0
        for size in range(min(len(edges), budget if budget is not None else len(edges)) + 1):
            for subset in combinations(edges, size):
                vertices = [v for i, j, _ in subset for v in (i, j)]
                if len(vertices) == len(set(vertices)):
                    best = max(best, math.fsum(w for _, _, w in subset))
        return best

    cases = [([], None), ([(0, 1, 3.0)], 0),
             ([(0, 1, 1.0), (1, 2, 1.0), (2, 0, 1.0)], None),
             ([(0, 1, 4.0), (2, 3, 3.0), (1, 2, 5.0)], 1),
             ([(0, 1, 0.1), (1, 2, 0.2), (2, 3, 0.3)], None)]
    for edges, budget in cases:
        assert upper(edges, budget) >= enumerate_best(edges, budget)
    triangle = cases[2][0]
    assert upper(triangle) > enumerate_best(triangle)
    assert math.isclose(upper(cases[3][0], 1), 5.0)
    print("selfcheck passed")


if __name__ == "__main__":
    selfcheck()
