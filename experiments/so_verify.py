from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass


def history(rows, margin=0):
    """Return solo status and preceding solo counts for each input line."""
    bouts = defaultdict(list)
    for row in rows.values():
        bouts[row.bout].append(row)
    result = {}
    for group in bouts.values():
        ordered = sorted(group, key=lambda r: (r.times[0], r.line))
        starts = [r.times[0] for r in ordered]
        n = len(ordered)
        size = 1
        while size < n:
            size *= 2
        tree = [float('-inf')] * (2 * size)
        for i, row in enumerate(ordered):
            tree[size + i] = row.times[-1]
        for i in range(size - 1, 0, -1):
            tree[i] = max(tree[2 * i], tree[2 * i + 1])

        def range_max(left, right):
            left += size
            right += size
            best = float('-inf')
            while left < right:
                if left & 1:
                    best = max(best, tree[left])
                    left += 1
                if right & 1:
                    right -= 1
                    best = max(best, tree[right])
                left //= 2
                right //= 2
            return best

        solo = {}
        for i, row in enumerate(ordered):
            start, end = row.times[0], row.times[-1]
            limit = bisect_left(starts, end - margin)
            other_end = max(range_max(0, min(i, limit)),
                            range_max(min(i + 1, limit), limit))
            solo[row.line] = end - start <= margin or other_end <= start + margin

        all_ends = []
        form_ends = defaultdict(list)
        role_ends = defaultdict(list)
        for row in ordered:
            if solo[row.line]:
                end = row.times[-1]
                all_ends.append(end)
                form_ends[(row.focal, row.form)].append(end)
                role_ends[(row.focal, row.form[0])].append(end)
        all_ends.sort()
        for values in (*form_ends.values(), *role_ends.values()):
            values.sort()
        for row in ordered:
            start = row.times[0]
            result[row.line] = (solo[row.line],
                bisect_left(form_ends[(row.focal, row.form)], start),
                bisect_left(role_ends[(row.focal, row.form[0])], start),
                bisect_left(all_ends, start))
    return result


@dataclass(frozen=True)
class Row:
    line: int
    bout: tuple
    focal: int
    form: tuple
    times: tuple


def fixtures():
    a = ('T', 'R', 1)
    b = ('T', 'R', 2)
    rows = [
        Row(1, a, 1, ('A', 2, 'x'), (0, 20)),
        Row(2, a, 2, ('B', 2, 'x'), (5, 10)),  # nested, mixed role
        Row(3, a, 1, ('A', 2, 'x'), (20, 30)),  # touches 1
        Row(4, a, 1, ('A', 3, 'y'), (34, 40)),
        Row(5, a, 2, ('B', 2, 'x'), (36, 42)),  # 4 ms overlap
        Row(6, a, 1, ('A', 2, 'x'), (42, 45)),  # equal end not prior
        Row(7, b, 1, ('A', 2, 'x'), (0, 20)),  # separate bout
        Row(8, a, 1, ('A', 2, 'x'), (50, 60)),
        Row(9, a, 1, ('A', 2, 'x'), (50, 60)),  # start/end tie
    ]
    data = {r.line: r for r in rows}
    zero = history(data)
    assert zero == {1:(False,0,0,0), 2:(False,0,0,0),
        3:(True,0,0,0), 4:(False,0,1,1), 5:(False,0,0,1),
        6:(True,1,1,1), 7:(True,0,0,0),
        8:(False,2,2,2), 9:(False,2,2,2)}, zero
    four = history(data, 4)
    assert four == {1:(False,0,0,0), 2:(False,0,0,0),
        3:(True,0,0,0), 4:(True,0,1,1), 5:(True,0,0,1),
        6:(True,1,2,2), 7:(True,0,0,0),
        8:(False,2,3,4), 9:(False,2,3,4)}, four
    print('so_verify: deterministic fixtures passed')


if __name__ == '__main__':
    fixtures()
