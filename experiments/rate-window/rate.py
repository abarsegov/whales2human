"""All-rate sensitivity for the fixed T-5353 fragment. Prints aggregates only."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha1
from itertools import product
from pathlib import Path
import importlib.util
import sys
import tempfile

NOM = Q(25000, 3)
LOW, HIGH = Q(8250), Q(25250, 3)
TOL = 500000
PINS = {
    "inputs.sha256": "e711513dbd5ce95050a53d50fde17670795bbac4",
    "pulses.py": "f5922684073cac2cd84af20b659cba8c235cdda3",
    "quartets.py": "defafd3a9d0d9ac1e21ae2b28515bb7049159a32",
    "check.py": "b7071c00ab1cafd89e74985dcb315997ca849822"
}
W, R = 500000, 600
SHIFTS = np.array([s*120*j for s in (-1, 1) for j in range(20, 201)])


def reader(folder, temp):
    # Import from a clean directory containing only reviewed T-5353 blobs.
    for name, pin in PINS.items():
        data = (Path(folder)/name).read_bytes().replace(b"\r\n", b"\n")
        assert sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest() == pin
        (Path(temp)/name).write_bytes(data)
    spec = importlib.util.spec_from_file_location("parent", Path(temp)/"check.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    return p


def known(p, path, qs):
    p.pulses.digest(path, p.SHA["clall.txt"])
    seq = set()
    with open(path, "rb") as f:
        for line in f:
            if b'"sw15_061a"' in line:
                _, t, label, _ = line.split()
                assert label == b'"sw15_061a"'
                seq.add(round(float(t)*10**9))
    seq = sorted(seq)
    found = {k: [(label, j) for j in p.starts(seq, x)] for k, x in qs.items()}
    assert len(found[1243]) == len(found[1377]) == 1
    return seq, found


def hit(p, t, r):
    return [(p-r, t, False, False), (p+r, t, True, False)]


def bounds(records):
    # Entry (frame, bound, is_lower, is_strict).
    lower = [(x,y,o) for x,y,k,o in records if k]
    upper = [(x,y,o) for x,y,k,o in records if not k]
    need, ceiling = LOW, HIGH
    n_open = c_open = False
    for x,y,left_open in lower:
        for z,t,right_open in upper:
            d = x-z
            strict = left_open or right_open
            if d == 0:
                if y > t or (strict and y == t):
                    return None
                continue
            ratio = Q(y-t, d)
            if d > 0:
                if ratio > need:
                    need, n_open = ratio, strict
                elif ratio == need:
                    n_open |= strict
            elif ratio < ceiling:
                ceiling, c_open = ratio, strict
            elif ratio == ceiling:
                c_open |= strict
    if (need > HIGH or ceiling < LOW or
            (n_open and need == HIGH) or (c_open and ceiling == LOW)):
        return None
    width = max(Q(0), need-ceiling)
    attained = need < ceiling or not (n_open or c_open)
    if need < ceiling:
        a = b = (need+ceiling)/2
    else:
        a = (ceiling+LOW)/2 if c_open else ceiling
        b = (need+HIGH)/2 if n_open else need
    assert LOW <= a <= b <= HIGH
    return width, attained, a, b


def advance(records, slow=LOW, fast=HIGH):
    # Independent check: propagate the attainable interval including open endpoints.
    batch = defaultdict(list)
    for x, y, low, op in records:
        batch[x].append((y, low, op))
    last = min(batch)
    l, h, lo, ho = -10**30, 10**30, False, False
    for x in sorted(batch):
        l, h = l+slow*(x-last), h+fast*(x-last)
        last = x
        for y, low, op in batch[x]:
            if low:
                if y > l:
                    l, lo = y, op
                elif y == l:
                    lo |= op
            else:
                if y < h:
                    h, ho = y, op
                elif y == h:
                    ho |= op
        if l > h or (l == h and (lo or ho)):
            return False
    return True


def construct(records, result):
    width, attained, a, b = result
    assert advance(records, a, b)
    lower = [(x,y,o) for x,y,k,o in records if k]
    upper = [(x,y,o) for x,y,k,o in records if not k]
    slack = [t+max(a*(x-z),b*(x-z))-y
             for x,y,s in lower for z,t,q in upper if s or q]
    eps = min(slack, default=Q(1))/3
    assert eps > 0

    def clock(p):
        return max(y+eps*o+min(a*(p-x), b*(p-x)) for x,y,o in lower)

    for x,y,low,op in records:
        d = (clock(x)-y)*(1 if low else -1)
        assert d > 0 if op else d >= 0
    frames = sorted({z[0] for z in records})
    rates = [(clock(y)-clock(x))/(y-x) for x,y in zip(frames, frames[1:])]
    assert min(rates) >= a and max(rates) <= b
    if attained:
        assert max(rates)-min(rates) == width
    else:
        assert max(rates)-min(rates) > width
    return clock


def possible(p, anchors, times, r):
    low = max(y-TOL+min(LOW*(p-r-x), HIGH*(p-r-x)) for x,y in anchors)
    high = min(y+TOL+max(LOW*(p+r-x), HIGH*(p+r-x)) for x,y in anchors)
    assert -45*10**9 < low <= high < 45*10**9
    return set(range(bisect_left(times, low), bisect_right(times, high)))


def critical(name, answers):
    if not answers:
        print(name, "infeasible")
        return
    best = min(s[0] for s in answers)
    closed = any(s[0] == best and s[1] for s in answers)
    print(name, "width_ppm", f"{float(best/NOM*10**6):.6f}",
          "attained" if closed else "infimum_only")


def quartet_test(rows, selected, anchors, base, times):
    r = 300
    bank = {p: possible(p, anchors, times, r) for row in rows for p in row}
    answers, disjoint = [], []
    count = affine = comparisons = 0
    for row in rows:
        first = [i for i in sorted(bank[row[0]]) if i+3 < len(times)]
        good = []
        for i in first:
            constraints = list(base)
            for j, p in enumerate(row):
                constraints.extend(hit(p, times[i+j], r))
            result = bounds(constraints)
            comparisons += 1
            assert advance(constraints) == (result is not None)
            if result:
                f = construct(constraints, result)
                assert all(f(p-r) <= times[i+j] <= f(p+r) for j,p in enumerate(row))
                good.append(result)
        if good:
            count += 1
            if any(q[0] == 0 for q in good):
                affine += 1
                assert row == selected
            if row != selected:
                answers.extend(good)
                if set(row).isdisjoint(selected):
                    disjoint.append(row)
    assert affine == 1
    print("rows tried_windows affine variable other_disjoint", len(rows), comparisons,
          affine, count, len(disjoint))
    critical("other_quartet", answers)


def fixed_test(pair, anchors, base, times):
    r = 300
    peaks = pair[0]+pair[1]
    links = [(j,times[i]) for j,p in enumerate(peaks) for i in sorted(possible(p, anchors, times, r))]
    assert len(links) <= 12
    margins = []
    tie = []
    for states in product((-1, 0, 1), repeat=len(links)):
        constraints = list(base)
        matched = set()
        for (j,t), state in zip(links, states):
            p = peaks[j]
            if state == 0:
                constraints.extend(hit(p, t, r))
                matched.add(j)
            elif state == -1:
                constraints.append((p+r, t, False, True))
            else:
                constraints.append((p-r, t, True, True))
        result = bounds(constraints)
        assert advance(constraints) == (result is not None)
        if not result:
            continue
        f = construct(constraints, result)
        found = set()
        for j,p in enumerate(peaks):
            a, b = f(p-r), f(p+r)
            if any(a <= t <= b for t in times):
                found.add(j)
        assert matched == found
        h, l = sum(j < 4 for j in found), sum(j >= 4 for j in found)
        margins.append((h,l,h-l))
        if h <= l:
            tie.append(result)
    assert (4,0,4) in margins
    print("links feasible_cells", len(links), len(margins))
    print("H_min_max L_min_max margin_min_max", *(v for col in zip(*margins) for v in (min(col),max(col))))
    critical("H_no_better", tie)


def run(folder, audio, table, archive, s01):
    with tempfile.TemporaryDirectory() as temp:
        p = reader(folder, temp)
        p.pulses.digest(s01, p.SHA["s01.csv"])
        raw = p.inputs(audio, table)
        qs = p.questions(raw)
        seq, found = known(p, archive, qs)
        parts = p.components(raw[7071])
        x, y, times, rest = p.joint(qs, parts, 1377, 1385, seq, found)
        offset, _, pcm = rest[1378]
        _, picks = p.pulses.maxima(pcm, 240)
        active = [k+offset for k in picks]
        q = p.quartets
        rows = list(q.all_rows(active))
        pair = [tuple(p+offset for p in row) for row in q.ROWS[1378]]
        assert len(x) == len(y) == 12 and len(rows) == 320 and all(row in rows for row in pair)
        anchors = list(zip(x,y))
        base = [(z,t+sign*TOL,sign < 0,False) for z,t in anchors for sign in (-1,1)]
        pts = p.vertices(x, y, TOL)
        windows = q.ranges(pts, times)
        assert q.scores(pair,times,pts,1378,300) == [(4,4,4),(0,0,0)]
        feasible, size, disjoint = q.catalogue(active, rows, times, pts, windows)
        assert len(feasible) == size == 1 and pair[0] in feasible and not disjoint
        q.variable_rate(pair[0], times, anchors, TOL)
        quartet_test(rows, pair[0], anchors, base, times)
        fixed_test(pair, anchors, base, times)
        print("all feasible cases checked by explicit maps and forward propagation")


if __name__ == "__main__":
    run(*sys.argv[1:])
