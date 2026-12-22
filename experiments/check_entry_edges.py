"""Independent Decimal edge search for the PI-02 opportunity bounds."""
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


def edges(path, relabel):
    """Return prefix, onset, copied-onset and any-click edge sets by date."""
    with localcontext() as ctx:
        ctx.prec = 50
        tags = {tag for pair in PAIRS.values() for tag in pair}
        by_tag = defaultdict(list)
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            _ = reader.fieldnames
            previous_end = reader.line_num
            for raw in reader:
                line = previous_end + 1
                previous_end = reader.line_num
                tag = raw['Tag']
                if tag not in tags:
                    continue
                t = number(raw['TsTo'])
                n = number(raw['nClicks'])
                if t is None:
                    continue
                gaps = []
                if n is not None and n == n.to_integral_value():
                    for i in range(1, min(max(int(n) - 1, 0), 40) + 1):
                        gap = number(raw.get('ICI' + str(i), ''))
                        if gap is None or gap <= 0:
                            break
                        gaps.append(gap)
                marks = [t]
                for gap in gaps:
                    marks.append(marks[-1] + gap)
                by_tag[tag].append((line, raw['Focal'], gaps, marks))
        for group in by_tag.values():
            group.sort(key=lambda row: (row[3][0], row[0]))

        def stable(row):
            g = row[2]
            return (len(g) >= 2 and D('.030') <= g[0] <= D('.300')
                    and D('.030') <= g[1] <= D('.300')
                    and max(g[0], g[1]) <= D('1.20') * min(g[0], g[1]) + EPS)

        def matches(a, b):
            return (len(a[2]) >= 2 and len(b[2]) >= 2
                    and all(abs(a[2][i] - b[2][i]) <= D('.001') + EPS for i in (0, 1)))

        def candidates(group, prefix, q, any_click):
            third = prefix[3][2]
            lo = third + q - D('.025') - EPS
            hi = third + q - D('.005') + EPS
            return [r for r in group if r[0] != prefix[0]
                    and any(third < t and lo <= t <= hi
                            for t in (r[3] if any_click else r[3][:1]))]

        result = {}
        for date, (first, second) in PAIRS.items():
            graphs = tuple(set() for _ in range(4))
            for tag, other in ((first, second), (second, first)):
                for b in by_tag[tag]:
                    if not stable(b) or (not relabel and b[1] != '1.0'):
                        continue
                    q = (b[2][0] + b[2][1]) / 2
                    starts = candidates(by_tag[tag], b, q, False)
                    clicks = candidates(by_tag[tag], b, q, True)
                    for bp in by_tag[other]:
                        if (not relabel and bp[1] != '0.0') or not matches(b, bp):
                            continue
                        edge = (b[0], bp[0]) if tag == first else (bp[0], b[0])
                        graphs[0].add(edge)
                        starts2 = candidates(by_tag[other], bp, q, False)
                        if starts or starts2:
                            graphs[1].add(edge)
                            if (any(matches(a, ac) for a in starts for ac in by_tag[other] if ac[0] != bp[0])
                                or any(matches(a, ac) for a in starts2 for ac in by_tag[tag] if ac[0] != b[0])):
                                graphs[2].add(edge)
                        if clicks or candidates(by_tag[other], bp, q, True):
                            graphs[3].add(edge)
            result[date] = graphs
        return result
