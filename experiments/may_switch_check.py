from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import hashlib
import math
import re
import xlrd


def verify(folder, manifests, allow_equal=False):
    folder, manifests = Path(folder), Path(manifests)
    expected = []
    for line in (manifests / 'inputs.sha256').read_text().splitlines():
        h, name = line.split(maxsplit=1)
        if name.startswith('S04/') and name.lower().endswith('.xls'):
            expected.append((h, Path(name).name, True))
    for line in (manifests / 'sensor-shape.sha256').read_text().splitlines():
        h, name = line.split(maxsplit=1)
        if re.fullmatch(r'sw140b_Coda_(19|21|26)\.xls', name, re.I):
            expected.append((h, name, False))
    if sum(x[2] for x in expected) != 27 or sum(not x[2] for x in expected) != 3:
        raise ValueError('unexpected manifest inventory')
    sheets = []
    for sha, name, scored in expected:
        path = folder / name
        if not path.exists():
            path = folder / 'S04' / name
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError('input digest mismatch')
        tab = xlrd.open_workbook(file_contents=raw).sheet_by_index(0)
        rows, placeable, roles = [], True, True
        for i in range(1, tab.nrows):
            cells = tab.row_values(i)
            focal = cells[1]
            if focal not in (0, 1) or focal == '':
                roles = False
            vals = []
            try:
                for v in cells[4:]:
                    if v != '':
                        x = float(v)
                        if not math.isfinite(x): raise ValueError()
                        vals.append(round(x * 1000000))
            except (ValueError, TypeError, OverflowError):
                placeable = False
                continue
            if not vals:
                placeable = False
                continue
            vals.sort()
            gaps = tuple(b-a for a,b in zip(vals, vals[1:]))
            valid = (cells[0] == len(vals) and 2 <= len(vals) <= 41 and
                     all(15000 <= x <= 600000 for x in gaps))
            rows.append(dict(row=i+1, role=focal, times=vals, gaps=gaps,
                             start=vals[0], end=vals[-1], count=len(vals),
                             valid=valid, disputed=False))
        rows.sort(key=lambda a: (a['start'], a['row']))
        tag = name.split('_')[0].lower()
        sheets.append(dict(stem=Path(name).stem, tag=tag, date=tag[2:5],
                           rows=rows, usable=placeable and roles, scored=scored))

    def same(a, b):
        return len(a['gaps']) == len(b['gaps']) and all(abs(x-y) <= 2000 for x,y in zip(a['gaps'], b['gaps']))
    for s in sheets:
        for a in s['rows']:
            if a['role'] != 1: continue
            a['disputed'] = any(b['role'] == 1 and same(a,b)
                for other in sheets if other['date'] == s['date'] and other['tag'] != s['tag']
                for b in other['rows'])

    def good(a):
        return a['valid'] and not a['disputed']
    def conflict(a, b):
        shared = any(abs(x-y) <= 2000 for x in a['times'] for y in b['times'])
        return shared or (abs(a['start']-b['start']) <= 2000000 and same(a,b))
    def distribution(items):
        counts = Counter(items)
        return {k:F(v,len(items)) for k,v in counts.items()}
    def score(p, x):
        return 1 - 2*p.get(x, F(0)) + sum(v*v for v in p.values())
    def mix(p, q, x):
        return {k: x*p.get(k,F(0))+(1-x)*q.get(k,F(0)) for k in p.keys() | q.keys()}
    issued, ceiling = {}, set()
    for s in sheets:
        if not s['scored'] or not s['usable']: continue
        rows = s['rows']
        for i in range(1, len(rows)):
            u, v = rows[i-1:i+1]
            if u['role'] != 1 or v['role'] != 0: continue
            before = rows[:i-1]
            qs = [r for r in before if r['role'] == 1]
            ws = [r for r in before if r['role'] == 0]
            if not qs or not ws: continue
            q, w = qs[-1], ws[-1]
            # Predecessors must start strictly before U, not just sort before it.
            qs = [r for r in before if r['role'] == 1 and r['start'] < u['start']]
            ws = [r for r in before if r['role'] == 0 and r['start'] < u['start']]
            if not qs or not ws: continue
            q, w = qs[-1], ws[-1]
            if not allow_equal and w['count'] == v['count']: continue
            primary = not ({w['count'],v['count']} & {q['count'],u['count']})
            key = (s['stem'], v['row'])
            if primary and any(r['role'] == 1 for r in rows[i+1:]): ceiling.add(key)
            if not all(good(r) for r in (q,w,u,v)): continue
            if not (u['end'] < v['start'] and v['start']-u['start'] <= 10000000 and
                    q['end'] < u['start'] and u['start']-q['start'] <= 15000000 and
                    w['end'] < v['start'] and v['start']-w['start'] <= 15000000): continue
            t = v['end'] + 600000
            if any(r is not v and r['start'] < t and r['end'] >= v['start'] for r in rows): continue
            if any(conflict(a,b) for a in (q,w,u,v) for b in rows
                   if b is not a and b['start'] < t): continue
            targets = [r for r in rows if r['role'] == 1 and t <= r['start'] <= t+10000000]
            target = targets[0] if targets else None
            if target is None:
                status = 'unlisted-covered' if any(r['start'] >= t+10000000 for r in rows) else 'unlisted-short'
                losses = ()
            elif not good(target) or any(conflict(target,r) for r in rows if r is not target):
                status, losses = 'invalid', ()
            else:
                hist = [r['count'] for r in rows if good(r) and r['end'] < v['start']]
                f = distribution(hist)
                m = {u['count']:F(2,3)}
                m[q['count']] = m.get(q['count'],F(0))+F(1,3)
                h = mix(f,m,F(1,2))
                one_w, one_v = {w['count']:F(1)}, {v['count']:F(1)}
                wprob, vprob = mix(h,one_w,F(9,10)), mix(h,one_v,F(9,10))
                split = mix(wprob,vprob,F(1,2))
                losses = tuple(score(p,target['count']) for p in (h,wprob,vprob,split))
                status = 'scored'
            issued[key] = (q['row'],w['row'],u['row'],target['row'] if target else 0,primary,status,losses)
    return issued, ceiling
