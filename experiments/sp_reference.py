import csv
import json
import sys
from collections import defaultdict
from fractions import Fraction as F


def loss(rows, t=F(0)):
    return sum((w * abs(y - max(F(0), b + x*t)) for w, y, b, x in rows), F(0))


def slope(y, b, x, t):
    z = b + x*t
    return F(0) if z <= 0 else (x if z > y else -x)


def minimum(rows, nonnegative=False):
    # Aggregate exact changes in the derivative at clipping and target crossings.
    events = defaultdict(F)
    initial = F(0)
    for w, y, b, x in rows:
        if not x:
            continue
        if x < 0:
            # On the far left the prediction is above y and falls with slope x.
            initial += w * x
        points = sorted(set([-b/x] + ([(y-b)/x] if y > 0 else [])))
        for i, p in enumerate(points):
            gaps = [abs(p-q) for q in points if q != p]
            epsilon = min(gaps)/2 if gaps else F(1)
            events[p] += w * (slope(y,b,x,p+epsilon)-slope(y,b,x,p-epsilon))
    points = sorted(events)
    if nonnegative:
        current, value = F(0), loss(rows)
        derivative = initial + sum((events[p] for p in points if p <= 0), F(0))
        points = [p for p in points if p > 0]
    elif points:
        current, value, derivative = points[0], loss(rows, points[0]), initial
        # The left tail is constant or decreases toward its first event.
    else:
        return loss(rows)
    best = value
    for p in points:
        value += derivative * (p-current)
        best = min(best, value)
        derivative += events[p]
        current = p
    return best


def scores(records):
    groups = defaultdict(lambda: defaultdict(list))
    for r in records:
        groups[r['group']][r['direction']].append(r)
    weighted = []
    for directions in groups.values():
        for entries in directions.values():
            w = F(1, len(groups)*len(directions)*len(entries))
            for r in entries:
                weighted.append((r, w))
    def base(name):
        return sum((w*abs(r['y']-max(F(0),r[name])) for r,w in weighted),F(0))
    def fitted(key, name):
        buckets = defaultdict(list)
        for r,w in weighted:
            buckets[r[key]].append((w,r['y'],r[name],F(1)))
        return sum((minimum(bucket) for bucket in buckets.values()), F(0))
    patterns = defaultdict(list)
    for r,w in weighted:
        patterns[r['bits']].append((r,w))
    flexible = F(0)
    for entries in patterns.values():
        flexible += min(minimum([(w,r['y'],r[name],F(1)) for r,w in entries]) for name in ('H','C'))
    multiplier = minimum([(w,r['y'],r['C'],r['cue']) for r,w in weighted], True)
    return {'H':base('H'), 'C':base('C'), 'C_plus_nonnegative_cue_multiplier':multiplier,
            'C_offset_per_cue':fitted('cue','C'), 'H_offset_per_bits':fitted('bits','H'),
            'C_offset_per_bits':fitted('bits','C'), 'H_or_C_offset_per_bits':flexible}


def self_test():
    # A negative prediction is clipped; optimal offset is 2, yielding zero.
    rows = [(F(1,2),F(0),F(-2),F(1)), (F(1,2),F(3),F(1),F(1))]
    assert minimum(rows) == 0
    assert minimum(rows, True) == 0
    assert minimum([(F(1),F(0),F(2),F(1))], True) == 2
    assert minimum([(F(1),F(1),F(4),F(-2))], True) == 0
    assert minimum([(F(1),F(0),F(4),F(-2))], True) == 0
    mixed = [(F(1,2), F(1), F(4), F(-2)), (F(1,2), F(2), F(0), F(1))]
    assert minimum(mixed, True) == F(1,4)
    print('synthetic clipping and nonnegative-boundary checks passed')


def main():
    if len(sys.argv) == 2 and sys.argv[1] == '--self-test':
        self_test(); return
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python sp_reference.py INPUT.csv | --self-test')
    with open(sys.argv[1], newline='', encoding='utf-8-sig') as f:
        records = list(csv.DictReader(f))
    if not records:
        raise ValueError('empty input')
    for r in records:
        if len(r['bits']) != 5 or set(r['bits']) - {'0','1'}:
            raise ValueError('bits must be five binary digits')
        for k in ('cue','y','H','C'):
            r[k] = F(r[k])
    print(json.dumps({k:float(v) for k,v in scores(records).items()}, indent=2))


if __name__ == '__main__':
    main()
