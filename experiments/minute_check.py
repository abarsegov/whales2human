import math


def independent(records, calls, origin):
    """Enumerate issued UM-01 decisions without fitting or scoring."""
    ends = {}
    for tag, (lo, hi, p, raw, f, start, end) in records.items():
        ends[tag] = [s + d for s, d, n in calls.get(tag, ())
                     if d > 0 and n >= 2 and lo <= s < hi and lo <= s + d < hi]
    out = {}
    for b, (lo, hi, p, raw, f, start, end) in records.items():
        others = [a for a in records if a != b and a[:3] == b[:3]]
        last_cross = None
        for t in range(lo, hi):
            if t > lo and p[t - 1] >= 30 and p[t] < 30:
                last_cross = t
            if (t % 10 or t - lo < 300 or p[t] >= 30 or last_cross is None
                    or t - last_cross < 30 or p[t] - p[t - 30] >= 3):
                continue
            if any(not (records[a][0] + 300 <= math.floor(t + origin[a] - origin[b]) < records[a][1])
                   for a in others):
                continue
            if any(t - 60 < e <= t for e in ends[b]):
                continue
            projected = [e + (origin[b] - origin[a]) for a in others for e in ends[a]]
            recent = any(t - 60 < e <= t for e in projected)
            stale = any(t - 120 < e <= t - 60 for e in projected)
            y = None
            if t + 150 < hi:
                y = int(any(p[j - 1] < 30 <= p[j]
                            and all(p[k] >= 30 for k in range(j, j + 31))
                            and p[j + 30] - p[j] >= 10
                            for j in range(t + 1, t + 121)))
            out[b, t] = (last_cross, recent, stale, y)
    return out


def selfcheck():
    p = [40] * 300 + [20] * 200 + [30 + min((i - 500) / 3, 10) for i in range(500, 561)]
    rec = {'119a': (0, 561, p, None, None, None, None),
           '119b': (0, 561, p, None, None, None, None)}
    calls = {'119a': [(349, 1, 2), (409, 1, 2)]}
    x = independent(rec, calls, {'119a': 0, '119b': 0})
    assert x['119b', 410] == (300, True, True, 1)
    assert x['119b', 420][3] is None
    assert x['119b', 470][1:3] == (False, True)  # 410 is stale at the closed right end
    assert x['119b', 480][1:3] == (False, True)
    x = independent(rec, {'119a': [(289, 1, 2)]}, {'119a': 0, '119b': 0})
    assert x['119b', 410][1:3] == (False, False)  # stale left end is open
    x = independent(rec, {'119b': [(349, 1, 2)]}, {'119a': 0, '119b': 0})
    assert ('119b', 410) in x  # B's recent left end is open
    x = independent(rec, {'119b': [(409, 1, 2)]}, {'119a': 0, '119b': 0})
    assert ('119b', 410) not in x  # right end is closed
    return True


if __name__ == '__main__':
    selfcheck()
    print('synthetic boundary checks passed')
