import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal

NS = 1_000_000_000
TOL = 2_000_000
EXPECTED = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def audit(path, mode):
    """Return issued line pairs and their sequentially resolved outcome count."""
    if mode not in ('primary', 'numeric', 'unique'):
        raise ValueError('unknown mode')
    raw = open(path, 'rb').read()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('S19A digest mismatch')
    import io
    records = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline='')))
    totals = Counter()
    for r in records:
        tag = r['Tag'].strip().lower()
        year = r['Date'].strip()[-4:]
        totals[(year, tag[2:5], tag)] += 1
    winners = {}
    for (year, day, tag), count in totals.items():
        if tag in ('sw106a', 'sw133b'):
            continue
        k = (year, day)
        if k not in winners or (-count, tag) < (-winners[k][0], winners[k][1]):
            winners[k] = (count, tag)
    incomplete_recs = {r['REC'].strip() for r in records if int(r['nClicks']) > 41}
    groups = defaultdict(list)
    for line, r in enumerate(records, 2):
        tag = r['Tag'].strip().lower()
        if mode == 'primary':
            key = (r['Date'].strip()[-4:], tag[2:5])
            if key not in winners or tag != winners[key][1] or r['REC'].strip() in incomplete_recs:
                continue
        n = int(r['nClicks'])
        start = int(Decimal(r['TsTo']) * NS)
        gaps = [int(Decimal(r[f'ICI{i}']) * NS) for i in range(1, min(n, 41))]
        clicks = [start]
        for gap in gaps:
            clicks.append(clicks[-1] + gap)
        if n < 1 or any(g < 0 for g in gaps):
            raise ValueError('invalid clicks')
        groups[r['REC'].strip()].append(dict(line=line, start=start, clicks=clicks,
            end=clicks[-1], role=line if mode == 'unique' else r['Whale'].strip(),
            bout=r['Bout'].strip(), gaps=gaps,
            valid=(mode != 'primary' or all(g > 0 for g in gaps))))
    result = {}
    for rows in groups.values():
        rows.sort(key=lambda x: (x['start'], x['line']))
        starts = Counter(r['start'] for r in rows)
        scope = 0
        for i, row in enumerate(rows):
            if mode == 'primary' and (i == 0 or row['bout'] != rows[i-1]['bout'] or not row['valid'] or not rows[i-1]['valid']):
                scope += 1
            row['scope'] = scope
        def overlaps_prior(i):
            r = rows[i]
            return any(p['end'] >= r['start'] for p in rows[:i])
        def conflict(i, cutoff=None):
            row = rows[i]
            own = [x for x in row['clicks'] if cutoff is None or x <= cutoff]
            for j, other in enumerate(rows):
                if i == j:
                    continue
                other_clicks = other['clicks'] if cutoff is None else [x for x in other['clicks'] if x <= cutoff]
                if any(abs(a-b) <= TOL for a in own for b in other_clicks):
                    return True
            return False
        for i in range(len(rows)-1):
            a, b = rows[i:i+2]
            if not (a['valid'] and b['valid'] and a['scope'] == b['scope'] and a['role'] != b['role'] and
                    starts[a['start']] == 1 and starts[b['start']] == 1 and
                    0 < b['start']-a['start'] <= 1_500_000_000 and len(a['clicks']) >= 2 and len(b['clicks']) >= 2):
                continue
            t = b['end']
            if overlaps_prior(i) or overlaps_prior(i+1):
                continue
            if any(j not in (i, i+1) and b['start'] < r['start'] <= t for j, r in enumerate(rows)):
                continue
            if conflict(i, t) or conflict(i+1, t):
                continue
            if len(a['gaps']) >= 4 and len(b['gaps']) >= 4 and all(abs(x-y) <= TOL for x,y in zip(a['gaps'][:4], b['gaps'][:4])):
                continue
            history = []
            for j, r in enumerate(rows[:i]):
                if not (r['scope'] == a['scope'] and r['valid'] and a['start']-30*NS <= r['start'] and r['end'] < a['start'] and starts[r['start']] == 1):
                    continue
                if overlaps_prior(j) or any(r['end'] >= q['start'] for q in rows[j+1:i]):
                    continue
                if conflict(j, a['start']):
                    continue
                history.append(j)
            roster = {a['role'], b['role']} | {rows[j]['role'] for j in history}
            if len(roster) < 3:
                continue
            hs = set(history)
            if not any(j+1 in hs and rows[j]['role'] != rows[j+1]['role'] and 0 < rows[j+1]['start']-rows[j]['start'] <= 1_500_000_000 for j in history):
                continue
            resolved = []
            for j in range(i+2, len(rows)):
                r = rows[j]
                if r['scope'] != a['scope']:
                    break
                if r['start'] <= t:
                    continue
                if r['start'] > t + 8*NS:
                    break
                if not r['valid'] or starts[r['start']] != 1 or overlaps_prior(j) or conflict(j):
                    break
                resolved.append(r['role'])
                if len(resolved) == 2:
                    break
            outsider = len(resolved) == 2 and any(role in roster - {a['role'], b['role']} for role in resolved)
            result[(a['line'], b['line'])] = (len(resolved), outsider)
    return result
