import math
from collections import deque


def prefix(rows, bad, p, fs, end, step):
    rows = sorted(rows, key=lambda r: r.end)
    recent = deque()
    pos = 0
    last = -math.inf
    out = []
    for t in range(30, math.floor(end) + 1, 5):
        while pos < len(rows) and rows[pos].end <= t:
            recent.append(rows[pos])
            pos += 1
        while recent and recent[0].end <= t - 35:
            recent.popleft()
        if t - last < 30:
            continue
        latest = [r for r in recent if t - 5 < r.end <= t]
        if not latest:
            continue
        newest = latest[-1]
        if sum(r.end == newest.end for r in latest) != 1:
            continue
        if newest.n < 3 or newest.role not in (0, 1) or newest.uid in bad:
            continue
        if not any(newest.end - 30 < r.end < newest.end for r in recent):
            continue
        if t - 30 < step <= t:
            continue
        depths = []
        for second in range(t - 30, t + 1):
            i = math.floor(second * fs)
            if i < 0 or i >= len(p):
                break
            d = p[i]
            if not math.isfinite(d) or not 10 <= d <= 400:
                break
            depths.append(d)
        if len(depths) != 31 or max(depths) - min(depths) > 2:
            continue
        out.append((newest.uid, t))
        last = t
    return out


if __name__ == '__main__':
    from types import SimpleNamespace as R
    def row(uid, end, n=3, role=0):
        return R(uid=uid, start=end - 1, end=end, n=n, role=role)
    data = [100.0] * 101
    assert prefix([row(1, 1), row(2, 30)], set(), data, 1, 30, -math.inf) == [(2, 30)]
    assert prefix([row(1, 0), row(2, 30)], set(), data, 1, 30, -math.inf) == []
    assert prefix([row(1, 1), row(2, 30), row(3, 30)], set(), data, 1, 30, -math.inf) == []
    assert prefix([row(1, 1), row(2, 30)], {1}, data, 1, 30, -math.inf) == [(2, 30)]
    assert prefix([row(1, 1), row(2, 30), row(3, 35), row(4, 60)], set(), data, 1, 60, -math.inf) == [(2, 30), (4, 60)]
    assert prefix([row(1, 1), row(2, 30), row(3, 31)], set(), data, 1, 30, -math.inf) == [(2, 30)]
    assert prefix([row(1, 1), row(2, 30)], set(), data[:30], 1, 30, -math.inf) == []
    missing = data.copy(); missing[0] = math.nan
    assert prefix([row(1, 1), row(2, 30)], set(), missing, 1, 30, -math.inf) == []
    assert prefix([row(1, 1), row(2, 30)], set(), data, 1, 30, 0) == [(2, 30)]
    assert prefix([row(1, 1), row(2, 30)], set(), data, 1, 30, 30) == []
    print('fl65_prefix: tests passed')
