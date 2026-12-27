import csv, sys, hashlib
from collections import defaultdict, Counter
from decimal import Decimal
from itertools import combinations

D = Decimal
SPAN = D('0.4')

def peak(diffs):
    if not diffs:
        return (0, [])
    diffs.sort(key=lambda x: x[0])
    best_i = best_j = j = 0
    for i, item in enumerate(diffs):
        if j < i:
            j = i
        while j < len(diffs) and diffs[j][0] - item[0] <= SPAN:
            j += 1
        if j - i > best_j - best_i:
            best_i, best_j = i, j
    return best_j - best_i, diffs[best_i:best_j]

def main(path):
    groups = defaultdict(lambda: defaultdict(list))
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            tag = row['Tag']
            t = D(row['TsTo'])
            groups[tag[:-1]][tag].append((t, reader.line_num))
    folds = []
    for group in groups.values():
        for a, b in combinations(sorted(group), 2):
            aa, bb = group[a], group[b]
            for held in (0, 1):
                train = [(t, n) for t, n in aa if int(t // D(300)) % 2 != held]
                test = [(t, n) for t, n in aa if int(t // D(300)) % 2 == held]
                diffs = [(tb-ta, na, nb) for ta, na in train for tb, nb in bb]
                count, win = peak(diffs)
                if not count:
                    continue
                offset = (win[(count-1)//2][0] + win[count//2][0]) / 2
                outside = [v for v in diffs if abs(v[0] - offset) > 1]
                other, _ = peak(outside)
                if len({v[1] for v in win}) >= 6 and len({v[2] for v in win}) >= 6 and count >= 2 * other:
                    folds.append((test, bb, offset))
    print('calibrated_folds', len(folds))
    for label, width, shift in [('main', D('.2'), D(0)), ('width100ms', D('.1'), D(0)), ('width400ms', D('.4'), D(0)), ('shift-30s', D('.2'), D(-30)), ('shift+30s', D('.2'), D(30))]:
        edges = []
        for aa, bb, offset in folds:
            for ta, na in aa:
                for tb, nb in bb:
                    if abs(tb-ta-offset-shift) <= width:
                        edges.append(tuple(sorted((na, nb))))
        degree = Counter(n for edge in edges for n in edge)
        isolated = sorted(e for e in edges if degree[e[0]] == degree[e[1]] == 1)
        payload = ''.join(f'{a},{b}\n' for a,b in isolated).encode('ascii')
        print(label, len(isolated), hashlib.sha256(payload).hexdigest())

if __name__ == '__main__':
    main(sys.argv[1])
