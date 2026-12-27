"""Independent exact arithmetic audit of the fixed complete-gap quartet design."""
import csv
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

TAGS = ('106a', '114a', '119a', '061b', '078a', '085a', '090a',
        '091a', '097a', '100a', '103a', '115b', '133a', '134a')


def blocks(path):
    by_tag = {tag: [] for tag in TAGS}
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            tag = row['Tag'].removeprefix('sw')
            if tag not in by_tag:
                continue
            try:
                t = Fraction(row['TsTo'])
            except (ValueError, ZeroDivisionError):
                raise ValueError('Unparseable time; cannot establish block order')
            by_tag[tag].append((t, row['REC'], row['Focal']))
    result = []
    for tag, rows in by_tag.items():
        rows.sort(key=lambda r: r[0])
        multiplicity = Counter(r[0] for r in rows)
        current = []
        previous = None
        for t, rec, label in rows:
            if multiplicity[t] != 1 or label not in ('0.0', '1.0'):
                if current:
                    result.append((tag, current))
                    current = []
                previous = None
                continue
            if previous is not None and (rec != previous[1] or t - previous[0] > 10):
                result.append((tag, current))
                current = []
            current.append((t, int(float(label))))
            previous = (t, rec)
        if current:
            result.append((tag, current))
    return result


def check(path):
    source = blocks(path)
    out = {}
    for mask in ('switch', 'repeat', 'mixed'):
        for omit in (('',) + TAGS if mask != 'mixed' else ('',)):
            classes = [[], []]
            for number, (tag, block) in enumerate(source, 1):
                if tag == omit:
                    continue
                hide_change = mask == 'switch' or (mask == 'mixed' and number % 2 == 1)
                retained = [0]
                for i in range(1, len(block) - 1):
                    change = block[i][1] != block[i - 1][1]
                    if change != hide_change:
                        retained.append(i)
                if len(block) > 1:
                    retained.append(len(block) - 1)
                for a, b in zip(retained, retained[1:]):
                    endpoint = int(block[a][1] == block[b][1])
                    actual = sum(block[j - 1][1] == block[j][1] for j in range(a + 1, b + 1))
                    classes[endpoint].append((block[b][0] - block[a][0], TAGS.index(tag), block[a][0], actual - endpoint))
            independent = quartet = count = groups = 0
            total = maximum = Fraction(0)
            for items in classes:
                items.sort(key=lambda x: (-x[0], x[1], x[2]))
                for i in range(0, len(items), 4):
                    group = items[i:i + 4]
                    values = [item[3] for item in group] + [0] * (4 - len(group))
                    mean = Fraction(sum(4 * x for x in values), 4)
                    variance = sum((4 * x - mean) ** 2 for x in values) / 4
                    assert variance.denominator == 1
                    quartet += int(variance)
                    independent += 3 * sum(x * x for x in values)
                    total += sum((x[0] for x in group), Fraction(0))
                    maximum += max(x[0] for x in group)
                    count += len(group)
                    groups += 1
            out[(mask, omit)] = (independent, quartet, total, maximum, count, groups)
    return out


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python gqa_check.py PATH_TO_S19A_CSV')
    bs = blocks(sys.argv[1])
    marks = sum(len(b) for _, b in bs)
    edges = sum(max(0, len(b) - 1) for _, b in bs)
    equal = sum(sum(a[1] == b[1] for a, b in zip(block, block[1:])) for _, block in bs)
    print('frame marks blocks edges equal:', marks, len(bs), edges, equal)
    for key, value in check(sys.argv[1]).items():
        print(*key, *value)


if __name__ == '__main__':
    main()
