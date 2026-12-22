import csv
from collections import defaultdict, Counter
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
from statistics import mean, median

DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATE = 'sw091a sw097a sw100b sw103a sw115b sw133a sw134a'.split()
NS = 10**9

def ns(s):
    return int((Decimal(s) * NS).to_integral_value(rounding=ROUND_HALF_EVEN))

def load(path):
    streams = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if row['Tag'] not in DEV + LATE:
                continue
            try:
                t = ns(row['TsTo'])
                role = int(Decimal(row['Whale']))
                n = int(Decimal(row['nClicks']))
            except (ValueError, ArithmeticError):
                continue
            # A complete coda needs every one of its first n-1 gaps.
            # A later column cannot stand in for a missing interval.
            gaps = [ns(row.get(f'ICI{i}') or '0') for i in range(1, n)]
            end = t + sum(gaps) if n >= 1 and all(v > 0 for v in gaps) else None
            streams[row['Tag'], row['REC']].append(dict(t=t, role=role, focal=row['Focal'], end=end, line=line, date=row['Tag'], tag=row['Tag'], rec=row['REC']))
    return streams

def clip(x):
    return min(8000, max(100, x / 1e6))

def issues(streams):
    out = []
    for rows in streams.values():
        rows.sort(key=lambda r: (r['t'], r['line']))
        counts = Counter(r['t'] for r in rows)
        for i in range(1, len(rows)):
            x, y = rows[i-1:i+1]
            if y['t'] - x['t'] > 1500000000 or counts[x['t']] != 1 or counts[y['t']] != 1:
                continue
            bs = [r for r in (x, y) if r['role'] == 1 and r['focal'] == '1.0']
            aa = [r for r in (x, y) if r['role'] != 1 and r['focal'] == '0.0']
            if len(bs) != 1 or len(aa) != 1:
                continue
            a, b = aa[0], bs[0]
            prev = []
            for r in (a, b):
                p = next((q for q in reversed(rows[:i+1]) if q['t'] < r['t'] and q['role'] == r['role']), None)
                if p is None or p['focal'] != r['focal'] or counts[p['t']] != 1 or r['t'] - p['t'] > 12*NS or p['end'] is None or p['end'] >= r['t']:
                    break
                prev.append(p)
            if len(prev) != 2:
                continue
            pa, pb = prev
            t = y['t']
            ap, bp = a['t'] - pa['t'], b['t'] - pb['t']
            f, g = clip(a['t'] + ap - t), clip(b['t'] + bp - t)
            future = next((r for r in rows[i+1:] if r['t'] > t and r['role'] == 1 and r['focal'] == '1.0'), None)
            target = min(8000, (future['t'] - t) / 1e6) if future else 8000
            out.append(dict(tag=y['tag'], rec=y['rec'], date=y['date'], line=y['line'], sep=a['t']-b['t'], ap=ap, bp=bp, f=f, g=g, target=target, update=g-max(g-f, 0)/2))
    return out

def main():
    import sys
    if len(sys.argv) != 2:
        raise SystemExit('usage: wearer_check.py PATH_TO_roles.csv')
    data = issues(load(Path(sys.argv[1])))
    donors = [q for q in data if q['tag'] in DEV]
    for q in data:
        near = sorted((d for d in donors if d['date'] != q['date']), key=lambda d: (abs(d['sep']-q['sep'])+abs(d['bp']-q['bp']), d['tag'], d['rec'], d['line']))[:25]
        if len(near) != 25:
            raise ValueError('fewer than 25 eligible donors')
        # A projection relative to second current onset: min(A-B, 0).
        rival_f = clip(min(q['sep'], 0) + median(d['ap'] for d in near))
        q['rival'] = q['g'] - max(q['g']-rival_f, 0)/2
    for name, tags in [('DEV', DEV), ('LATE', LATE)]:
        panel = [q for q in data if q['tag'] in tags]
        dates = sorted({q['date'] for q in panel})
        maes = []
        for field in ('g', 'update', 'rival'):
            maes.append(mean(mean(abs(q[field]-q['target']) for q in panel if q['date'] == date) for date in dates))
        print(name, 'issues', len(panel), 'dates', len(dates), 'moved', sum(q['update'] != q['g'] for q in panel), 'moved_dates', len({q['date'] for q in panel if q['update'] != q['g']}))
        print('base/update/rival equal-date MAE ms:', *(f'{x:.6f}' for x in maes))
        print('savings vs base/rival ms:', f'{maes[0]-maes[1]:.6f}', f'{maes[2]-maes[1]:.6f}')

if __name__ == '__main__':
    main()
