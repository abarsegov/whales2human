"""Independent, scalar reference selector for S19A tempo pairs."""
from decimal import Decimal, InvalidOperation


def select(rows, ctx):
    """Return qualifying (wearer line, other line) pairs from raw CSV rows."""
    events = []
    for line, row in rows.items():
        label = row.get('guy_coda_type', '')
        if 'NOISE' in label.upper():
            continue
        try:
            gaps = []
            for i in range(1, 41):
                value = row.get('ICI%d' % i, '').strip()
                if value:
                    gap = Decimal(value)
                    if gap > 0:
                        gaps.append(gap)
            start = Decimal(row.get('TsTo', '').strip())
        except (InvalidOperation, ValueError):
            continue
        if len(gaps) < 2 or not start.is_finite() or any(not g.is_finite() for g in gaps):
            continue
        clicks = [start]
        for gap in gaps:
            clicks.append(clicks[-1] + gap)
        events.append((line, row.get('Tag', ''), row.get('REC', ''),
                       row.get('Focal', '')[:1], label, len(gaps), clicks))

    counts = {}
    for _, tag, _, side, label, n, _ in events:
        key = (tag, side, label, n)
        counts[key] = counts.get(key, 0) + 1
    eligible = [e for e in events if counts[(e[1], e[3], e[4], e[5])] >= 5]
    result = set()
    for b in eligible:
        if b[4] != '1+1+3':
            continue
        candidates = []
        for a in eligible:
            if a[0] == b[0] or (a[1], a[2], a[4], a[5]) != (b[1], b[2], b[4], b[5]):
                continue
            if not (a[3] != b[3] or a[3] == '?' or b[3] == '?' or not a[3] or not b[3]):
                continue
            if not a[6][0] < b[6][0] < a[6][-1]:
                continue
            if any(abs(x - y) <= Decimal('0.003') for x in a[6] for y in b[6]):
                continue
            candidates.append(a)
        if not candidates:
            continue
        a = min(candidates, key=lambda x: (-x[6][0], x[0]))
        delays = [y - x for x, y in zip(a[6], b[6])]
        if max(delays) - min(delays) < Decimal('0.002'):
            continue
        if not any(c[0] not in (a[0], b[0]) and
                   (c[1], c[2], c[3], c[4], c[5]) == (a[1], a[2], a[3], a[4], a[5]) and
                   abs(c[6][0] - a[6][0]) < Decimal('60') for c in eligible):
            continue
        w, o = (a, b) if a[3] == '1' else (b, a)
        if ctx.get(w[0], {}).get('motion') == 'ok' and ctx.get(w[0], {}).get('dual_credit') == '0':
            result.add((w[0], o[0]))
    return result


def _selfcheck():
    def row(side, start, gaps='1,1'):
        r = {'Tag': 'T', 'REC': 'R', 'Focal': side, 'guy_coda_type': '1+1+3', 'TsTo': str(start)}
        r.update({'ICI%d' % (i + 1): v for i, v in enumerate(gaps.split(','))})
        return r
    rows = {2: row('1', 0), 3: row('2', '.5', '1,1.01')}
    for i in range(4, 8):
        rows[i] = row('1', 10 + i * 70)
    for i in range(8, 12):
        rows[i] = row('2', 10 + i * 70)
    rows[4] = row('1', 10)
    ctx = {2: {'motion': 'ok', 'dual_credit': '0'}}
    assert select(rows, ctx) == {(2, 3)}
    rows[3] = row('2', '.5', '1,1.001')
    assert not select(rows, ctx)
    rows[3] = row('2', '.003', '1,1.01')
    assert not select(rows, ctx)
    rows[3] = row('2', '.5', '1,1.01')
    ctx[2]['dual_credit'] = '1'
    assert not select(rows, ctx)


if __name__ == '__main__':
    _selfcheck()
    print('synthetic selfcheck passed')
