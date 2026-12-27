"""Independent all-REC support recount; no individual records are printed."""
import bisect
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from itertools import accumulate

EXPECTED = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
NS = 1_000_000_000
EPS = 2_000_000

def ticks(value):
    d = Decimal(value)
    if not d.is_finite():
        raise ValueError('nonfinite time')
    return int(d * NS)

def load(path, unique):
    with open(path, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != EXPECTED:
        raise ValueError('S01 digest mismatch')
    groups = defaultdict(list)
    with open(path, newline='', encoding='utf-8-sig') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            rec = r['REC']
            if not rec:
                raise ValueError('missing REC')
            n = Decimal(r['nClicks'])
            if not n.is_finite() or n != n.to_integral_value() or n < 1:
                raise ValueError('invalid click count')
            gaps = [ticks(r[f'ICI{i}']) for i in range(1, int(n))]
            if any(g <= 0 for g in gaps):
                raise ValueError('nonpositive gap')
            start = ticks(r['TsTo'])
            try:
                role_num = Decimal(r['Whale'])
                if not role_num.is_finite() or role_num != role_num.to_integral_value():
                    raise InvalidOperation
                role = ('numeric', int(role_num))
            except (InvalidOperation, ValueError):
                role = ('unparsed', line)
            if unique:
                role = ('unique', line)
            clicks = tuple(accumulate(gaps, initial=start))
            groups[rec].append((start, line, role, clicks, tuple(gaps)))
    return groups

def audit(path, unique=False):
    answer = {}
    for rows in load(path, unique).values():
        rows.sort(key=lambda x: (x[0], x[1]))
        starts = [r[0] for r in rows]
        onset_count = Counter(starts)
        all_clicks = sorted((c, i) for i, r in enumerate(rows) for c in r[3])
        times = [c for c, _ in all_clicks]
        before = []
        end = None
        for r in rows:
            before.append(end is not None and end >= r[0])
            end = max(end, r[3][-1]) if end is not None else r[3][-1]

        def conflict(i, cutoff):
            for c in rows[i][3]:
                if c > cutoff:
                    break
                lo = bisect.bisect_left(times, c - EPS)
                hi = bisect.bisect_right(times, min(c + EPS, cutoff))
                if any(j != i for _, j in all_clicks[lo:hi]):
                    return True
            return False

        for i in range(len(rows) - 1):
            a, b = rows[i:i+2]
            lag = b[0] - a[0]
            t = b[3][-1]
            if (a[2] == b[2] or not 0 < lag <= 1_500_000_000 or
                onset_count[a[0]] != 1 or onset_count[b[0]] != 1 or
                len(a[3]) < 2 or len(b[3]) < 2 or before[i] or before[i+1]):
                continue
            if bisect.bisect_right(starts, t) > i + 2:
                continue
            if conflict(i, t) or conflict(i+1, t):
                continue
            ag = tuple(g for k, g in enumerate(a[4]) if a[3][k+1] <= t)
            bg = tuple(g for k, g in enumerate(b[4]) if b[3][k+1] <= t)
            if len(ag) >= 4 and len(bg) >= 4 and all(abs(x-y) <= EPS for x, y in zip(ag[:4], bg[:4])):
                continue
            history = []
            for j in range(bisect.bisect_left(starts, a[0] - 30*NS), i):
                h = rows[j]
                if h[3][-1] >= a[0] or onset_count[h[0]] != 1 or before[j]:
                    continue
                if j+1 < len(rows) and starts[j+1] < a[0] and h[3][-1] >= starts[j+1]:
                    continue
                if conflict(j, a[0]):
                    continue
                history.append(j)
            roster = {a[2], b[2]} | {rows[j][2] for j in history}
            if len(roster) < 3:
                continue
            hset = set(history)
            if not any(j+1 in hset and rows[j][2] != rows[j+1][2] and 0 < starts[j+1]-starts[j] <= 1_500_000_000 for j in history):
                continue
            resolved = []
            for j in range(bisect.bisect_right(starts, t), min(len(rows), bisect.bisect_right(starts, t+8*NS))):
                if len(resolved) == 2:
                    break
                if onset_count[starts[j]] != 1 or before[j] or conflict(j, rows[j][3][-1] + EPS):
                    break
                resolved.append(rows[j][2])
            outsider = len(resolved) == 2 and bool((set(resolved) & roster) - {a[2], b[2]}) and not unique
            answer[(a[1], b[1])] = (len(resolved), outsider)
    return answer

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python ro_reference.py S01.csv')
    for label, unique in [('numeric', False), ('unique', True)]:
        out = audit(sys.argv[1], unique)
        print(label, 'issued', len(out), 'first', sum(n >= 1 for n, _ in out.values()),
              'both', sum(n == 2 for n, _ in out.values()),
              'outsider', '-' if unique else sum(x for _, x in out.values()))

if __name__ == '__main__':
    main()
