"""Small independent checker for the listener depth bounds.

The checker intentionally keeps the calculation scalar and mirrors the plan's
added-one empirical probabilities.  ``real`` has shape (5, 2, 9), with the
second axis ordered U, V; ``null`` has shape (999, 5, 2, 9).
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np


_EPS = 1.0e-9
_N_NULL = 999
_DEPTH_MOVES = range(2, 5)
_CUES = range(9)


def _check_shapes(real: np.ndarray, null: np.ndarray) -> None:
    if real.shape != (5, 2, 9):
        raise ValueError(f"real must have shape (5, 2, 9), got {real.shape}")
    if null.shape != (999, 5, 2, 9):
        raise ValueError(f"null must have shape (999, 5, 2, 9), got {null.shape}")


def _score(u: float, v: float) -> float:
    return u / math.sqrt(v + _EPS)


def _mean_sd(values: list[float]) -> tuple[float, float]:
    mean = math.fsum(values) / len(values)
    variance = math.fsum((value - mean) ** 2 for value in values) / len(values)
    return mean, math.sqrt(variance)


def _empirical_one_sided(slides: list[float], threshold: float, *, lower: bool) -> float:
    if lower:
        hits = sum(value <= threshold for value in slides)
    else:
        hits = sum(value >= threshold for value in slides)
    return (hits + 1) / (len(slides) + 1)


def verify(real: np.ndarray, null: np.ndarray) -> tuple[float, int, float, float]:
    """Return the 27-cell simultaneous bound and both 24-cell p-values.

    The tuple is ``(critical27, count27, p24slide, p24normal)``.  The common
    critical value is the 950th order statistic (one-based) of the 999 maxima,
    and an interval is counted only when both endpoints are strictly within
    ``[-10, 10]``.
    """

    _check_shapes(real, null)
    normal = NormalDist()
    standardized_by_draw: list[list[float]] = [[] for _ in range(_N_NULL)]
    cells: list[tuple[float, float, list[float]]] = []

    for move in _DEPTH_MOVES:
        for cue in _CUES:
            real_v = float(real[move, 1, cue])
            real_score = _score(float(real[move, 0, cue]), real_v)
            null_scores = [
                _score(float(null[draw, move, 0, cue]), float(null[draw, move, 1, cue]))
                for draw in range(_N_NULL)
            ]
            null_mean, null_sd = _mean_sd(null_scores)
            denominator = math.sqrt(real_v + _EPS)
            b = (real_score - null_mean) / denominator
            se = null_sd / denominator
            # The slid errors are expressed in the same b units as the real
            # effect, while their centring/scaling is done on score space.
            slides = [(value - null_mean) / denominator for value in null_scores]
            # Store standardized slides for the simultaneous max statistic.
            cells.append((b, se, slides))
            if null_sd == 0.0:
                standardized = [0.0] * _N_NULL
            else:
                standardized = [
                    (value - null_mean) / null_sd for value in null_scores
                ]
            for draw, value in enumerate(standardized):
                standardized_by_draw[draw].append(value)

    maxima = [max(abs(value) for value in draw_values) for draw_values in standardized_by_draw]
    critical27 = sorted(maxima)[949]
    count27 = sum(
        (b - critical27 * se > -10.0) and (b + critical27 * se < 10.0)
        for b, se, _ in cells
    )

    cell_p_slide: list[float] = []
    cell_p_normal: list[float] = []
    for b, se, slides in cells:
        if se <= 0.0:
            # A degenerate null has no usable standard error.  Treat the
            # corresponding boundary test conservatively.
            p_slide = 1.0
            p_normal = 1.0
        else:
            # Slides are in metres. Compare to distances in metres too.
            p_plus = _empirical_one_sided(slides, (b - 10.0), lower=True)
            p_minus = _empirical_one_sided(slides, (b + 10.0), lower=False)
            p_slide = max(p_plus, p_minus)
            p_normal = max(
                normal.cdf((b - 10.0) / se),
                1.0 - normal.cdf((b + 10.0) / se),
            )
        cell_p_slide.append(p_slide)
        cell_p_normal.append(p_normal)

    p24slide = min(1.0, 4.0 * sorted(cell_p_slide)[23])
    p24normal = min(1.0, 4.0 * sorted(cell_p_normal)[23])
    return critical27, count27, p24slide, p24normal
