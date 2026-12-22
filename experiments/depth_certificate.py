"""Certify an in-sample improvement ceiling, never a prediction.

Exact rational Lagrange bounds enforce monotonicity through nonnegative
running gradient multipliers. The separable dual is maximized over the
nonnegative box, including the unbounded case. Returned floats are rounded
outward. No fitting algorithm is used.
"""

from fractions import Fraction
import math


def certify(q, r, w, u, odd=False, cap=None):
    try:
        q, r, w, u = [list(map(Fraction, seq)) for seq in (q, r, w, u)]
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError('inputs must be finite rational numbers') from exc
    n = len(q)
    if not n or any(len(seq) != n for seq in (r, w, u)):
        raise ValueError('inputs must have equal nonzero length')
    if any(x <= 0 for x in w) or sum(w) != 1:
        raise ValueError('weights must be positive and sum exactly to one')
    if cap is not None and cap != Fraction(1, 2):
        raise ValueError('cap must be None or 0.5')
    cap = None if cap is None else Fraction(1, 2)
    groups = {}
    for qi, ri, wi, ui in zip(q, r, w, u):
        if not qi:
            if ui:
                raise ValueError('nonzero response at zero cue')
            continue
        sign = 1 if qi > 0 else -1
        x = sign * ui
        if x < 0 or (cap is not None and x > cap):
            raise ValueError('response outside feasible range')
        groups.setdefault((0 if odd else sign, abs(qi)), []).append((wi, sign * ri, x))
    lower = sum((wi * (2 * ri * ui - ui * ui) for ri, wi, ui in zip(r, w, u)), Fraction())
    upper = Fraction()
    for side in {key[0] for key in groups}:
        rows = []
        for key in sorted(key for key in groups if key[0] == side):
            entries = groups[key]
            x = entries[0][2]
            if any(e[2] != x for e in entries):
                raise ValueError('tied cues have different responses')
            rows.append((sum(e[0] for e in entries), sum(e[0] * e[1] for e in entries), x))
        if any(rows[i][2] > rows[i + 1][2] for i in range(len(rows) - 1)):
            raise ValueError('response is not monotone')
        multiplier = Fraction()
        lambdas = []
        for weight, target, x in rows[:-1]:
            multiplier = max(Fraction(), multiplier + 2 * (target - weight * x))
            lambdas.append(multiplier)
        for i, (weight, target, x) in enumerate(rows):
            linear = 2 * target + (lambdas[i - 1] if i else 0) - (lambdas[i] if i < len(lambdas) else 0)
            optimum = max(Fraction(), linear / (2 * weight))
            if cap is not None:
                optimum = min(cap, optimum)
            upper += linear * optimum - weight * optimum * optimum
    scale = 1 + abs(lower) + abs(upper)
    if upper - lower > Fraction(1, 10**10) * scale:
        raise ValueError('proposed response is not certified optimal')
    try:
        return math.nextafter(float(lower), -math.inf), math.nextafter(float(upper), math.inf)
    except OverflowError as exc:
        raise ValueError('bound exceeds float range') from exc
