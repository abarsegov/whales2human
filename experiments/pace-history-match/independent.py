import csv
import math
from collections import defaultdict


def verify(path):
    with open(path, newline='', encoding='utf-8') as f:
        records = list(csv.DictReader(f))
    rows = defaultdict(list)
    for r in records:
        r['row'], r['j'], r['d'] = int(r['row']), int(r['j']), int(r['d'])
        r['left'], r['right'] = float(r['left']), float(r['right'])
        r['B'] = float(r['B'])
        r['A'] = float(r['A']) if r['A'] else None
        r['C'] = float(r['C']) if r['C'] else None
        rows[r['row']].append(r)

    matches, means = {}, {}
    for mode in ('primary', 'level', 'before'):
        chosen, differences = {}, defaultdict(list)
        for row, items in rows.items():
            actuals = [r for r in items if r['j'] == 0 and r['xflag'] == 'ok'
                       and (mode == 'before' or r['yflag'] == 'ok')]
            row_matches, row_diffs = {}, {}
            for a in actuals:
                candidates = []
                for c in items:
                    if c['j'] == 0 or c['clean'] != '1' or c['xflag'] != 'ok':
                        continue
                    if mode != 'before' and c['yflag'] != 'ok':
                        continue
                    db = c['B'] - a['B']
                    if abs(db) > .05:
                        continue
                    dx = (c['B'] - c['A']) - (a['B'] - a['A'])
                    if mode != 'level' and abs(dx) > .05:
                        continue
                    score = db * db + (dx * dx if mode != 'level' else 0)
                    candidates.append((score, c['j'], c['d'], c))
                candidates.sort(key=lambda t: t[:3])
                selected, used = [], set()
                for _, j, d, c in candidates:
                    if j in used or any(c['left'] < s['right'] and s['left'] < c['right'] for s in selected):
                        continue
                    selected.append(c)
                    used.add(j)
                    if len(selected) == 3:
                        break
                if len(selected) == 3:
                    key = (row, a['d'])
                    row_matches[key] = tuple((c['j'], c['d']) for c in selected)
                    if a['yflag'] == 'ok' and all(c['yflag'] == 'ok' for c in selected):
                        row_diffs[key] = (a['C'] - a['B']) - sum(c['C'] - c['B'] for c in selected) / 3
            if mode != 'before' and len(row_matches) != len(actuals):
                continue
            chosen.update(row_matches)
            if row_diffs:
                differences[row].extend(row_diffs.values())
        matches[mode] = chosen
        means[mode] = (sum(sum(v) / len(v) for v in differences.values()) / len(differences)
                       if differences else None)
    return matches, means


if __name__ == '__main__':
    import os
    import tempfile
    fields = 'e row rec site j d left right clean A B C xflag yflag'.split()
    data = [
        ['e', 1, 'r', 's', 0, 1, 0, 1, 1, 0, 0, 1, 'ok', 'ok'],
        ['e', 1, 'r', 's', 1, 1, 2, 4, 1, 0, 0, 0, 'ok', 'ok'],
        ['e', 1, 'r', 's', 2, 1, 3, 5, 1, 0, .001, 0, 'ok', 'ok'],
        ['e', 1, 'r', 's', 3, 1, 5, 6, 1, 0, .002, 0, 'ok', 'ok'],
        ['e', 1, 'r', 's', 4, 1, 6, 7, 1, 0, .003, 0, 'ok', 'ok'],
        ['e', 1, 'r', 's', 5, 1, 8, 9, 1, 0, .2, 0, 'ok', 'ok'],
    ]
    fd, path = tempfile.mkstemp(suffix='.csv')
    try:
        with os.fdopen(fd, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(fields); w.writerows(data)
        m, v = verify(path)
        assert m['primary'][(1, 1)] == ((1, 1), (3, 1), (4, 1))
        assert math.isclose(v['primary'], 1 + (.002 + .003) / 3)
        data[1][-1] = 'bad'
        data[1][-3] = ''
        with open(path, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(fields); w.writerows(data)
        m2, v2 = verify(path)
        assert m2['before'] == m['before'] and v2['before'] is None
        assert m2['primary'][(1, 1)] == ((2, 1), (3, 1), (4, 1))
        print('synthetic matching checks passed')
    finally:
        os.unlink(path)
