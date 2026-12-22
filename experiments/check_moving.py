"""Independent MD-01 row and arithmetic check; source S160W, Wensveen et al. and 3S-2019-OPS.

Measurement audit of @ERuban's T-1636, building on @weals-theater's T-629;
MD-01 by @abarsegov with OpenAI Codex. No raw data are distributed here.
"""
import bisect
import hashlib
import math
import sys
from collections import Counter, defaultdict

import numpy as np
import rdata

DIGEST = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
PAIRS = [('sw19_241a', 'sw19_241b'), ('sw19_244a', 'sw19_245a'),
         ('sw19_255b', 'sw19_255c'), ('sw19_259a', 'sw19_259b')]
MINUTE = 600  # tenths of a second


def rows_from_source(source):
    table = source['mtab']
    mask = np.asarray(source['fitBool_baseline']).reshape(-1)
    if len(mask) != len(table) or any(x not in (True, False, 0, 1) for x in mask):
        raise ValueError('baseline mask must be positional and complete')
    tags = {name: [] for pair in PAIRS for name in pair}
    for pos, (row_id, row) in enumerate(table.iterrows()):
        name = str(row['ind'])
        if name not in tags:
            continue
        seconds = float(row['datetime'])
        tick = round(seconds * 10)
        if not math.isfinite(seconds) or abs(seconds * 10 - tick) > 0.001:
            raise ValueError('time is not a finite tenth of a second')
        depth = float(row['depth_first']) if mask[pos] else math.nan
        mark = float(row['BUZZ_pres']) if mask[pos] else math.nan
        tags[name].append((tick, int(row_id), depth, mark))
    for name, rows in tags.items():
        rows.sort()
        if not rows or any(y[0] - x[0] != MINUTE for x, y in zip(rows, rows[1:])):
            raise ValueError(f'{name} is not a complete exact one-minute grid')
    return tags


def interpolate(rows, times, t):
    k = bisect.bisect_left(times, t)
    if k < len(rows) and times[k] == t:
        return rows[k][2]
    if k == 0 or k == len(rows):
        return math.nan
    left, right = rows[k - 1], rows[k]
    if not (math.isfinite(left[2]) and math.isfinite(right[2])):
        return math.nan
    return left[2] + (right[2] - left[2]) * (t - left[0]) / (right[0] - left[0])


def calculate(source, report=False):
    tags = rows_from_source(source)
    result = {}
    stats = defaultdict(Counter)
    for pair in PAIRS:
        for aname, bname in (pair, pair[::-1]):
            a, b = tags[aname], tags[bname]
            times = [r[0] for r in a]
            for i in range(3, len(b)):
                t = b[i][0]
                j = bisect.bisect_right(times, t - MINUTE) - 1
                if j < 3 or not (MINUTE <= t - times[j] < 2 * MINUTE):
                    continue
                if not all(math.isfinite(r[2]) for r in b[i-3:i+1] + a[j-3:j+1]):
                    continue
                if not all(math.isfinite(r[3]) for r in b[i-3:i] + a[j-3:j]):
                    continue
                b0, layer = b[i][2], a[j][2]
                gap = layer - b0
                if min(b0, layer) < 30 or not 10 <= abs(gap) <= 150:
                    continue
                if (b0 - b[i-1][2]) * (1 if gap > 0 else -1) < 10:
                    continue
                flag = int(a[j-1][3] > 0)
                group = (pair, flag)
                stats[group]['issued'] += 1
                if i + 2 >= len(b) or not all(math.isfinite(r[2]) for r in b[i+1:i+3]):
                    continue
                stats[group]['followup'] += 1
                a0 = interpolate(a, times, t)
                a1 = interpolate(a, times, t + 2 * MINUTE)
                if not (math.isfinite(a0) and math.isfinite(a1)):
                    continue
                stats[group]['aligned'] += 1
                b1 = b[i+2][2]
                f0 = abs(b0-a0) - abs(b1-a0)
                f1 = abs(b0-a1) - abs(b1-a1)
                g0 = abs(b0-a0) - abs(b0-a1)
                g1 = abs(b1-a0) - abs(b1-a1)
                bc, ac = (f0+f1)/2, (g0+g1)/2
                closing = abs(b0-a0) - abs(b1-a1)
                if not math.isclose(bc + ac, closing, rel_tol=1e-12, abs_tol=1e-9):
                    raise ArithmeticError('contributions do not sum to closing')
                improvement = abs(b0 + 2*(b0-b[i-1][2]) - a1) - abs(b1-a1)
                key = (b[i][1], a[j-1][1])
                if key in result:
                    raise ValueError('duplicate source row key')
                result[key] = (bc, ac, improvement)
                for label, value in [('B', bc), ('A', ac), ('continuation', improvement)]:
                    stats[group][label] += value
    if report:
        for pair in PAIRS:
            for flag in (0, 1):
                c = stats[(pair, flag)]
                n = c['aligned']
                means = {k: c[k]/n if n else None for k in ('B', 'A', 'continuation')}
                print(pair, 'mark', flag, 'issued/followup/aligned',
                      c['issued'], c['followup'], n, 'means', means)
    return result


def rebuild(path):
    with open(path, 'rb') as stream:
        if hashlib.sha256(stream.read()).hexdigest() != DIGEST:
            raise ValueError('source SHA-256 does not match MD-01')
    return calculate(rdata.read_rda(path))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check_moving.py Supplementary_data.Rdata')
    with open(sys.argv[1], 'rb') as stream:
        if hashlib.sha256(stream.read()).hexdigest() != DIGEST:
            raise ValueError('source SHA-256 does not match MD-01')
    rows = calculate(rdata.read_rda(sys.argv[1]), report=True)
    print('eligible aligned row keys:', len(rows))
