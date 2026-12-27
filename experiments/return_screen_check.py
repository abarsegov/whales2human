"""Direct exhaustive quality-rule enumeration for RS-04.

The public entry point is ``check(path, issued)``.  It deliberately contains
no forecasting or search over outcomes: ``issued`` supplies the fixed cases
and their already-computed savings.
"""

from __future__ import annotations

import csv
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
from typing import Iterable


Issued = tuple[str, int, float, bool]


def _duration_ms(value: str) -> int:
    seconds = Decimal(value.strip())
    milliseconds = (seconds * Decimal(1000)).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    if milliseconds <= 0:
        raise ValueError("duration must round to a positive number of milliseconds")
    return int(milliseconds)


def _field(fieldnames: list[str], wanted: str) -> str:
    wanted_lower = wanted.lower()
    for name in fieldnames:
        if name.strip().lower() == wanted_lower:
            return name
    raise ValueError(f"CSV is missing {wanted!r} column")


def _read_quality(path: Path, wanted: set[int]) -> dict[int, tuple[int, int]]:
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV has no header")
        key_name = next((name for name in reader.fieldnames if name.strip() == ""), None)
        if key_name is None:
            raise ValueError("CSV must have an empty-header key column")
        click_name = _field(reader.fieldnames, "ClickN")
        duration_name = next(
            (
                name
                for name in reader.fieldnames
                if name.strip().lower() in {"duration", "duration_s", "duration (s)"}
            ),
            None,
        )
        if duration_name is None:
            raise ValueError("CSV is missing duration column")

        rows: dict[int, tuple[int, int]] = {}
        for row in reader:
            raw_key = (row.get(key_name) or "").strip()
            if not raw_key:
                continue
            key = int(raw_key)
            if key not in wanted:
                continue
            if row['label'] != 'RC':
                raise ValueError('not a regular mark')
            if key in rows:
                raise ValueError(f"duplicate CSV key: {key}")
            raw_count = Decimal((row.get(click_name) or "").strip())
            clicks = int(raw_count)
            if clicks != raw_count:
                raise ValueError('nonintegral count')
            duration_ms = _duration_ms(row.get(duration_name) or "")
            rows[key] = (clicks, duration_ms)
        return rows


def _mean(values: Iterable[float]) -> float:
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def check(path: Path, issued: list[Issued]) -> dict[frozenset[int], tuple[float, float]]:
    """Enumerate every distinct common rectangular RC inclusion set.

    A rule accepts a weak case when ``ClickN >= min_clicks`` and its exact
    clicks-per-second density is no greater than ``max_density``.  Original
    graded cases are always retained.  Thresholds are shared by both dates.
    """

    rows = _read_quality(Path(path), {item[1] for item in issued})
    if not issued:
        raise ValueError("issued must contain at least one case")

    by_key: dict[int, Issued] = {}
    for item in issued:
        if len(item) != 4:
            raise ValueError("each issued item must be (date, key, saving, original)")
        date, key, saving, original = item
        if date not in {"182", "186"}:
            raise ValueError(f"unexpected date: {date!r}")
        if not isinstance(key, int) or isinstance(key, bool):
            raise TypeError("next-label key must be an integer")
        if key in by_key:
            raise ValueError(f"duplicate issued key: {key}")
        if key not in rows:
            raise KeyError(f"issued key not found in CSV: {key}")
        if not isinstance(original, bool):
            raise TypeError("is_original_graded must be bool")
        clicks, ms = rows[key]
        if original != (clicks >= 5 and clicks * 1000 <= 5 * ms):
            raise ValueError('original grade differs')
        by_key[key] = (date, key, float(saving), original)

    original_keys = frozenset(key for key, item in by_key.items() if item[3])
    weak = [item for item in by_key.values() if not item[3]]

    # The minimum-count domain is the requested inclusive 0..5 range.  For
    # density, 5 and every observed exact density at least 5 suffice; a
    # threshold between adjacent densities gives the same inclusion set.
    min_counts = range(0, 6)
    densities = {
        Fraction(rows[item[1]][0] * 1000, rows[item[1]][1])
        for item in weak
    }
    max_densities = {Fraction(5, 1)} | {density for density in densities if density >= 5}

    result: dict[frozenset[int], tuple[float, float]] = {}
    for min_clicks in min_counts:
        for max_density in max_densities:
            included = set(original_keys)
            for date, key, _saving, _original in weak:
                clicks, duration_ms = rows[key]
                density = Fraction(clicks * 1000, duration_ms)
                if clicks >= min_clicks and density <= max_density:
                    included.add(key)
            included_keys = frozenset(included)
            if included_keys in result:
                continue
            result[included_keys] = (
                _mean(by_key[key][2] for key in included_keys if by_key[key][0] == "182"),
                _mean(by_key[key][2] for key in included_keys if by_key[key][0] == "186"),
            )

    return result
