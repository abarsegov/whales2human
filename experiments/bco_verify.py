"""Independent exhaustive checker for station-omission aggregation."""

from collections import defaultdict


def verify(records):
    """Return row, file, date, global, one-change file and date minima."""
    files = defaultdict(list)
    file_dates = {}
    for date, file, start, mask in records:
        if not isinstance(mask, int) or not 0 <= mask <= 15:
            raise ValueError("mask must be an integer from 0 to 15")
        if file in file_dates and file_dates[file] != date:
            raise ValueError("each file must belong to one date")
        file_dates[file] = date
        files[file].append((start, mask))

    row_min = sum(mask == 15 for rows in files.values() for _, mask in rows)
    global_counts = [0] * 4
    fixed_by_date = defaultdict(int)
    changed_by_date = defaultdict(int)
    fixed_total = changed_total = 0
    for file, rows in files.items():
        rows.sort(key=lambda row: row[0])
        counts = [sum((mask >> channel) & 1 for _, mask in rows)
                  for channel in range(4)]
        for channel in range(4):
            global_counts[channel] += counts[channel]
        fixed = min(counts)
        # A split may occur only between distinct segment starts.
        splits = [0] + [i for i in range(1, len(rows))
                        if rows[i - 1][0] != rows[i][0]] + [len(rows)]
        changed = min(
            sum((mask >> left) & 1 for _, mask in rows[:split])
            + sum((mask >> right) & 1 for _, mask in rows[split:])
            for split in splits for left in range(4) for right in range(4)
        )
        fixed_total += fixed
        changed_total += changed
        fixed_by_date[file_dates[file]] += fixed
        changed_by_date[file_dates[file]] += changed
    return (row_min, fixed_total, sum(n > 0 for n in fixed_by_date.values()),
            min(global_counts), changed_total,
            sum(n > 0 for n in changed_by_date.values()))


if __name__ == "__main__":
    assert verify([]) == (0, 0, 0, 0, 0, 0)
    assert verify([(1, 'a', 0, 15), (1, 'a', 1, 0)]) == (1, 1, 1, 1, 1, 1)
    assert verify([(1, 'a', 0, 3), (1, 'a', 0, 12)]) == (0, 1, 1, 1, 1, 1)
    assert verify([(1, 'a', 0, 3), (1, 'a', 1, 12)]) == (0, 1, 1, 1, 0, 0)
    assert verify([(1, 'a', 0, 3), (2, 'b', 0, 12)]) == (0, 0, 0, 1, 0, 0)
    assert verify([(1, 'a', 0, 15), (1, 'b', 0, 0),
                   (2, 'c', 0, 15)]) == (2, 2, 2, 2, 2, 2)
    for bad in (-1, 16, 1.5):
        try:
            verify([(1, 'a', 0, bad)])
        except ValueError:
            pass
        else:
            raise AssertionError("invalid mask accepted")
    try:
        verify([(1, 'a', 0, 0), (2, 'a', 0, 0)])
    except ValueError:
        pass
    else:
        raise AssertionError("file assigned to multiple dates")
    print("bco_verify: fixtures passed")
