"""Optimistic finite-panel limits for the first B return in PR 3672."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from math import erfc, fsum, log, sqrt
from pathlib import Path
from statistics import mean, median

TAGS = '106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a'.split()
ECHO = {899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799}
SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


@dataclass(frozen=True)
class Trial:
    group: str
    x: float
    e: float
    y: float | None
    status: str


def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    groups = defaultdict(list)
    times, role, clicks = {}, {}, {}
    with path.open(encoding='utf-8') as f:
        for i, r in enumerate(csv.DictReader(f)):
            tag = r['Tag'][2:]
            if tag not in TAGS:
                continue
            groups[tag, r['REC'], r['Bout']].append(i)
            role[i] = int(r['Whale'])
            times[i] = t = D(r['TsTo'])
            clicks[i] = [t]
            for j in range(1, 41):
                gap = D(r['ICI'+str(j)] or 0)
                if gap > 0:
                    t += gap
                    clicks[i].append(t)
    bad = ECHO.copy()
    for seq in groups.values():
        seq.sort(key=times.get)
        count = Counter(times[i] for i in seq)
        bad.update(i for i in seq if count[times[i]] > 1)
        pulses = sorted((t, i) for i in seq for t in clicks[i])
        left = 0
        for right, (t, i) in enumerate(pulses):
            while pulses[left][0] <= t-D('.001'):
                left += 1
            for j in range(left, right):
                other = pulses[j][1]
                if role[other] != role[i]:
                    bad.update([i, other])
    return groups, times, role, bad


def own(period, age):
    def survival(t):
        return .5*erfc(log((age+t)/period)/(.35*sqrt(2)))
    target = (survival(0) + survival(10))/2
    lo, hi = 0., 10.
    for _ in range(60):
        mid = (lo+hi)/2
        if survival(mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def collect(path):
    groups, times, role, bad = read(path)
    rows = []
    for (tag, _, _), seq in groups.items():
        g = {'091b': '090b', '134a': '133a'}.get(tag, tag)
        for j in range(1, len(seq)):
            cue, b = seq[j], seq[j-1]
            age = times[cue]-times[b]
            if cue in bad or role[cue] == role[b] or age > 10:
                continue

            def period(label):
                recent = []
                for k in range(j-1, -1, -1):
                    i = seq[k]
                    if role[i] != label:
                        continue
                    if recent and times[recent[-1]]-times[i] > 30:
                        break
                    recent.append(i)
                    if len(recent) == 6:
                        break
                if len(recent) < 3 or bad.intersection(recent):
                    return None
                v = median(times[x]-times[y] for x, y in zip(recent, recent[1:]))
                return (v, recent[0]) if D('1.5') <= v <= 8 else None

            a_hist, b_hist = period(role[cue]), period(role[b])
            if not a_hist or not b_hist:
                continue
            pa, prev_a = a_hist
            gap = times[cue]-times[prev_a]
            e = gap-pa
            if gap > 12 or not D('.5') < abs(e) < pa/2:
                continue
            x = own(float(b_hist[0]), float(age))
            nxt = next((i for i in seq[j+1:] if role[i] == role[b]), None)
            if nxt is None or times[nxt]-times[cue] > 10:
                status = 'missing'
            elif nxt in bad:
                status = 'flagged'
            else:
                status = 'scored'
            y = float(times[nxt]-times[cue]) if status == 'scored' else None
            rows.append(Trial(g, x, float(e), y, status))
    return rows


def predicted(r, k):
    return max(0., min(10., r.x+k*r.e))


def group(rows):
    blocks = defaultdict(list)
    for r in rows:
        blocks[r.group].append(r)
    return blocks


def check(rows):
    counts = Counter(r.status for r in rows)
    print('issued / status', len(rows), sorted(counts.items()))
    assert counts == dict(scored=96, flagged=6, missing=17)
    data = [r for r in rows if r.y is not None]
    for name, subset in [('scored', data), ('with missing', [r for r in rows if r.status != 'flagged']),
                         ('with both', rows)]:
        sizes = sorted(map(len, group(subset).values()))
        print(name, 'group sizes / at least five', sizes, sum(n >= 5 for n in sizes))
    losses = [mean(mean(abs(r.y-predicted(r, k)) for r in b) for b in group(data).values())
              for k in (0, .5, -.5)]
    print('own / follow / mirror s', *(f'{x:.7f}' for x in losses))
    assert [round(v, 3) for v in losses] == [1.072, 1.272, 1.454]
    return data


def knots(rows, lo=0., hi=1.):
    out = {lo, hi}
    for r in rows:
        for boundary in (0., 10., r.y):
            if boundary is not None:
                root = (boundary-r.x)/r.e
                if lo < root < hi:
                    out.add(root)
    return sorted(out)


def weighted(rows):
    sizes = Counter(r.group for r in rows)
    return [(r, 1/(sizes[r.group]*len(sizes))) for r in rows]


def gain(w, k):
    return fsum(p*(abs(r.x-r.y)-abs(predicted(r, k)-r.y)) for r, p in w)


def peak(w, lo, hi):
    return max((gain(w, k), k) for k in knots([r for r, _ in w], lo, hi))


def observed(data):
    w = weighted(data)
    for lo, hi in [(0., 1.), (-1., 0.)]:
        best, k = peak(w, lo, hi)
        grid = max(gain(w, lo+j/10000) for j in range(10001))
        assert grid <= best+1e-12 and best-grid <= sum(abs(r.e)*p for r, p in w)*.00005+1e-12
        print('k limits / best gain s / k / grid gain s', int(lo), int(hi),
              f'{best:+.8f}', f'{k:+.8f}', f'{grid:+.8f}')
    for lo in (0., -1.):
        split = [peak([(r, p) for r, p in w if (r.e > 0) == late], lo, 1.) for late in (False, True)]
        print('separate early and late, lower k / ceiling s', int(lo), f'{sum(x for x, _ in split):+.8f}')
    omit = [peak(weighted([r for r in data if r.group != g]), 0., 1.)[0] for g in sorted(group(data))]
    print('follow reoptimized omitting each group, range s', f'{min(omit):+.8f}', f'{max(omit):+.8f}')


def optimistic(blocks, k):
    # All nine groups are already represented. Adding cases changes only
    # their within-group denominators and the number reaching five scores.
    dp = {0: 0.}
    full = []
    for block in blocks.values():
        known = [r for r in block if r.y is not None]
        assert known
        total = fsum(abs(r.x-r.y)-abs(predicted(r, k)-r.y) for r in known)
        upside = sorted((abs(predicted(r, k)-r.x) for r in block if r.y is None), reverse=True)
        n = len(known)
        options = [(n+j, (total+fsum(upside[:j]))/(n+j)) for j in range(len(upside)+1)]
        full.append(options[-1][1])
        nex = {}
        for q, cumulative in dp.items():
            for size, score in options:
                m = q + int(size >= 5)
                nex[m] = max(nex.get(m, -float('inf')), cumulative+score)
        dp = nex
    return (max(dp.values())/len(blocks), max(v for q, v in dp.items() if q >= 5)/len(blocks),
            mean(full))


def missing(rows):
    for flag in (False, True):
        allow = [r for r in rows if flag or r.status != 'flagged']
        blocks = group(allow)
        assert len(blocks) == 9 and sum(sum(x.y is not None for x in b) >= 5 for b in blocks.values()) == 4
        # For a fixed subset the optimistic total is affine between knots.
        # A maximum over subsets cannot exceed the two endpoints there.
        print('recoverable', sum(r.y is None for r in allow))
        for label, values in [('half', [.5]), ('follow', knots(allow))]:
            optima = [max(v) for v in zip(*(optimistic(blocks, k) for k in values))]
            assert optima[0]+1e-12 >= optima[1] >= optima[2]-1e-12
            print(label, 'best subset / with support / all recovered, upper gains s',
                  *(f'{v:+.8f}' for v in optima))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    rows = collect(Path(sys.argv[1]))
    data = check(rows)
    observed(data)
    missing(rows)
