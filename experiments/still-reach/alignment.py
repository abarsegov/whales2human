"""FL235. Every clock cell matters for both call and reference eligibility."""

from bisect import bisect_right
from functools import cache
from math import ceil, floor, inf, nextafter
from pathlib import Path
from struct import pack, unpack
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reach

# Binary64 ordering follows our earlier FL101 clock audit.
SIGN = 1 << 63
MASK = 2*SIGN-1


def index(x):
    u = unpack(">Q", pack(">d", x))[0]
    return MASK-u if u & SIGN else SIGN+u


def number(i):
    u = i-SIGN if i >= SIGN else MASK-i
    return unpack(">d", pack(">Q", u))[0]


def transitions(f):
    result = set()
    for n in range(f(-1.)+1, f(1.)+1):
        l, h = index(-1.), index(1.)
        while l+1 < h:
            k = (l+h)//2
            if f(number(k)) < n:
                l = k
            else:
                h = k
        x = number(h)
        assert f(nextafter(x, -inf)) < n <= f(x)
        result.add(x)
    return result


def sweep(tr, spans, core):
    cuts = {-1., 0., 1.}
    for start, end in spans:
        cuts.update(transitions(lambda x: ceil(start+x)))
        cuts.update(transitions(lambda x: floor(end+x)))
    for _, t, _ in core:
        for k in (-120, -30, 0, 30):
            cuts.update(transitions(lambda x: floor(((t+x)+k)*10)))
        for fn in (lambda x: ceil((t+x)-30), lambda x: floor(t+x),
                   lambda x: ceil((t+x)-60), lambda x: int((t+x)-120 >= tr.on),
                   lambda x: int((t+x)+30 >= tr.off)):
            cuts.update(transitions(fn))
    return sorted(cuts)


def possible(tr, t):
    a, b = ceil((t+1)-30), floor(t-1)
    assert a <= b
    if not tr.covered(a, b):
        return False
    z = [tr.at(j) for j in range(a, b+1)]
    return min(z) >= 10 and max(z) <= 400 and max(z)-min(z) <= 2


def unmarked(u, starts, ends, d):
    # Difference array for all shifted intervals, integer references on tag time.
    left = np.searchsorted(u, starts+d, side="left")
    right = np.searchsorted(u-30, ends+d, side="right")
    assert np.all(left <= right)
    changes = np.bincount(left, minlength=len(u)+1)-np.bincount(right, minlength=len(u)+1)
    return np.cumsum(changes)[:-1] == 0


def support(tr, spans, core, cuts, tag):
    u = np.arange(ceil(tr.on+120), min(ceil(tr.off), len(tr.z)//10)-30)
    z = tr.z
    pressure = z[(u[:, None]+np.arange(-30, 1))*10]
    u = u[(np.ptp(pressure, axis=1) <= 2) & (pressure.min(1) >= 10) & (pressure.max(1) <= 400)]
    u = u[[tr.covered(int(v)-120, int(v)+30) for v in u]]
    shallow = np.r_[0, np.cumsum(z < 10)]
    level = z[u*10]
    motion = level-z[(u-30)*10]
    early = shallow[u*10+1] != shallow[(u-120)*10]
    bad = ~np.isfinite(z)
    for a, b in tr.bad:
        bad[max(0, a):b+1] = True
    count = np.r_[0, np.cumsum(bad)]

    @cache
    def compatible(start, prev, end, post, left, right, stop):
        if start < 0 or post >= len(z) or count[post+1] > count[start]:
            return ()
        v = np.r_[z[prev], z[end], z[left*10:right*10+1:10]]
        if not (v.min() >= 10 and v.max() <= 400 and np.ptp(v) <= 2):
            return ()
        state = shallow[end+1] != shallow[start]
        return np.flatnonzero((u < stop) & (abs(level-z[end]) <= 20)
                              & (abs(motion-(z[end]-z[prev])) <= 1) & (early == state))

    @cache
    def scalar(k):
        return tr.at(k), tr.at(k)-tr.at(k-30), min(z[10*(k-120):10*k+1]) < 10

    def audit(d, free, found):
        # Direct closed-interval veto and sample check at registered probes.
        starts = sorted((x+d, y+d) for x, y in spans)
        ends = np.maximum.accumulate([e for _, e in starts])
        begins = [a for a, _ in starts]
        valid = []
        for k in map(int, u):
            i = bisect_right(begins, k)
            if not i or ends[i-1] < k-30:
                assert tr.covered(k-120, k+30) and tr.history(k) == "still"
                valid.append(k)
        assert valid == u[free].tolist()
        other = set()
        for line, t, _ in core:
            s = t+d
            if tr.history(s) != "still" or not tr.covered(s-120, s+30):
                continue
            curr, change = tr.at(s), tr.at(s)-tr.at(s-30)
            phase = min(z[floor((s-120)*10):floor(s*10)+1]) < 10
            for k in valid:
                if not k < s-60:
                    break
                a, b, state = scalar(k)
                if abs(curr-a) <= 20 and abs(change-b) <= 1 and phase == state:
                    other.add(line)
                    break
        assert other == found

    starts, ends = (np.array(v) for v in zip(*spans))
    ever = [set(), set()]
    success, spaced, simultaneous = set(), set(), set()
    min_depth = inf
    first = None
    probes = set()
    for d in cuts:
        free = unmarked(u, starts, ends, d)
        pair = [[], []]
        for key, t, role in core:
            s = t+d
            if s-120 < tr.on or s+30 >= tr.off:
                continue
            now = floor(s*10)
            ids = compatible(floor((s-120)*10), floor((s-30)*10), now, floor((s+30)*10),
                             ceil(s-30), floor(s), ceil(s-60))
            if len(ids) and np.any(free[ids]):
                ever[role].add(key)
                pair[role].append((key, t, z[now]))
        for i, t, x in pair[0]:
            for j, c, y in pair[1]:
                simultaneous.add((i, j))
                if abs(t-c) < 60:
                    continue
                spaced.add((i, j))
                min_depth = min(min_depth, abs(x-y))
                if abs(x-y) <= 20:
                    success.add((i, j))
                    if first is None:
                        first = d
        if d == 0.:
            assert tuple(map(len, pair)) == {"119a": (0, 1), "119b": (7, 0), "061b": (14, 4)}[tag]
            assert not any(abs(t-c) >= 60 and abs(x-y) <= 20
                           for _, t, x in pair[0] for _, c, y in pair[1])
        if d in (-1., 0., 1., first):
            probes.add(d)
            audit(d, free, {i for r in pair for i, _, _ in r})
    print(tag, "ever per role", *map(len, ever), "distinct joint, spaced, eligible",
          len(simultaneous), len(spaced), len(success), "min-depth-gap",
          "none" if min_depth == inf else f"{min_depth:.6f}", "checks", len(probes))
    return bool(success)


def main():
    possible_dates = set()
    for tag, tr, raw, _ in reach.archive(sys.argv[1], sys.argv[2:]):
        if tag not in ("119a", "119b", "061b"):
            continue
        spans, eligible = reach.roster(tr, raw)
        assert tuple(sum(a.role == role for a in eligible) for role in (0, 1)) == reach.POOL[tag]
        core, marked = [], 0
        for line, r in raw.items():
            if not r["Focal"] or float(r["nClicks"]) < 3:
                continue
            marked += 1
            t = float(r["TsTo"])+float(r["Duration"])
            if possible(tr, t):
                core.append((line, t, int(float(r["Focal"]))))
        assert all(a.line in {i for i, _, _ in core} for a in eligible)
        cuts = sweep(tr, spans, core)
        print(tag, "all-calls candidate core nominal clock-probes", len(spans), marked,
              len(core), len(eligible), len(cuts))
        if support(tr, spans, core, cuts, tag):
            possible_dates.add(tag[:3])
    print("additional dates possible on six tags", len(possible_dates))
    print("adjacent floats, nominal eligibility and scalar probes verified")


if __name__ == "__main__":
    main()
