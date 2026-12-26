"""Small, dependency-free checks for onset warning summaries."""

from __future__ import annotations

from statistics import median
from typing import Dict, Iterable, List, Tuple
import unittest


Score = Tuple[int, int, int]
Pair = Tuple[int, int]


def check(records: Dict[str, List[int]], limit: int) -> Dict[Tuple[str, int], Tuple[object, Score, Score]]:
    """Return warning labels and six-gap summaries for eligible onsets.

    For onset ``i``, the six gaps immediately before it must all be at most
    ``limit``.  The first and last three of those gaps are compared in time
    order.  The label is the next gap's ``> limit`` indicator, or ``None`` at
    the end of a recording.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("limit must be a positive integer")

    result: Dict[Tuple[str, int], Tuple[object, Score, Score]] = {}
    for recording_id, times in records.items():
        if any(not isinstance(t, int) or isinstance(t, bool) for t in times):
            raise TypeError("timestamps must be integers")
        if any(a > b for a, b in zip(times, times[1:])):
            raise ValueError("timestamps must be nondecreasing")
        gaps = [b - a for a, b in zip(times, times[1:])]
        for index in range(6, len(times)):
            preceding = gaps[index - 6:index]
            if any(gap > limit for gap in preceding):
                continue
            early, late = preceding[:3], preceding[3:]
            early_stats: Score = (sum(early), early[-1], int(median(early)))
            late_stats: Score = (sum(late), late[-1], int(median(late)))
            score: Score = tuple(l - e for l, e in zip(late_stats, early_stats))  # type: ignore[assignment]
            next_gap = gaps[index] if index < len(gaps) else None
            label = None if next_gap is None else int(next_gap > limit)
            result[(recording_id, index)] = (label, score, late_stats)
    return result


def frontier(pairs: Iterable[Pair]) -> Dict[int, int]:
    """Map each achievable positive-hit count to its minimum false positives.

    Thresholds are evaluated at distinct positive-example scores, so equal
    scores remain tied.  The empty alert set (zero hits, zero false positives)
    is always included.
    """
    pairs = list(pairs)
    if any(label not in (0, 1) for _, label in pairs):
        raise ValueError("labels must be 0 or 1")
    positives = [score for score, label in pairs if label == 1]
    result = {0: 0}
    for threshold in set(positives):
        hits = sum(label == 1 and score >= threshold for score, label in pairs)
        false_positives = sum(label == 0 and score >= threshold for score, label in pairs)
        result[hits] = min(result.get(hits, false_positives), false_positives)
    return result


class _Tests(unittest.TestCase):
    def test_check_edges_and_censoring(self) -> None:
        records = {"r": [0, 2, 4, 6, 8, 10, 12, 20, 22]}
        got = check(records, 2)
        self.assertEqual(set(got), {("r", 6)})
        self.assertEqual(got[("r", 6)], (1, (0, 0, 0), (6, 2, 2)))

    def test_check_positive_break_excludes_later_onsets(self) -> None:
        records = {"r": [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14]}
        got = check(records, 1)
        self.assertEqual(set(got), {("r", 6), ("r", 7)})
        self.assertEqual(got[("r", 6)][0], 0)
        self.assertEqual(got[("r", 7)][0], 1)

    def test_equal_starts_and_end(self) -> None:
        self.assertEqual(check({"r":[0,0,1,2,3,4,5]},1)[("r",6)],(None,(1,0,0),(3,1,1)))

    def test_frontier_duplicate_scores_and_no_alert(self) -> None:
        self.assertEqual(
            frontier([(1, 0), (2, 1), (2, 0), (3, 1), (3, 0)]),
            {0: 0, 2: 2, 1: 1},
        )


if __name__ == "__main__":
    unittest.main()
