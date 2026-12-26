"""Independent integer-clock replay of the witness-window search.

Run: python -I ww_check.py DATA FR SR PINS S01 CLOCKS S06DIR...
Only aggregate output; the imported SR/FR programs also print aggregate checks.
"""
import csv
import hashlib
import re
import runpy
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

US = 1000000


def micro(value):
    return int(round(Decimal(value) * US))


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def distance(a, b, c, d):
    # Closed integer intervals; all forecast windows are (T,T+1s].
    return max(0, c-b, a-d)


def main():
    if len(sys.argv) < 8:
        raise SystemExit(__doc__)
    root, frfile, srfile, pins, s01file, clocks, *dirs = map(Path, sys.argv[1:])
    fr, sr = runpy.run_path(str(frfile)), runpy.run_path(str(srfile))
    rows, gain, _ = sr['locked'](fr, root)
    depth = sr['sensor']({r[0] for r in rows}, pins, dirs)
    patterns = sr['candidates'](rows, depth, 'two')
    winners = [p for p in patterns if gain + sum(rows[i][2] for i in p) <= 0]
    assert len(winners) == 1
    witness = winners[0]
    print('unique reversing two-metre pattern, windows', len(witness))

    raw = s01file.read_bytes()
    expected = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
    assert hashlib.sha256(raw).hexdigest() == expected or hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest() == expected
    limits = {}
    for r in fr['data'](root/'deployments.csv', 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'):
        limits['sw' + r['tag'].split('_')[1]] = (micro(r['on_whale_s']), micro(r['off_whale_s']))

    s19 = list(fr['data'](root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv',
                          '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'))
    one = read_csv(s01file)
    starts = [defaultdict(set), defaultdict(set)]
    wall = {}
    for r in s19:
        tag = r['Tag']
        if tag not in limits:
            continue
        starts[1][tag].add(micro(r['TsTo']))
        if tag[2:5] in ('106', '100', '114') and r['Date'] and r['TagOnTime']:
            dt = datetime.strptime(r['Date'] + ' ' + r['TagOnTime'], '%d-%m-%Y %H:%M:%S')
            stamp = (dt.toordinal()*86400 + dt.hour*3600 + dt.minute*60 + dt.second)*US
            assert wall.setdefault(tag, stamp) == stamp
    for r in one:
        tag = r['REC'][:6]
        if tag in limits:
            starts[0][tag].add(micro(r['TsTo']))
    alltags = set(starts[0]) | set(starts[1])

    residual = {}
    for line in clocks.read_text(encoding='utf-8').splitlines():
        match = re.match(r'^\d{4}-\d\d-\d\d\s+(sw\d{3}[a-z])\s+.*?\s+\d+\s+against\s+\d+\s+([+\-\d, ]+)$', line)
        if match:
            nums = [int(x) for x in re.findall(r'[+-]?\d+', match.group(2))]
            if nums:
                residual[match.group(1)] = (min(nums)*US, max(nums)*US)
    assert all(t in residual for t in ('sw106a','sw106b','sw114a','sw114b','sw100a','sw100b'))
    sound = {'sw078a': 0, 'sw078b': micro('1224.22'), 'sw078c': micro('2466.84')}

    def offsets(a, b, extra):
        if a[2:5] == '078':
            mid = sound[a] - sound[b]
            return mid-(5+extra)*US, mid+(5+extra)*US
        assert a in wall and b in wall and a in residual and b in residual
        delta = wall[a]-wall[b]
        alo, ahi = residual[a]
        blo, bhi = residual[b]
        return delta-ahi+blo-(5+extra)*US, delta-alo+bhi+(5+extra)*US

    def peers(a, strict):
        if a[2:5] not in ('078','100','106','114') or (strict and a == 'sw078b'):
            return []
        return sorted(b for b in alltags if b != a and b[2:5] == a[2:5]
                      and not (strict and b == 'sw078b'))

    def active(tag, t):
        return limits[tag][0] <= t <= limits[tag][1]

    def same(tag, lo, hi):
        found = [t for t in starts[0][tag] if lo <= t <= hi and active(tag, t)]
        novel = [t for t in found if not any(abs(t-u) <= 1000 for u in starts[1][tag] if active(tag, u))]
        return bool(found), bool(novel)

    def cross(tag, lo, hi, extra, strict):
        attached = marked = False
        for other in peers(tag, strict):
            dl, dh = offsets(tag, other, extra)
            left, right = lo+dl, hi+dh
            on, off = limits[other]
            attached |= max(left, on) <= min(right, off)
            marked |= any(max(left, on) <= t <= min(right, off)
                          for source in starts for t in source[other])
        return attached, marked

    same_all = [same(tag, t+1, t+US) for tag, t, _ in rows]
    print('same tag S01 any, S01 not within 1ms of S19A',
          sum(x[0] for x in same_all), sum(x[1] for x in same_all))
    for name, extra, strict in [('base',0,False), ('plus60',60,False), ('strict',0,True)]:
        pairs = [cross(tag, t+1, t+US, extra, strict) for tag, t, _ in rows]
        print(name, 'possible attachment, actual on-tag onset, novel-or-cross, any-or-cross',
              sum(x[0] for x in pairs), sum(x[1] for x in pairs),
              sum(s[1] or x[1] for s, x in zip(same_all,pairs)),
              sum(s[0] or x[1] for s, x in zip(same_all,pairs)))
        for kind in (1, 0):
            indices = [i for i, (s, x) in enumerate(zip(same_all,pairs)) if s[kind] or x[1]]
            vals = [rows[i][2] for i in indices]
            print(name, 'novel' if kind else 'any', 'union count, relaxed gain low/high',
                  len(indices), '%.10f' % (gain+sum(min(0,v) for v in vals)),
                  '%.10f' % (gain+sum(max(0,v) for v in vals)))
        print(name, 'overlap novel/cross, any/cross',
              sum(s[1] and x[1] for s,x in zip(same_all,pairs)),
              sum(s[0] and x[1] for s,x in zip(same_all,pairs)))

    for i in witness:
        tag, t, _ = rows[i]
        lo, hi = t+1, t+US
        attach, onmarks, offmarks = [], [], []
        for other in peers(tag, False):
            dl, dh = offsets(tag, other, 0)
            on, off = limits[other]
            attach.append(distance(lo, hi, on-dh, off-dl))
            for mark in starts[0][other] | starts[1][other]:
                target = onmarks if active(other, mark) else offmarks
                target.append(distance(lo, hi, mark-dh, mark-dl))
        def seconds(values):
            return 'none' if not values else '%.6f' % (min(values)/US)
        print('witness minimum distance seconds: attachment, on-tag start, off-tag start',
              seconds(attach), seconds(onmarks), seconds(offmarks))


if __name__ == '__main__':
    main()
