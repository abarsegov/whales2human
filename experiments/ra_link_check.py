"""Independent RA-04 aggregate linkage replay; inputs and individual links stay private."""
import bisect
import csv
import importlib.util
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

NS = 1_000_000_000
TOL = 2_000_000
HERE = Path(__file__).resolve().parent


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_rows(path):
    result = {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(r['nClicks'])
            onset = int(Decimal(r['TsTo']) * NS)
            times = [onset]
            for i in range(1, min(n, 41)):
                times.append(times[-1] + int(Decimal(r[f'ICI{i}']) * NS))
            result[line] = {'line': line, 'tag': r.get('Tag', r['REC']).strip().lower()[:6],
                'rec': r['REC'].strip(), 'role': r['Whale'].strip(),
                'onset': onset, 'n': n, 'times': times}
    return result


def match(left, right, strict):
    bytag = defaultdict(list)
    for r in right.values():
        bytag[r['tag']].append((r['onset'], r['line']))
    for rows in bytag.values():
        rows.sort()
    edges = defaultdict(list)
    reverse = defaultdict(list)
    for a in left.values():
        indexed = bytag[a['tag']]
        lo = bisect.bisect_left(indexed, (a['onset'] - TOL, -1))
        hi = bisect.bisect_right(indexed, (a['onset'] + TOL, float('inf')))
        for _, bline in indexed[lo:hi]:
            b = right[bline]
            if strict and (a['n'] != b['n'] or len(a['times']) != a['n'] or
                    len(b['times']) != b['n'] or
                    any(abs(x-y) > TOL for x, y in zip(a['times'], b['times']))):
                continue
            edges[a['line']].append(bline)
            reverse[bline].append(a['line'])
    return {a: candidates[0] for a, candidates in edges.items()
            if len(candidates) == 1 and len(reverse[candidates[0]]) == 1}


def resolved_windows(rows, decisions):
    groups = defaultdict(list)
    for row in rows.values():
        groups[row['rec']].append(row)
    next_two = {}
    for group in groups.values():
        group.sort(key=lambda r: (r['onset'], r['line']))
        for i in range(len(group)-2):
            next_two[group[i]['line']] = (group[i+1]['line'], group[i+2]['line'])
    windows = set()
    for (a, b), (count, _) in decisions.items():
        if count == 2 and b in next_two:
            windows.add((a, b, *next_two[b]))
    return windows


def same_partition(a, b):
    return all((a[i] == a[j]) == (b[i] == b[j])
               for i in range(4) for j in range(i))


def main(s01path, s19path):
    s19ref = load_module('ra_reference', HERE / 'ra_reference.py')
    s01refpath = HERE / 'ro_reference.py'
    if not s01refpath.exists():
        s01refpath = HERE.parent / 'roster-coverage' / 'ro_reference.py'
    s01ref = load_module('ro_reference', s01refpath)
    s01, s19 = read_rows(s01path), read_rows(s19path)
    decisions = s19ref.audit(s19path, 'primary')
    old = s01ref.audit(s01path, unique=False)
    prim = resolved_windows(s19, decisions)
    a_num = resolved_windows(s01, old)
    a_uni = resolved_windows(s01, s01ref.audit(s01path, unique=True))
    b_num = resolved_windows(s19, s19ref.audit(s19path, 'numeric'))
    b_uni = resolved_windows(s19, s19ref.audit(s19path, 'unique'))
    for label, strict in [('strict', True), ('onset', False)]:
        links = match(s19, s01, strict)
        changed = sum(s19[k]['rec'] != s01[v]['rec'] for k, v in links.items())
        anchors = all_four = partitions = issued = changed_windows = 0
        for window in prim:
            if all(k in links for k in window[:2]):
                anchors += 1
            if not all(k in links for k in window):
                continue
            all_four += 1
            mapped = tuple(links[k] for k in window)
            partitions += same_partition([s19[k]['role'] for k in window],
                                         [s01[k]['role'] for k in mapped])
            issued += mapped in a_num
            changed_windows += any(s19[k]['rec'] != s01[v]['rec'] for k,v in zip(window, mapped))
        def duplicates(source, target):
            return sum(all(k in links for k in window) and
                       tuple(links[k] for k in window) in target for window in source)
        reissued = sum((links.get(a), links.get(b)) in old for a, b in decisions)
        print(f'{label} matched_rows={len(links)} changed_rec_rows={changed} '
              f'primary_issued={len(decisions)} reissued={reissued}')
        print(f'  primary_resolved={len(prim)} matched_anchors={anchors} all_four={all_four} '
              f'equal_role_partitions={partitions} identical_s01_windows={issued} '
              f'changed_rec_four_row_windows={changed_windows}')
        print(f'  numeric_s01={len(a_num)} numeric_s19={len(b_num)} duplicate_windows={duplicates(b_num,a_num)}')
        print(f'  unique_s01={len(a_uni)} unique_s19={len(b_uni)} duplicate_windows={duplicates(b_uni,a_uni)}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: python -I -B ra_link_check.py S01.csv S19A.csv')
    main(sys.argv[1], sys.argv[2])
