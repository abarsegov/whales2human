"""Independent sparse implementation of BC-02 block voting."""
from bisect import bisect_left, bisect_right
from collections import defaultdict


def votes(streams, offset, scale):
    """Return voting a-clock block -> (correction in ms, degree-one edges)."""
    a, b = streams
    block = 30_000 * scale
    shift = offset * 1000 * scale
    aa, bb = defaultdict(list), defaultdict(list)
    for t in a:
        aa[t // block].append(t)
    for t in b:
        shifted = t + shift
        bb[shifted // block].append(shifted)
    result = {}
    for k in aa.keys() & bb.keys():
        x, y = aa[k], bb[k]
        events = defaultdict(list)
        radius = 503 * scale
        for i, t in enumerate(x):
            for j in range(bisect_left(y, t - radius), bisect_right(y, t + radius)):
                delta = t - y[j]
                # Integer corrections c for which |delta - c*scale| <= 3*scale.
                lo = max(-500, -(-(delta - 3 * scale) // scale))
                hi = min(500, (delta + 3 * scale) // scale)
                if lo <= hi:
                    events[lo].append((i, j, True))
                    events[hi + 1].append((i, j, False))
        if not events:
            continue
        adj_a = [set() for _ in x]
        adj_b = [set() for _ in y]
        count = 0
        best_count, best_c = -1, 0
        points = sorted(set(events) | {501})
        for p, q in zip(points, points[1:]):
            for i, j, add in events[p]:
                affected = {(i, v) for v in adj_a[i]} | {(u, j) for u in adj_b[j]}
                count -= sum(len(adj_a[u]) == len(adj_b[v]) == 1 for u, v in affected)
                if add:
                    adj_a[i].add(j)
                    adj_b[j].add(i)
                else:
                    adj_a[i].remove(j)
                    adj_b[j].remove(i)
                affected = {(i, v) for v in adj_a[i]} | {(u, j) for u in adj_b[j]}
                count += sum(len(adj_a[u]) == len(adj_b[v]) == 1 for u, v in affected)
            # The state is constant on [p,q); pick its preferred correction.
            lo, hi = max(p, -500), min(q - 1, 500)
            if lo > hi:
                continue
            c = min(max(0, lo), hi)
            if count > best_count or (count == best_count and (abs(c), c) < (abs(best_c), best_c)):
                best_count, best_c = count, c
        if best_count >= 12 and 2 * best_count >= max(len(x), len(y)):
            result[k] = (best_c, best_count)
    return result


def selftest():
    s = 10**20
    ms = lambda n: n * s
    # Equality at 3 ms and tie-breaking toward zero.
    base = [ms(1000 + 100 * i) for i in range(12)]
    assert votes((base, [v + ms(3) for v in base]), 0, s) == {0: (0, 12)}
    # Equally good signed corrections select negative; zero has no viable edges.
    a = [ms(1000 + 200 * i) for i in range(24)]
    b = [t + ms(10 if i < 12 else -10) for i, t in enumerate(a)]
    assert votes((a, b), 0, s) == {0: (-7, 12)}
    # Cross-boundary detections must not match despite being close.
    a = [ms(30_000 + 100 * i) for i in range(12)]
    b = [a[0] - ms(1)] + a[1:]
    assert votes((a, b), 0, s) == {}
    # Ambiguous neighbors eliminate every edge touching them.
    a = [ms(1000 + 100 * i) for i in range(12)]
    b = sorted(a + [a[0] - ms(1), a[0] + ms(1)])
    assert votes((a, b), 0, s) == {}
    # Offset is a minus b, and block indices may be negative.
    a = [ms(-20_000 + 100 * i) for i in range(12)]
    b = [t - ms(2000) for t in a]
    assert votes((a, b), 2, s) == {-1: (0, 12)}


if __name__ == '__main__':
    selftest()
    print('synthetic selftest passed')
