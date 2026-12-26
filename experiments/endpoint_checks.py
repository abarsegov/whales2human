"""Independent HE-04 endpoint categorisation checks.

The input is deliberately only the concatenated, trimmed A-tag marks.  Run
identifiers are neither required nor consulted: a run boundary is the first
forward inter-mark gap of at least ``GAP_US``.
"""

from __future__ import annotations

from collections import Counter
from typing import Iterable, Mapping, Sequence


US = 1
SECOND_US = 1_000_000
ANCHOR_US = 90 * SECOND_US
HORIZON_US = 600 * SECOND_US
GAP_US = 480 * SECOND_US
_CATEGORIES = frozenset(("past", "inside", "persist", "unknown"))


def _category(marks: Sequence[int], t: int) -> str:
    """Return the HE-04 category for one B trigger ``t``.

    The anchor is the final A mark strictly before ``t - 90 s``.  Starting at
    that mark, the first adjacent gap >= 480 s identifies the endpoint as the
    mark immediately before the gap.  Without a successor, a mark past the
    horizon still establishes persistence. Earlier truncation is unknown.
    """

    anchor_limit = t - ANCHOR_US
    anchor = -1
    for i, mark in enumerate(marks):
        if mark < anchor_limit:
            anchor = i
        else:
            break
    if anchor < 0:
        return "unknown"

    endpoint = None
    previous = marks[anchor]
    for mark in marks[anchor + 1 :]:
        if mark - previous >= GAP_US:
            endpoint = previous
            break
        previous = mark
    if endpoint is None:
        return "persist" if previous > t + HORIZON_US else "unknown"
    if endpoint <= t:
        return "past"
    if endpoint <= t + HORIZON_US:
        return "inside"
    return "persist"


def verify(tags: Mapping[str, Sequence[int]], cases: Iterable[Mapping[str, object]]) -> dict:
    """Categorise cases and return JSON-compatible aggregate counts.

    Each case has ``atag`` (tag key), ``t`` (integer microseconds), and ``cat``
    (the expected category).  The result includes a confusion matrix and
    marginal counts so callers can independently audit every discrepancy.
    """

    clean_tags: dict[str, tuple[int, ...]] = {}
    for atag, marks in tags.items():
        if not isinstance(atag, str):
            raise TypeError("tag names must be strings")
        values = tuple(marks)
        if any(not isinstance(mark, int) for mark in values):
            raise TypeError("marks must be integer microseconds")
        if any(left > right for left, right in zip(values, values[1:])):
            raise ValueError(f"marks for {atag!r} are not sorted")
        clean_tags[atag] = values

    expected_counts: Counter[str] = Counter()
    observed_counts: Counter[str] = Counter()
    confusion: Counter[tuple[str, str]] = Counter()
    total = correct = 0
    for case in cases:
        try:
            atag = case["atag"]
            t = case["t"]
            expected = case["cat"]
        except KeyError as exc:
            raise ValueError(f"case missing key {exc.args[0]!r}") from exc
        if not isinstance(atag, str) or not isinstance(t, int):
            raise TypeError("case requires string atag and integer t")
        if not isinstance(expected, str) or expected not in _CATEGORIES:
            raise ValueError(f"invalid category {expected!r}")
        if atag not in clean_tags:
            raise KeyError(f"unknown A tag {atag!r}")
        observed = _category(clean_tags[atag], t)
        expected_counts[expected] += 1
        observed_counts[observed] += 1
        confusion[(expected, observed)] += 1
        total += 1
        correct += expected == observed

    return {
        "total": total,
        "correct": correct,
        "mismatches": total - correct,
        "expected": {name: expected_counts[name] for name in sorted(_CATEGORIES)},
        "observed": {name: observed_counts[name] for name in sorted(_CATEGORIES)},
        "confusion": {
            expected: {observed: confusion[(expected, observed)] for observed in sorted(_CATEGORIES)}
            for expected in sorted(_CATEGORIES)
        },
    }


def self_check() -> None:
    """Exercise boundaries, truncation, and independent separated runs."""

    t = 1_000_000_000
    # Anchor is exactly 90 s before t and must not qualify; 1 us earlier does.
    anchor = t - ANCHOR_US - 1
    def ending_at(endpoint: int) -> list[int]:
        marks = [anchor]
        step = 60 * SECOND_US
        while marks[-1] + step < endpoint:
            marks.append(marks[-1] + step)
        marks.extend((endpoint, endpoint + GAP_US))
        return marks

    tags = {
        "past": ending_at(t),
        "at_horizon": ending_at(t + HORIZON_US),
        "after_horizon": ending_at(t + HORIZON_US + 1),
        "gap_minus": [anchor, anchor + GAP_US - 1, anchor + GAP_US - 1 + 1_000],
        "gap_exact": [anchor, anchor + GAP_US, anchor + GAP_US + 1_000],
        "truncated": [anchor, anchor + GAP_US - 1],
        # A separated run after an exact 480 s boundary is found without IDs.
        "separated": ending_at(t + 10),
    }
    cases = [
        {"atag": "past", "t": t, "cat": "past"},
        {"atag": "at_horizon", "t": t, "cat": "inside"},
        {"atag": "after_horizon", "t": t, "cat": "persist"},
        {"atag": "gap_minus", "t": t, "cat": "unknown"},
        {"atag": "gap_exact", "t": t, "cat": "past"},
        {"atag": "truncated", "t": t, "cat": "unknown"},
        {"atag": "separated", "t": t, "cat": "inside"},
    ]
    result = verify(tags, cases)
    assert result["total"] == 7 and result["correct"] == 7, result

    assert _category(ending_at(t + HORIZON_US + 1)[:-1], t) == "persist"
    assert _category(ending_at(t + HORIZON_US)[:-1], t) == "unknown"
    # Strict anchor boundary: a mark at t-90 s is ignored, so no anchor exists.
    assert _category([t - ANCHOR_US, t + GAP_US], t) == "unknown"
    assert _category([t - ANCHOR_US - 1, t + GAP_US], t) == "past"


if __name__ == "__main__":
    self_check()
    print("endpoint_checks self-check: ok")
