"""Independent reconstruction of recording links and eligible simultaneous pairs.

Input maps recording names to insertion-ordered mappings of track indices to
nonempty, time-ordered (seconds, unwrapped degrees) rows. Chain labels are
(recording, index) keys. No minimum chain length is applied.
"""
from datetime import datetime, timezone


def _turn(x):
    return (x + 180.0) % 360.0 - 180.0


def verify(files):
    labels, active, paired = {}, {}, set()
    for rec in sorted(files):
        recorder, stamp = rec.split('.', 1)
        when = datetime.strptime(stamp, '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc).timestamp()
        tracks = list(files[rec].items())
        means = [sum(float(row[1]) for row in trace) / len(trace) for _, trace in tracks]
        old = [entry for entry in active.get(recorder, []) if when - entry[0] <= 7200]
        free, used = set(range(len(tracks))), set()
        candidates = sorted((abs(_turn(mean - entry[1])), i, k)
                            for i, mean in enumerate(means) for k, entry in enumerate(old))
        for distance, i, k in candidates:
            if distance <= 30 and i in free and k not in used:
                labels[rec, tracks[i][0]] = old[k][2]
                free.remove(i)
                used.add(k)
        for i in free:
            key = (rec, tracks[i][0])
            labels[key] = key
        active[recorder] = [entry for k, entry in enumerate(old) if k not in used] + [
            (when, means[i], labels[rec, index]) for i, (index, _) in enumerate(tracks)]
        for i, (index, a) in enumerate(tracks):
            for other, b in tracks[:i]:
                lo, hi = max(a[0][0], b[0][0]), min(a[-1][0], b[-1][0])
                if hi - lo < 120:
                    continue
                p = [float(row[1]) for row in a if lo <= row[0] <= hi]
                q = [float(row[1]) for row in b if lo <= row[0] <= hi]
                if len(p) >= 4 and len(q) >= 4 and abs(_turn(sum(p)/len(p) - sum(q)/len(q))) >= 12:
                    paired.update(((rec, index), (rec, other)))
    return labels, paired


def _tests():
    def trace(angle, times=(0, 40, 80, 120)):
        return [[t, angle] for t in times]
    a, b, c, d = ('r.20200101T000000Z', 'r.20200101T020000Z',
                   'r.20200101T040001Z', 'r.20200101T050000Z')
    labels, _ = verify({a: {7: trace(359)}, b: {9: trace(1)}, c: {2: trace(1)}, d: {3: trace(1)}})
    assert labels[b, 9] == (a, 7) and labels[c, 2] == (c, 2) and labels[d, 3] == (c, 2)
    labels, _ = verify({a: {4: trace(0), 8: trace(10)}, b: {3: trace(4), 5: trace(5)}})
    assert labels[b, 3] == (a, 4) and labels[b, 5] == (a, 8)
    labels, _ = verify({a: {4: trace(0)}, b: {3: trace(1), 5: trace(1)}})
    assert labels[b, 3] == (a, 4) and labels[b, 5] == (b, 5)
    _, paired = verify({a: {0: trace(0), 1: trace(12)}})
    assert paired == {(a, 0), (a, 1)}
    for second in (trace(11.999), trace(12, (0, 40, 80, 119)), trace(12, (0, 60, 120))):
        assert not verify({a: {0: trace(0), 1: second}})[1]
    print('uln_verify: synthetic checks passed')


if __name__ == '__main__':
    _tests()
