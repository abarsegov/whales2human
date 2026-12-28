"""Small, data-free verification helpers for next-bearing analyses.

The module deliberately has no project or third-party dependencies.  Its
public functions are :func:`slope` and :func:`gains`.
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Hashable, Iterable, Sequence


Trace = Sequence[tuple[float, float]]
Row = tuple[Hashable, float, float, int]


def slope(trace: Trace) -> tuple[float, float]:
    """Return ``(clipped_z, physical_slope)`` for an angular trace.

    ``physical_slope`` is in unwrapped degrees per minute.  The slope is
    computed independently from all unordered observation pairs.  Residual
    variance uses an ordinary intercept fit, with a 0.05 degree residual noise
    floor, and the resulting z score is clipped to ``[-3, 3]``.
    """

    n = len(trace)
    if n < 3:
        raise ValueError("trace needs at least three observations")

    minutes = [float(t) / 60.0 for t, _ in trace]
    values = [float(y) for _, y in trace]
    pair_dt_sq = 0.0
    pair_dt_dy = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            dt = minutes[j] - minutes[i]
            pair_dt_sq += dt * dt
            pair_dt_dy += dt * (values[j] - values[i])
    if pair_dt_sq == 0.0:
        raise ValueError("trace times must not all be equal")
    physical = pair_dt_dy / pair_dt_sq

    mean_x = sum(minutes) / n
    mean_y = sum(values) / n
    intercept = mean_y - physical * mean_x
    sse = sum((y - (intercept + physical * x)) ** 2
              for x, y in zip(minutes, values))
    centered_ss = sum((x - mean_x) ** 2 for x in minutes)
    if centered_ss == 0.0:
        raise ValueError("trace times must not all be equal")
    residual_variance = max(sse / (n - 2), 0.05 ** 2)
    se = math.sqrt(2.0 * residual_variance / centered_ss)
    z = physical / se
    return (max(-3.0, min(3.0, z)), physical)


def gains(rows: Iterable[Row]) -> tuple[float, float]:
    """Return equal-run mean Brier improvements for own and shrink models.

    Each row supplies ``(run, past_focal_z, projected_other_z, target01)``.
    Rows are averaged within a run first, then run means are averaged equally.
    The returned values are ``(own_loss - combo_loss,
    shrink_loss - combo_loss)``.
    """

    by_run: dict[Hashable, list[tuple[float, float]]] = defaultdict(list)
    for run, focal, other, target in rows:
        if target not in (0, 1):
            raise ValueError("target01 must be 0 or 1")
        own = 0.5 + float(focal) / 8.0
        shrink = 0.5 + 0.75 * float(focal) / 8.0
        combo = 0.5 + (0.75 * float(focal) + 0.25 * float(other)) / 8.0
        by_run[run].append(((own - target) ** 2 - (combo - target) ** 2,
                            (shrink - target) ** 2 - (combo - target) ** 2))
    if not by_run:
        raise ValueError("rows must not be empty")
    run_means = [
        (sum(a for a, _ in values) / len(values),
         sum(b for _, b in values) / len(values))
        for values in by_run.values()
    ]
    return (sum(a for a, _ in run_means) / len(run_means),
            sum(b for _, b in run_means) / len(run_means))


def _self_test() -> None:
    # A linear trace has the requested physical slope and a positive z score.
    linear = [(0.0, 10.0), (60.0, 12.0), (120.0, 14.0), (180.0, 16.0)]
    z, physical = slope(linear)
    assert math.isclose(physical, 2.0, rel_tol=0.0, abs_tol=1e-12)
    assert z == 3.0  # the exact line is clipped at the public bound

    # Reflection reverses both slope and z, while preserving their magnitudes.
    reflected = [(t, -y) for t, y in linear]
    rz, rphysical = slope(reflected)
    assert math.isclose(rphysical, -physical, rel_tol=0.0, abs_tol=1e-12)
    assert math.isclose(rz, -z, rel_tol=0.0, abs_tol=1e-12)

    # Equal-run averaging must not let the larger run dominate.
    rows = [
        ("large", 0.0, 0.0, 0),
        ("large", 0.0, 0.0, 0),
        ("large", 0.0, 0.0, 0),
        ("small", 0.0, 8.0, 1),
    ]
    got = gains(rows)
    assert math.isclose(got[0], (0.0 + 0.1875) / 2.0, abs_tol=1e-12)
    assert math.isclose(got[1], (0.0 + 0.1875) / 2.0, abs_tol=1e-12)


if __name__ == "__main__":
    _self_test()
    print("nbq_verify: self-tests passed")
