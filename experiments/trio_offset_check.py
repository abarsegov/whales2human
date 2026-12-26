"""Independent integer-millisecond recount and lattice-point checker."""

from bisect import bisect_left, bisect_right


def recount(data, shifts):
    """Recount eligible sender events and matched earlier receiver runs."""
    records = {}
    for tag, (lower, upper, starts, runs) in data.items():
        offset = shifts[tag]
        records[tag] = (
            lower + offset,
            upper + offset,
            [t + offset for t in starts],
            [(s + offset, e + offset) for s, e in runs],
        )

    result = []
    for receiver, (bl, bu, bsc, runs) in records.items():
        for run_index, (s, e) in enumerate(runs):
            candidates = []
            for sender, (al, au, asc, _) in records.items():
                if sender == receiver:
                    continue
                lo = max(al, bl) + 60000
                hi = min(au, bu) - 15000
                first = bisect_left(asc, max(lo, s + 15000))
                stop = min(bisect_right(asc, hi), bisect_left(asc, e))
                for i in range(first, stop):
                    if i == 0 or asc[i] - asc[i - 1] > 60000:
                        candidates.append((asc[i], sender, i + 1, lo))
                        break
            if not candidates:
                continue
            candidates.sort()
            if len(candidates) > 1 and candidates[0][0] == candidates[1][0]:
                continue
            t, sender, sc_rank, lo = candidates[0]
            asc = records[sender][2]
            for control_index in range(run_index - 1, -1, -1):
                x, y = runs[control_index]
                c = x + (t - s)
                if not (lo <= c < y and c + 15000 < t):
                    continue
                if bisect_left(asc, c - 60000) < bisect_right(asc, c + 15000):
                    continue
                if bisect_left(bsc, c - 60000) < bisect_right(bsc, c + 15000):
                    continue
                result.append((sender, receiver, sc_rank, run_index + 1,
                               control_index + 1, int(e - t <= 15000),
                               int(y - c <= 15000)))
                break
    return sorted(result)


def count_box(x, y, z):
    """Count integer pairs in closed intervals with difference in z."""
    total = 0
    for a in range(x[0], x[1] + 1):
        low = max(y[0], a + z[0])
        high = min(y[1], a + z[1])
        total += max(0, high - low + 1)
    return total


if __name__ == "__main__":
    sample = {
        "A": (0, 500000, [250000], []),
        "B": (0, 500000, [], [(100000, 160000), (230000, 270000)]),
    }
    assert recount(sample, {"A": 0, "B": 0}) == [("A", "B", 1, 2, 1, 0, 0)]
    assert count_box((0, 2), (0, 2), (0, 1)) == 5
    print("synthetic smoke checks passed")
