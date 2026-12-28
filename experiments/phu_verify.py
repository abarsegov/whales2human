"""Independent stdlib point-estimate verifier.

The implementation intentionally has no project imports or data-file access.
"""

from __future__ import annotations

from collections import defaultdict
from statistics import mean
from typing import Iterable, Mapping


def _number(value: object) -> float:
    return float(value)


def _kind(value: object) -> int:
    return int(value)


def _aggregate(values: list[float], buzzes: list[str], equal: bool) -> float:
    if not values:
        raise ValueError("at least one event row is required")
    if not equal:
        return mean(values)
    by_buzz: dict[str, list[float]] = defaultdict(list)
    for value, buzz in zip(values, buzzes):
        by_buzz[str(buzz)].append(value)
    return mean(mean(group) for group in by_buzz.values())


def estimate(
    events: Iterable[Mapping[str, object]],
    calm: Iterable[Mapping[str, object]],
    equal: bool,
    matched: bool,
) -> tuple[float, float, float, float]:
    """Return ``(k, scale, raw_ratio, resid_ratio)``.

    ``events`` and ``calm`` rows use numeric strings (or numeric values) for
    their numeric fields.  Event rows additionally require a ``buzz`` id.
    """
    event_rows = list(events)
    calm_rows = list(calm)
    if not calm_rows:
        raise ValueError("at least one calm row is required")
    if not event_rows:
        raise ValueError("at least one event row is required")

    calm_before = [_number(row["before"]) for row in calm_rows]
    denominator = sum(value * value for value in calm_before)
    if denominator == 0.0:
        raise ValueError("calm before values have zero sum of squares")
    k = sum(
        _number(row["before"]) * _number(row["after"])
        for row in calm_rows
    ) / denominator
    # Baseline residual means are stratified by calm kind, with a global
    # fallback when an event's kind is absent from calm.  Keep both baselines:
    # raw uses b=1, while residual uses the fitted calm slope b=k.
    residual_global: dict[float, float] = {
        1.0: mean(_number(row["after"]) - _number(row["before"]) for row in calm_rows),
        k: mean(_number(row["after"]) - k * _number(row["before"]) for row in calm_rows),
    }
    residual_by_kind: dict[float, dict[int, float]] = {1.0: {}, k: {}}
    scale_global = mean(
        _number(row["had_it_turned"]) - _number(row["after"])
        for row in calm_rows
    )
    scale_by_kind: dict[int, float] = {}
    residual_groups: dict[float, dict[int, list[float]]] = {
        1.0: defaultdict(list),
        k: defaultdict(list),
    }
    scale_groups: dict[int, list[float]] = defaultdict(list)
    for row in calm_rows:
        kind = _kind(row["kind"])
        before = _number(row["before"])
        after = _number(row["after"])
        residual_groups[1.0][kind].append(after - before)
        residual_groups[k][kind].append(after - k * before)
        scale_groups[kind].append(
            _number(row["had_it_turned"]) - _number(row["after"])
        )
    residual_by_kind = {
        baseline: {kind: mean(values) for kind, values in groups.items()}
        for baseline, groups in residual_groups.items()
    }
    scale_by_kind = {kind: mean(values) for kind, values in scale_groups.items()}

    raw_differences: list[float] = []
    resid_differences: list[float] = []
    scales: list[float] = []
    buzzes: list[str] = []
    for row in event_rows:
        kind = _kind(row["kind"])
        before = _number(row["before"])
        after = _number(row["after"])
        raw = after - before
        residual = after - k * before
        raw_differences.append(raw - residual_by_kind[1.0].get(kind, residual_global[1.0]))
        resid_differences.append(residual - residual_by_kind[k].get(kind, residual_global[k]))
        scales.append(scale_by_kind.get(kind, scale_global))
        buzzes.append(str(row["buzz"]))

    scale = scale_global if not matched else _aggregate(scales, buzzes, equal)
    if scale == 0.0:
        raise ValueError("scale is zero")
    raw_ratio = _aggregate(raw_differences, buzzes, equal) / scale
    resid_ratio = _aggregate(resid_differences, buzzes, equal) / scale
    return float(k), float(scale), float(raw_ratio), float(resid_ratio)


def _check_close(actual: float, expected: float, label: str) -> None:
    if abs(actual - expected) > 1e-12:
        raise AssertionError(f"{label}: {actual!r} != {expected!r}")


def _synthetic_checks() -> None:
    # Planted effect: residuals are 1 and 3, with calm kind-specific means 0;
    # equal=False therefore gives 2, and the unmatched global scale is 2.
    calm = [
        {"kind": "0", "before": "1", "after": "1", "had_it_turned": "3"},
        {"kind": "1", "before": "2", "after": "2", "had_it_turned": "4"},
    ]
    events = [
        {"kind": "0", "before": "1", "after": "2", "buzz": "a"},
        {"kind": "1", "before": "2", "after": "5", "buzz": "b"},
    ]
    k, scale, raw, resid = estimate(events, calm, False, False)
    _check_close(k, 1.0, "k")
    _check_close(scale, 2.0, "scale")
    _check_close(raw, 1.0, "raw ratio")
    _check_close(resid, 1.0, "resid ratio")

    # Unequal row multiplicities: equal buzz weighting is  (1 + 3) / 2 = 2,
    # while row weighting is (1 + 1 + 3) / 3 = 5/3.
    many = events + [{"kind": "0", "before": "1", "after": "2", "buzz": "a"}]
    _, _, row_raw, _ = estimate(many, calm, False, False)
    _, _, buzz_raw, _ = estimate(many, calm, True, False)
    _check_close(row_raw, 5.0 / 3.0 / 2.0, "unequal row weighting")
    _check_close(buzz_raw, 1.0, "equal buzz weighting")

    # Different kind scales use matched, event-weighted scale means.
    calm_scaled = [
        {"kind": "0", "before": "1", "after": "1", "had_it_turned": "3"},
        {"kind": "1", "before": "2", "after": "2", "had_it_turned": "6"},
    ]
    _, matched_scale, _, _ = estimate(events, calm_scaled, False, True)
    _check_close(matched_scale, 3.0, "matched kind scale")

    # Missing calm stratum falls back to the global residual and scale means.
    missing = [{"kind": "9", "before": "1", "after": "3", "buzz": "z"}]
    _, missing_scale, missing_raw, _ = estimate(missing, calm, False, False)
    _check_close(missing_scale, 2.0, "fallback scale")
    _check_close(missing_raw, 1.0, "fallback residual")


if __name__ == "__main__":
    _synthetic_checks()
    print("phu_verify: synthetic checks passed")
