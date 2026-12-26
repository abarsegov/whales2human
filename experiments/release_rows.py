"""RB-01. Independent timing inventory for the active-screened donor schedule in T-3315."""
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction as F
from hashlib import sha256
from math import isfinite
from pathlib import Path
import runpy
import sys


@dataclass(frozen=True)
class Event:
    line: int
    bout: str
    start: F
    end: F | None
    focal: bool
    # A only. Do not export a B form or evaluate a B-form prediction.
    count: int
    maxgap: F | None


@dataclass(frozen=True)
class Issue:
    t: F
    cue: Event
    target: F | None
    finish: F | None


def rational(x):
    try:
        return F(x)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return None


def verify(p, key, text=False):
    data = p.read_bytes()
    if text:
        data = data.replace(b'\r\n', b'\n')
    assert sha256(data).hexdigest() == key, p
    return p


def mayfiles(exp, name, key):
    lines = verify(exp / name, key, True).read_text(encoding='utf-8').splitlines()
    return {path[4:]: digest for line in lines if ' S04/' in line
            for digest, path in [line.split()] if path.endswith('.xls')}


def inputs(exp, older, may, summed=False):
    series = defaultdict(list)
    verify(older, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    with older.open(encoding='utf-8-sig', newline='') as f:
        raw = list(csv.DictReader(f))
    counts = defaultdict(Counter)
    for row in raw:
        tag = row['Tag']
        d = date(int(row['Date'][-4:]), 1, 1) + timedelta(days=int(tag[2:5])-1)
        row['day'] = str(d)
        if tag not in {'sw106a', 'sw133b'}:
            counts[str(d)][tag] += 1
    keep = {day: min(c, key=lambda t: (-c[t], t)) for day, c in counts.items()}
    n = 0
    for i, row in enumerate(raw):
        day, tag = row['day'], row['Tag']
        if keep.get(day) != tag:
            continue
        n += 1
        start, length, role = [rational(row[k]) for k in ('TsTo', 'Duration', 'Focal')]
        if start is None or role not in (0, 1):
            continue
        gaps, count = [], 0
        if not role or summed:
            count = int(row['nClicks'])
            if 2 <= count <= 41:
                gaps = [rational(row[f'ICI{j}']) for j in range(1, count)]
            if not gaps or not all(g and g > 0 for g in gaps):
                gaps = []
        if summed and (gaps or not role or summed != 'printed'):
            length = sum(gaps)
        end = start + length if length and length > 0 else None
        if role and summed == 'onset' and end is None:
            end = start
        series['S19A', day, tag, row['REC']].append(
            Event(i, row['Bout'], start, end, bool(role), count if not role else 0,
                  max(gaps) if gaps and not role else None))
    assert (len(raw), n) == (3933, 3043)

    full = mayfiles(exp, 'join-opening-match.sha256',
                    'a3c9e34a1534e9b3d8a006b299b2efbd8fab8668a9368a34766619b46b19c68c')
    primary = mayfiles(exp, 'inputs.sha256',
                       '6669ad80142cec467dc2a51f1e66f4121cc177c2f696edfbd5130e50f9fabbbb')
    assert len(full) == 30 and len(primary) == 27 and primary.items() <= full.items()
    reader = verify(exp / 's04_biff.py',
                    '0ed9c3354d0ddb6d7359bc5d4e776a798de44ea8281caf084a098401e3d459b0', True)
    read = runpy.run_path(str(reader))['read_first_sheet']
    seen = usable = books = 0
    for name in sorted(full):
        cells = read(verify(may / name, full[name]))
        last = max(i for i, j in cells)
        seen += last
        if name not in primary or any(cells.get((r, 1)) not in (0, 1) for r in range(1, last+1)):
            continue
        books += 1
        usable += last
        day = {'sw140a': '2018-05-20', 'sw140b': '2018-05-20', 'sw143a': '2018-05-23'}[name.split('_')[0]]
        for i in range(1, last+1):
            stamps = sorted(F(x) for (r, j), x in cells.items()
                            if r == i and j >= 4 and isinstance(x, (float, int)) and isfinite(x))
            if not stamps:
                continue
            role = bool(cells[i, 1])
            end = stamps[-1] if stamps[-1] > stamps[0] else None
            gaps = [] if role else [s - t for t, s in zip(stamps, stamps[1:])]
            biggest = max(gaps) if gaps and min(gaps) > 0 else None
            series['S04', day, name, name].append(
                Event(i, '', stamps[0], end, role, 0 if role else len(stamps), biggest))
    assert (seen, usable, books) == (847, 515, 19)
    return series


def candidates(rows):
    earlier = defaultdict(list)
    answers = defaultdict(list)
    cues = []
    for row in rows:
        if row.focal:
            answers[row.start].append(row.end)
        elif row.count >= 3 and row.end is not None:
            earlier[row.bout, row.count].append(row.end)
            cues.append(row)
    starts = sorted(answers)
    for a in sorted(cues, key=lambda r: (r.end, r.line)):
        if min(earlier[a.bout, a.count]) >= a.start:
            continue
        t = a.end + 1
        j = bisect_right(starts, t)
        if any(end is not None and end >= t for s in starts[:j] for end in answers[s]):
            continue
        target = starts[j] if j < len(starts) and starts[j] <= t + 10 else None
        if target is not None:
            assert None not in answers[target], 'unresolved target endpoint'
        yield Issue(t, a, target, None if target is None else max(answers[target]))


def data(args, summed=False):
    records = inputs(*map(Path, args), summed=summed)
    return {k: list(candidates(series)) for k, series in records.items()
            if not (summed == 'drop' and any(r.focal and r.end is None for r in series))}


def online(stream, hold):
    now = None
    issued, used = 0, set()
    for x in stream:
        if now is not None and x.t < now:
            continue
        issued += 1
        if x.target is not None:
            assert x.target not in used
            used.add(x.target)
        now = x.t + 10 if hold is None or x.finish is None else x.finish + hold
    return issued, len(used)


def total(groups, hold):
    return tuple(map(sum, zip(*(online(g, hold) for g in groups.values()))))


def block(k):
    return '2015-03-31' if k[1] == '2015-04-01' else k[1]


if __name__ == '__main__':
    groups = data(sys.argv[1:])
    print('stream groups, days, blocks', len(groups), len({k[1] for k in groups}), len({block(k) for k in groups}))
    for arc in ('S19A', 'S04', 'both'):
        g = {k: v for k, v in groups.items() if arc == 'both' or k[0] == arc}
        distinct = sum(len({x.target for x in v if x.target is not None}) for v in g.values())
        print(arc, 'eligible', sum(map(len, g.values())), 'distinct', distinct,
              'fixed, end, end+1 (issues, answers)', total(g, None), total(g, 0), total(g, 1))
    assert distinct == 660 and total(groups, None) == (634, 342)
    assert total(groups, 0) == (974, 642) and total(groups, 1)[1] == 533
