from math import lcm


def check(events, minutes):
    result = {}
    buzzes = [v for v in events if v[1] == 'BUZZ']
    for row, _, s, dur, _ in buzzes:
        if dur is None or dur <= 0:
            result[row] = 'anchor duration'
            continue
        e, stop = s + dur, s + dur + 60250
        if any((d is None or d <= 0) and t < stop for _, _, t, d, _ in events):
            result[row] = 'event duration'
            continue
        starts = [t for _, _, t, _, _ in buzzes if s <= t < stop]
        spans = sorted((max(s, t), min(stop, t + d)) for _, _, t, d, _ in buzzes
                       if d and d > 0 and t < stop and t + d > s)
        if len(starts) != len(set(starts)) or any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
            result[row] = 'buzz collision'
            continue
        cells = sorted(((t, c) for t, c in minutes if t is not None and t < stop and t + 60000 > s),
                       key=lambda p: p[0])
        if (not cells or cells[0][0] > s or cells[-1][0] + 60000 < stop
                or any(b[0] - a[0] != 60000 for a, b in zip(cells, cells[1:]))):
            result[row] = 'minute coverage'
            continue
        agree = all(c is not None and c == sum(t <= bt < t + 60000 for _, _, bt, _, _ in buzzes)
                    for t, c in cells)
        h = e + 60000
        u = min([h] + [t for _, _, t, _, _ in buzzes if t >= e])
        stable = not any(other != row and (abs(t - e) <= 250 or abs(t - h) <= 250)
                         for other, _, t, _, _ in buzzes)

        def coverage(delta):
            left, right = e - delta, u + delta
            if right <= left:
                return 0
            intervals = sorted((max(left, t - delta), min(right, t + d + delta))
                               for _, label, t, d, _ in events if label == 'RC' and d and d > 0
                               and max(left, t - delta) < min(right, t + d + delta))
            total = 0
            end = left
            for a, b in intervals:
                if b > end:
                    total += b - max(a, end)
                    end = b
            return total

        result[row] = (agree, u == h, stable, coverage(0), coverage(-250), coverage(250))
    return result


def min_remove(pairs):
    if not pairs:
        raise ValueError('at least one component required')
    if any(not isinstance(n, int) or not isinstance(k, int) or n <= 0 or k < 0 or k > n for n, k in pairs):
        raise ValueError('invalid component')
    scale = lcm(*(n for n, _ in pairs))
    total = sum(k * (scale // n) for n, k in pairs)
    # dp[r] is the greatest scaled reduction possible with exactly r removals.
    dp = [0]
    for n, errors in pairs:
        weight = scale // n
        nxt = [-1] * (len(dp) + errors)
        for r, value in enumerate(dp):
            if value >= 0:
                for removed in range(errors + 1):
                    nxt[r + removed] = max(nxt[r + removed], value + removed * weight)
        dp = nxt
    return next(r for r, reduction in enumerate(dp)
                if reduction >= 0 and 20 * (total - reduction) <= len(pairs) * scale)


if __name__ == '__main__':
    assert min_remove([(10, 1), (100, 10)]) == 1
    assert min_remove([(20, 1)]) == 0
    ev = [(1, 'BUZZ', 0, 1000, 0), (2, 'RC', 1000, 1000, 0)]
    assert check(ev, [(0, 1), (60000, 0)]) == {1: (True, True, True, 1000, 500, 1500)}
    assert check([(1, 'BUZZ', 0, None, 0)], []) == {1: 'anchor duration'}
    print('independent fixtures passed')
