"""Independent scalar checks for earlier-state matching on screened samples."""
from itertools import combinations
from math import ceil, cos, fsum


def verify(events, samples, shift):
    """Return early/late keys and residuals for the supplied eligible samples."""
    by_line = {event.line: event for event in events}
    out = {}
    for line, (pitch, roll, pressure, origin) in samples.items():
        event = by_line[line]
        b = ceil(10 * (event.s - .2)) - 50 + shift
        r = ceil(10 * (event.e + .2)) + shift
        k = r - b
        a, q = b - k, b - 2 * k
        if origin != q - 300:
            raise ValueError('unexpected sample origin')
        def mean(values, start, stop):
            section = values[start - origin:stop - origin]
            if len(section) != stop - start:
                raise ValueError('incomplete sample coverage')
            return fsum(section) / len(section)
        projection = [cos(p) * cos(v) for p, v in zip(pitch, roll)]
        def triple(i, j, z, onset):
            u = mean(projection, i - 300, i)
            e = mean(projection, i, i + 50)
            p = mean(projection, j, j + 50)
            c = mean(projection, z, z + 50)
            own = any(x.own and onset - 5 <= x.e < onset for x in events)
            key = (own, mean(pressure, j, j + 50) < 2, p > e, u > p)
            return key, c - ((p + u) / 2 if own else p)
        early = triple(q, a, b, event.s - k / 10)
        late = triple(a, b, r, event.s)
        out[line] = (early[0], late[0], early[1], late[1])
    return out


def maximum(rows):
    """Return every largest nonempty set of mutually disjoint interval pairs."""
    def overlap(a, b):
        return a[0] < b[1] and b[0] < a[1]
    valid = []
    for t, c, ts, te, cs, ce in rows:
        if ts < te and cs < ce and not overlap((ts, te), (cs, ce)):
            valid.append((t, c, (ts, te), (cs, ce)))
    answers = set()
    for n in range(1, len(valid) + 1):
        found = set()
        for group in combinations(valid, n):
            intervals = [interval for row in group for interval in row[2:]]
            if all(not overlap(x, y) for x, y in combinations(intervals, 2)):
                found.add(tuple(sorted((row[0], row[1]) for row in group)))
        if not found:
            break
        answers = found
    return answers


def selfcheck():
    from collections import namedtuple
    Mark = namedtuple('Mark', 's e own line')
    target = Mark(20., 21., False, 1)
    b = ceil(10 * (target.s - .2)) - 50
    r = ceil(10 * (target.e + .2))
    k = r - b
    a, q = b - k, b - 2 * k
    origin = q - 300
    n = r + 50 - origin
    pitch = [0.] * n
    roll = [0.] * n
    pressure = [1.] * n
    # Early lower boundary is included, late upper boundary excluded.
    early_onset = target.s - k / 10
    events = [target, Mark(early_onset - 6, early_onset - 5, True, 2),
              Mark(19, 20, True, 3)]
    result = verify(events, {1: (pitch, roll, pressure, origin)}, 0)[1]
    assert result == ((True, True, False, False),
                      (False, True, False, False), 0., 0.)
    assert maximum([(1, 2, 0, 1, 1, 2), (3, 4, 2, 3, 3, 4),
                    (5, 6, 2, 3, 3, 4)]) == {
        ((1, 2), (3, 4)), ((1, 2), (5, 6))}
    assert maximum([(1, 2, 0, 2, 1, 3)]) == set()
    return True


if __name__ == '__main__':
    assert selfcheck()
    print('selfcheck passed')
