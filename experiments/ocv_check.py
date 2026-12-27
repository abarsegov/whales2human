"""Independent OCV-02 count and first switch moment; exact integer DP."""
import csv
import sys
from fractions import Fraction
from pathlib import Path
from gqa_check import blocks, TAGS


def count(intervals, observed):
    n = len(intervals)
    forced = set()
    for i in range(n):
        for j in range(i + 1, n):
            if intervals[i][0] < intervals[j][1] and intervals[j][0] < intervals[i][1] and observed[i] == observed[j] == 1:
                forced.update((i, j))
    permitted = [all(not (intervals[i][0] < intervals[j][1] and intervals[j][0] < intervals[i][1]) for j in forced) for i in range(n)]
    # Last freely selected wearer is sufficient: optional intervals cannot
    # overlap forced intervals or one another; forced intervals may overlap.
    dp = {(-1, 0, -1): (1, 0)}
    target = sum(observed)
    for i, (start, end) in enumerate(intervals):
        nxt = {}
        for (last, used, prev), (ways, switches) in dp.items():
            for label in ((1,) if i in forced else (0, 1)):
                if used + label > target:
                    continue
                if label and i not in forced and (not permitted[i] or (last >= 0 and intervals[last][1] > start)):
                    continue
                key = (i if label and i not in forced else last, used + label, label)
                w, s = nxt.get(key, (0, 0))
                nxt[key] = (w + ways, s + switches + ways * (prev != -1 and prev != label))
        dp = nxt
    return tuple(sum(v[k] for (last, used, prev), v in dp.items() if used == target) for k in (0, 1))


def reference(path):
    durations = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            tag = row['Tag'].removeprefix('sw')
            if tag not in TAGS:
                continue
            try:
                t = Fraction(row['TsTo'])
                duration = Fraction(row['Duration'])
            except (ValueError, ZeroDivisionError, KeyError) as exc:
                raise ValueError('Invalid time or duration') from exc
            if duration <= 0:
                raise ValueError('Nonpositive duration')
            durations.setdefault((tag, t), []).append(duration)
    result = []
    for tag, block in blocks(path):
        intervals = []
        for t, label in block:
            ds = durations[(tag, t)]
            if len(ds) != 1:
                raise ValueError('Ambiguous timestamp')
            intervals.append((t, t + ds[0]))
        result.append(count(intervals, [label for _, label in block]))
    return result


def selftest():
    from itertools import product
    examples = [([(0, 3), (1, 2), (2, 5), (4, 6)], [1, 1, 0, 1]),
                ([(0, 1), (1, 2), (2, 3), (3, 4)], [1, 0, 1, 0]),
                ([(0, 5), (1, 4), (2, 3), (3, 7), (6, 8)], [0, 1, 1, 0, 1])]
    for intervals, observed in examples:
        edges = [(i, j) for i in range(len(intervals)) for j in range(i+1, len(intervals)) if intervals[i][0] < intervals[j][1] and intervals[j][0] < intervals[i][1]]
        conflicts = {(i, j) for i, j in edges if observed[i] == observed[j] == 1}
        words = [w for w in product((0, 1), repeat=len(observed)) if sum(w) == sum(observed) and {(i, j) for i, j in edges if w[i] == w[j] == 1} == conflicts]
        expected = (len(words), sum(sum(a != b for a, b in zip(w, w[1:])) for w in words))
        assert count(intervals, observed) == expected, (count(intervals, observed), expected)
    print('synthetic checks passed:', len(examples))


if __name__ == '__main__':
    selftest()
    if len(sys.argv) == 2:
        result = reference(sys.argv[1])
        print('blocks:', len(result), 'zero-weight:', sum(w == 0 for w, _ in result))
