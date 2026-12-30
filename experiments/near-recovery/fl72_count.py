"""Independent cell and plant tally with synthetic checks for FL72."""

from __future__ import annotations

from fractions import Fraction
from math import floor
from typing import Mapping, Sequence


_LIMIT = Fraction(298, 100)


def _lag(value: str) -> Fraction:
    """Parse a decimal lag without introducing floating-point rounding."""
    return Fraction(value.strip())


def _ratio(j: int, w: int, early: int, late: int, hit_early: int, hit_late: int) -> Fraction:
    """Return (2J/W) / (early success rate / late success rate)."""
    return Fraction(2 * j * early * hit_late, w * late * hit_early)


def _fewest_down(j: int, w: int, early: int, late: int, hit_early: int, hit_late: int) -> int | None:
    """Remove the fewest late hits that brings the ratio down to the limit."""
    if hit_early <= 0:
        return None
    for removed in range(hit_late):  # leave at least one late success
        if _ratio(j, w, early, late, hit_early, hit_late - removed) <= _LIMIT:
            return removed
    return None


def _fewest_up(j: int, w: int, early: int, late: int, hit_early: int, hit_late: int) -> int | None:
    """Remove the fewest early hits that brings the ratio up to the limit."""
    if hit_late <= 0:
        return None
    for removed in range(hit_early):  # leave at least one early success
        if _ratio(j, w, early, late, hit_early - removed, hit_late) >= _LIMIT:
            return removed
    return None


def count(
    cases: Sequence[Mapping[str, str]],
    plants: Sequence[Mapping[str, str]],
) -> tuple[int, int, int, int, int, int, int | None, int | None]:
    """Count distinct cells and success rates.

    ``J`` contains distinct case keys with a lag below one.  ``W`` contains
    distinct case-key/floor(lag) cells for lags in [1, 3).  Plant rows supply
    the early/late denominators; successes are classified by their lag, with
    every lag at least one classified late.
    """
    j_cells: set[tuple[str, str, str, str]] = set()
    w_cells: set[tuple[str, str, str, str, int]] = set()
    for row in cases:
        lag = _lag(row["lag"])
        key = (row["encounter"], row["recorder"], row["recording"], row["later"])
        if lag >= 0 and lag < 1:
            j_cells.add(key)
        elif lag >= 1 and lag < 3:
            w_cells.add(key + (floor(lag),))

    j = len(j_cells)
    w = len(w_cells)
    early = 0
    late = 0
    hit_early = 0
    hit_late = 0
    for plant in plants:
        lag = _lag(plant["lag"])
        if lag >= 0 and lag < 1:
            early += 1
            if plant["told_apart"] == "1":
                hit_early += 1
        elif lag >= 1:
            late += 1
            if plant["told_apart"] == "1":
                hit_late += 1

    if j <= 0 or w <= 0 or early <= 0 or late <= 0:
        return (j, w, early, late, hit_early, hit_late, None, None)
    n_down = _fewest_down(j, w, early, late, hit_early, hit_late)
    n_up = _fewest_up(j, w, early, late, hit_early, hit_late)
    return (j, w, early, late, hit_early, hit_late, n_down, n_up)


def _tests() -> None:
    cases = [
        {"encounter": "e", "recorder": "r", "recording": "a", "later": "x", "lag": "0"},
        {"encounter": "e", "recorder": "r", "recording": "a", "later": "x", "lag": "0.9999"},
        {"encounter": "e", "recorder": "r", "recording": "a", "later": "x", "lag": "1"},
        {"encounter": "e", "recorder": "r", "recording": "a", "later": "x", "lag": "1.9999"},
        {"encounter": "e", "recorder": "r", "recording": "a", "later": "x", "lag": "3.0000"},
        {"encounter": "f", "recorder": "r", "recording": "b", "later": "y", "lag": "2"},
    ]
    plants = [
        {"lag": "0.5", "told_apart": "1"},
        {"lag": "0.7", "told_apart": "1"},
        {"lag": "1", "told_apart": "1"},
        {"lag": "2.5", "told_apart": "1"},
        {"lag": "3.0000", "told_apart": "1"},
        {"lag": "0.2", "told_apart": "0"},
    ]
    # One J cell, two W cells; 3 early and 3 late plant rows, with 2 and 3 hits.
    # The 3.0000 hit is late for the rate, while it is not a W cell.
    assert count(cases, plants) == (1, 2, 3, 3, 2, 3, 0, 1)

    # Exact boundary: 2*149/100 is exactly 2.98 in both directions.
    boundary_cases = [
        {"encounter": f"e{i}", "recorder": "r", "recording": "a", "later": "x", "lag": "0"}
        for i in range(149)
    ] + [
        {"encounter": f"w{i}", "recorder": "r", "recording": "a", "later": "x", "lag": "1"}
        for i in range(100)
    ]
    assert count(boundary_cases, [{"lag": "0", "told_apart": "1"}, {"lag": "1", "told_apart": "1"}]) == (149, 100, 1, 1, 1, 1, 0, 0)

    # Repeated cells are deduplicated; no late W cell is impossible.
    repeated = boundary_cases + [boundary_cases[0], boundary_cases[149]]
    assert count(repeated, [{"lag": "0", "told_apart": "1"}, {"lag": "1", "told_apart": "1"}]) == (149, 100, 1, 1, 1, 1, 0, 0)
    assert count(repeated[:149], [{"lag": "0", "told_apart": "1"}]) == (149, 0, 1, 0, 1, 0, None, None)

    # Unequal denominators and a nonzero down correction: ratio starts at 6,
    # and three of four late hits must be removed to reach the limit.
    down_cases = [
        {"encounter": "e", "recorder": "r", "recording": "a", "later": "x", "lag": "0"},
        {"encounter": "e", "recorder": "r", "recording": "a", "later": "x", "lag": "1"},
    ]
    down_plants = ([{"lag": "0", "told_apart": "1"}] +
                   [{"lag": "0", "told_apart": "0"}] * 2 +
                   [{"lag": "1", "told_apart": "1"}] * 4)
    assert count(down_cases, down_plants) == (1, 1, 3, 4, 1, 4, 3, 0)


if __name__ == "__main__":
    _tests()
    print("fl72_count: synthetic boundary and deduplication tests passed")
