import math


def find(tags, elapsed, depth, pitch, tilt):
    n = len(tags)
    if any(len(x) != n for x in (elapsed, depth, pitch)):
        raise ValueError('input lengths must match')

    def adjacent(i, j):
        return (0 <= i < n and 0 <= j < n and j == i + 1
                and tags[i] == tags[j]
                and abs((elapsed[j] - elapsed[i]) - 60) <= 0.0006)

    def valid_depth(i):
        return 1 <= depth[i] <= 50

    def drift_link(i, j):
        return (adjacent(i, j) and valid_depth(i) and valid_depth(j)
                and abs(depth[j] - depth[i]) <= 6
                and abs(pitch[i]) >= tilt and abs(pitch[j]) >= tilt
                and ((pitch[i] > 0 and pitch[j] > 0)
                     or (pitch[i] < 0 and pitch[j] < 0)))

    drifts = []
    i = 0
    while i + 1 < n:
        if not drift_link(i, i + 1):
            i += 1
            continue
        first = i
        while i + 1 < n and drift_link(i, i + 1):
            i += 1
        drifts.append((first, i))
        i += 1

    excluded = set()
    for first, last in drifts:
        excluded.update(range(max(0, first - 1), min(n, last + 2)))

    controls = []
    for j in range(1, n):
        if (j - 1 not in excluded and j not in excluded
                and adjacent(j - 1, j)
                and valid_depth(j - 1) and valid_depth(j)
                and math.isfinite(pitch[j - 1]) and math.isfinite(pitch[j])
                and abs(pitch[j - 1]) < tilt and abs(pitch[j]) < tilt):
            controls.append(j)

    def match(edges):
        available = set(controls)
        result = []
        for edge in edges:
            if not adjacent(edge - 1, edge):
                continue
            candidates = [j for j in available
                          if tags[j] == tags[edge]
                          and abs(depth[j - 1] - depth[edge - 1]) <= 5
                          and abs(depth[j] - depth[edge]) <= 5]
            if candidates:
                chosen = min(candidates, key=lambda j: (abs(j - edge), j))
                result.append((edge, chosen))
                available.difference_update((chosen - 1, chosen, chosen + 1))
        return result

    return drifts, match(first for first, _ in drifts), match(last + 1 for _, last in drifts)


if __name__ == '__main__':
    # Equal-distance controls choose the earlier index; start and end pools are separate.
    tags = ['a'] * 13
    elapsed = [60 * i for i in range(13)]
    depth = [20] * 13
    pitch = [0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0]
    d, s, e = find(tags, elapsed, depth, pitch, 1)
    assert d == [(5, 6)] and s == [(5, 3)] and e == [(7, 9)]
    # A genuine distance tie is resolved toward the earlier control.
    tie_depth = [20] * 15
    tie_depth[4] = 40
    tie_pitch = [0] * 15
    tie_pitch[7:9] = [2, 2]
    assert find(['a'] * 15, [60 * i for i in range(15)],
                tie_depth, tie_pitch, 1)[1] == [(7, 3)]
    # Tag boundaries and out-of-range end edges cannot be matched.
    assert find(['a', 'a', 'b', 'b'], [0, 60, 120, 180],
                [10] * 4, [2, 2, -2, -2], 1) == ([(0, 1), (2, 3)], [], [])
    # Clock tolerance and sign changes split adjacent chains.
    assert find(['a'] * 4, [0, 60, 120, 180], [1, 7, 13, 19],
                [2, 2, -2, -2], 1)[0] == [(0, 1), (2, 3)]
    assert find(['a', 'a'], [0, 60.001], [10, 10], [2, 2], 1)[0] == []
    # Ineligible control values and mismatched inputs.
    assert find(['a'] * 2, [0, 60], [10, 10], [float('nan'), 0], 1) == ([], [], [])
    try:
        find(['a'], [], [1], [1], 1)
        raise AssertionError('length mismatch accepted')
    except ValueError:
        pass
    print('drift_oracle: synthetic checks passed')
