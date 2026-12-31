"""FL262. Calibrate on five unaffected clicks, then ask about the sixth."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch as s

TICK = 10**18
MS = TICK//1000


def tick(q):
    value = Q(q)*TICK
    assert int(value) == value
    return int(value)


def detections(path, tag):
    token = ('"'+tag+'"').encode()
    digest, events = sha256(), set()
    with path.open("rb") as f:
        for line in f:
            digest.update(line)
            if token in line:
                _, x, k, _ = line.split()
                assert k == token
                events.add(tick(x.decode()))
    assert digest.hexdigest() == "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    assert events
    return sorted(events)


def union(data):
    answer = []
    for lo, hi in sorted(data):
        if not answer or answer[-1][1] < lo:
            answer.append((lo, hi))
        elif hi > answer[-1][1]:
            answer[-1] = (answer[-1][0], hi)
    return answer


def intersect(a, b):
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        left, right = a[i], b[j]
        lo, hi = max(left[0], right[0]), min(left[1], right[1])
        if lo <= hi:
            out.append((lo, hi))
        if left[1] < right[1]:
            i += 1
        else:
            j += 1
    return out


def intervals(x, y, e):
    # Distinct windows cannot reuse a mark. No continuity assumption on y.
    assert all(b-a > 2*e for a, b in zip(x, x[1:]))
    common = None
    for t in x:
        allowed = union((u-t-e, u-t+e) for u in y)
        common = allowed if common is None else intersect(common, allowed)
        if not common:
            break
    return common


def explicit(x, y, e):
    # Work back from the last detection and require strictly earlier indices.
    spans = []
    def walk(j, n, low, high):
        if j == -1:
            spans.append((low, high))
            return
        start = bisect_left(y, x[j]+low-e, 0, n)
        stop = bisect_right(y, x[j]+high+e, 0, n)
        for k in range(start, stop):
            r = y[k]-x[j]
            walk(j-1, k, max(low, r-e), min(high, r+e))
    for k, v in enumerate(y):
        walk(len(x)-2, k, v-x[-1]-e, v-x[-1]+e)
    assert all(lo <= hi for lo, hi in spans)
    return union(spans)


def check(x, y, e):
    z = intervals(x, y, e)
    assert z == explicit(x, y, e)
    nominal = any(lo <= 0 <= hi for lo, hi in z)
    assert nominal == all(bisect_left(y, t-e) < bisect_right(y, t+e) for t in x)
    return z


def synthetic():
    ref = [0, 100, 200, 410, 510, 610]
    edit = ref[:4]+[530, 610]
    anchors = ref[:4]+[610]
    for version in (ref, edit):
        y = sorted([x+327 for x in version]+[328, 370, 500])
        assert check(anchors, y, 5) == [(322, 332)]
        for q in (ref, edit):
            assert bool(check(q, y, 5)) == (version == q)
            if q != version:
                assert check(q, y, 10) in ([(317, 317)], [(337, 337)])
    assert not check(anchors, ref[1:], 5)
    print("synthetic original edited ties missing passed")


def main(reader, path, file):
    assert __debug__
    synthetic()
    p, panels = s.o.load(reader, path)
    raw, _ = p.catalogue(path)
    found = [(u, v) for u, v in s.a.inputs(raw, panels["V"])
             if s.matches(u.gaps, v.gaps) != s.matches(s.a.perturb(u, 2).gaps, v.gaps)]
    assert len(found) == 1
    u, v = found[0]
    assert u.tag == v.tag == "sw14_106a"
    y = detections(file, u.tag)
    print("distinct detections", len(y))
    prev = list(map(tick, v.clicks[:3]))
    current = list(map(tick, u.clicks[:3]))
    late = list(map(tick, s.a.perturb(u, 2).clicks[:3]))
    anchor = prev+current[::2]
    samples = [prev, current, late, anchor, prev+current, prev+late]
    print("max us / reference current shifted five-anchors six-listed six-shifted")
    for us in (500, 1000, 2000):
        e = us*MS//1000
        z = [check(sample, y, e) for sample in samples]
        for j in (1, 2):
            assert z[j+3] == intersect(z[0], z[j])
            assert z[j+3] == intersect(z[3], z[j+3])
        print(us, "components", *map(len, z))
        print(us, "at zero", *(int(any(lo <= 0 <= hi for lo, hi in row)) for row in z))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
