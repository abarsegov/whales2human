import bisect
import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation, localcontext

D = Decimal
EPS = D('0.000000001')
PAIRS = {
    '2014-04-29': ('sw119a', 'sw119b'),
    '2015-03-19': ('sw078a', 'sw078c'),
    '2015-03-31': ('sw090a', 'sw090b'),
    '2015-04-01': ('sw091a', 'sw091b'),
    '2016-05-12': ('sw133a', 'sw133b'),
}


def number(value):
    try:
        x = D(str(value).strip())
        return x if x.is_finite() else None
    except (InvalidOperation, ValueError):
        return None


def counts(csv_path, free):
    """Return six nested stage counts and three near-side counts per date."""
    with localcontext() as ctx:
        ctx.prec = 50
        rows = defaultdict(list)
        with csv_path.open(encoding='utf-8-sig', newline='') as f:
            for line, raw in enumerate(csv.DictReader(f), 2):
                rec = raw['REC']
                tag = raw['Tag']
                if tag not in {t for pair in PAIRS.values() for t in pair}:
                    continue
                time = number(raw['TsTo'])
                n = number(raw['nClicks'])
                if time is None:
                    continue
                gaps = []
                if n is not None and n == n.to_integral_value():
                    for i in range(1, min(max(int(n) - 1, 0), 40) + 1):
                        gap = number(raw.get('ICI' + str(i), ''))
                        if gap is None or gap <= 0:
                            break
                        gaps.append(gap)
                pulses = sorted(x for x in (number(raw.get('IPI' + str(i), '')) for i in range(1, 4)) if x is not None and 0 < x < 65535)
                median = None
                if len(pulses) >= 2:
                    m = len(pulses) // 2
                    median = pulses[m] if len(pulses) % 2 else (pulses[m - 1] + pulses[m]) / 2
                focal = raw['Focal'] if raw['Focal'] in ('0.0', '1.0') else None
                rows[(tag, rec)].append((time, line, gaps, focal, raw['Whale'].strip(), median))
        for group in rows.values():
            group.sort(key=lambda r: (r[0], r[1]))
        bytag = defaultdict(list)
        for (tag, rec), group in rows.items():
            bytag[tag].extend((rec, row) for row in group)
        times = {key: [r[0] for r in group] for key, group in rows.items()}

        def match(a, b):
            return len(a[2]) >= 2 and len(b[2]) >= 2 and all(abs(a[2][i] - b[2][i]) <= D('.001') + EPS for i in (0, 1))

        def near(tag, rec, b, q):
            third = b[0] + b[2][0] + b[2][1]
            group = rows[(tag, rec)]
            index = bisect.bisect_right(times[(tag, rec)], third)
            if index == len(group):
                return None
            a = group[index]
            h = a[0] - third
            lo, hi = h + D('.005') - EPS, h + D('.025') + EPS
            if (max(lo, D('.030')) <= min(hi, D('.300'))) if free else (lo <= q <= hi):
                return a
            return None

        def roles(b, a):
            return b[3] in ('0.0', '1.0') and a[3] in ('0.0', '1.0') and b[3] != a[3] and bool(b[4]) and bool(a[4]) and b[4] != a[4]

        def pulse(b, a):
            return b[5] is not None and a[5] is not None and abs(b[5] - a[5]) > D('.10') + EPS

        result = {}
        for date, tags in PAIRS.items():
            total = [0] * 9
            for tag, other in (tags, tags[::-1]):
                for rec, b in bytag[tag]:
                    if b[3] != '1.0' or len(b[2]) < 2:
                        continue
                    x, y = b[2][:2]
                    if not (D('.030') <= x <= D('.300') and D('.030') <= y <= D('.300') and max(x, y) <= D('1.20') * min(x, y) + EPS):
                        continue
                    stages = [True, False, False, False, False, False]
                    focal_near = companion_near = False
                    q = (x + y) / 2
                    for rec2, b2 in bytag[other]:
                        if b2[3] != '0.0' or not match(b, b2):
                            continue
                        stages[1] = True
                        a1, a2 = near(tag, rec, b, q), near(other, rec2, b2, q)
                        focal_near |= a1 is not None
                        companion_near |= a2 is not None
                        if a1 is None and a2 is None:
                            continue
                        stages[2] = True
                        for a, b_here, b_there, opposite_group, switched in ((a1, b, b2, rows[(other, rec2)], False), (a2, b2, b, rows[(tag, rec)], True)):
                            if a is None:
                                continue
                            for acopy in opposite_group:
                                if not match(a, acopy):
                                    continue
                                stages[3] = True
                                if roles(b_here, a) and roles(b_there, acopy):
                                    stages[4] = True
                                    if pulse(b_here, a) and pulse(b_there, acopy):
                                        stages[5] = True
                    for i, passed in enumerate(stages):
                        total[i] += int(passed)
                    total[6] += int(focal_near and not companion_near)
                    total[7] += int(companion_near and not focal_near)
                    total[8] += int(focal_near and companion_near)
            result[date] = tuple(total)
        return result
