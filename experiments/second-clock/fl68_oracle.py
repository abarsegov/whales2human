"""Independent tag-clock alignment and online matching oracle."""
from bisect import bisect_left, bisect_right


def audit(a, b, shift=0):
    for k in (8, 16, 32, 64):
        if min(len(a), len(b)) < k:
            continue
        edges = sorted((tb - ta, i, j)
                       for i, (ta, _) in enumerate(a[:k])
                       for j, (tb, _) in enumerate(b[:k]))
        diffs = [e[0] for e in edges]
        candidates = sorted(set(diffs))
        scores = []
        for theta in candidates:
            lo = bisect_left(diffs, theta - 200_000)
            hi = bisect_right(diffs, theta + 200_000)
            selected = edges[lo:hi]
            da, db = [0] * k, [0] * k
            for _, i, j in selected:
                da[i] += 1
                db[j] += 1
            isolated = [d for d, i, j in selected if da[i] == db[j] == 1]
            scores.append((len(isolated), sum(abs(d - theta) for d in isolated), theta))
        best, _, theta = min(scores, key=lambda s: (-s[0], s[1], s[2]))
        runner = max((s[0] for s in scores if abs(s[2] - theta) > 400_000), default=0)
        if best < 4 or best - runner < 2:
            continue
        tau = max(a[k - 1][0], b[k - 1][0] - theta)
        end = tau + 3_600_000_000
        events = [(t, 0, uid) for t, uid in a if tau < t <= end]
        events += [(t - theta + shift, 1, uid) for t, uid in b
                   if tau < t - theta <= end]
        events.sort()
        pending = [[], []]
        pairs = []
        for t, side, uid in events:
            opposite = pending[1 - side]
            while opposite and t - opposite[-1][0] > 200_000:
                opposite.pop()
            if opposite:
                _, other = opposite.pop()
                pairs.append((uid, other) if side == 0 else (other, uid))
            else:
                pending[side].append((t, uid))
        return k, theta, best, runner, tuple(pairs)
    return None


def _test():
    # Irregular gaps ensure the true offset uniquely dominates competing shifts.
    starts = [0, 1_100_000, 3_000_000, 6_000_000, 10_100_000,
              15_900_000, 23_400_000, 32_700_000]
    a = [(t, i) for i, t in enumerate(starts)]
    b = [(t + 700_000, i + 100) for i, t in enumerate(starts)]
    assert audit(a[:7], b[:7]) is None
    assert audit([(0, i) for i in range(8)], [(0, i + 100) for i in range(8)]) is None
    # tau is the final training onset; include exactly +200 ms, exclude tau,
    # include the hour endpoint, and exclude one microsecond beyond it.
    tau = starts[-1]
    a += [(tau + 1_000_000, 8), (tau + 3_600_000_000, 9),
          (tau + 3_600_000_001, 10)]
    b += [(tau + 1_200_000 + 700_000, 108),
          (tau + 3_600_000_000 + 700_000, 109),
          (tau + 3_600_000_001 + 700_000, 110)]
    result = audit(a, b)
    assert result[:4] == (8, 700_000, 8, 2), result
    assert result[4] == ((8, 108), (9, 109)), result
    shifted = audit(a, b, shift=1)
    assert shifted[4] == ((9, 109),), shifted
    assert len({x for x, _ in result[4]}) == len(result[4])
    assert len({y for _, y in result[4]}) == len(result[4])
    print('fl68_oracle: synthetic checks passed')


if __name__ == '__main__':
    _test()
