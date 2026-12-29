"""Independent, exact-arithmetic FL48 roster reconstruction. No import-time I/O."""
import bisect
import csv
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F

WINDOWS = {'sw106a': (9925, 30598), 'sw114b': (0, 23339),
           'sw119b': (0, 31572), 'sw061b': (0, 26738),
           'sw078a': (0, 35538), 'sw085a': (0, 34153),
           'sw090b': (0, 32423)}
BAD19 = set(map(int, '''106 110 156 161 166 169 175 176 182 269 293 396 465 550
552 555 558 644 779 781 859 860 883 892 896 1013 1038 1072 1194 1198 1206
1237 1238 1340 1347 1376 1379 1391 1432 1458 1473 1637 1644 1645 1650
1657 1695 1699 1753 1802 1843 1882 1883 2197 2238 2254 2420 2452 2459
2555 2571 2605 2708 2773 2774 2838 2860 3137 3165 3228 3313 3367 3368
3415 3462 3641'''.split()))
BAD01 = {52, 129, 3514}
EPS = F('0.001')
MIN_GAP = F('0.015')


def number(value):
    try:
        return F(str(value).strip())
    except (ValueError, ZeroDivisionError):
        return None


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    rec: str
    role: str
    bout: str
    onset: object
    marks: tuple
    gaps: tuple

    @property
    def group(self):
        return self.tag, self.rec, self.bout


def read_rows(path, s19):
    rows = {}
    with open(path, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        # Capture the physical start line, including when a record spans lines.
        reader.fieldnames
        while True:
            line = reader.line_num + 1
            try:
                raw = next(reader)
            except StopIteration:
                break
            rec = (raw.get('REC') or '').strip()
            tag = (raw.get('Tag') or '').strip() if s19 else rec[:6]
            onset = number(raw.get('TsTo'))
            count = number(raw.get('nClicks'))
            marks, gaps = [], []
            if onset is not None:
                marks.append(onset)
                if count is not None and count.denominator == 1 and count > 0:
                    for i in range(1, int(count)):
                        gap = number(raw.get('ICI' + str(i)))
                        if gap is None or gap <= 0:
                            break
                        gaps.append(gap)
                        marks.append(marks[-1] + gap)
            rows[line] = Row(line, tag, rec, (raw.get('Whale') or '').strip(),
                             (raw.get('Bout') or '').strip() if s19 else '',
                             onset, tuple(marks), tuple(gaps))
    return rows


def usable(r, s19=True):
    window = WINDOWS.get(r.tag)
    return bool(window and r.rec and r.role and (r.bout or not s19)
                and r.onset is not None and window[0] <= r.onset < window[1])


def tick(r):
    if len(r.gaps) < 8 or any(g < MIN_GAP for g in r.gaps[:8]):
        return None
    if max(r.gaps[:2]) > F('.230'):
        return None
    selected = r.gaps[:6]
    if max(r.gaps[:2]) >= F('.1'):
        index = 0 if r.gaps[0] >= r.gaps[1] else 1
        selected = r.gaps[index + 1:index + 7]
    ordered = sorted(selected)
    median = (ordered[2] + ordered[3]) / 2
    t = r.marks[8]
    if not F('.030') <= median <= F('.060') or t + 10 >= WINDOWS[r.tag][1]:
        return None
    return t


def select(a, group):
    t = tick(a)
    if t is None:
        return None
    others = [r for r in group if r.role != a.role and r.onset < t]
    if not others:
        return None
    recent = min(others, key=lambda r: (-r.onset, r.line))
    if t - recent.onset > 10 or recent.onset >= a.onset:
        return None
    previous = [r for r in group if r.role == recent.role and r.onset < recent.onset]
    if not previous:
        return None
    prior = min(previous, key=lambda r: (-r.onset, r.line))
    if recent.onset - prior.onset > 30:
        return None
    if any(a.onset <= m < t for r in group if r.role == recent.role for m in r.marks):
        return None
    targets = [r for r in group if r.role == recent.role and t <= r.onset <= t + 10]
    target = min(targets, key=lambda r: (r.onset, r.line)) if targets else None
    return prior, recent, target, t


def candidate_roster(groups):
    result = {}
    for key, group in groups.items():
        candidates = []
        for a in group:
            selection = select(a, group)
            if selection is not None:
                candidates.append((selection[3], a.line, a, selection))
        seen = set()
        for _, _, a, selection in sorted(candidates):
            prior, recent, target, t = selection
            identity = (key, recent.role, recent.onset)
            if identity not in seen:
                seen.add(identity)
                result[a.line] = (a, prior, recent, target, t)
    return result


def touches(group, bad, members, t):
    if any(r is not None and r.line in bad for r in members):
        return True
    return any(r.line in bad and (r.onset is not None and t - 40 <= r.onset <= t + 10
                                  or any(t - 40 <= m <= t + 10 for m in r.marks))
               for r in group)


def relative_marks(group, a, t):
    return tuple(sorted({m - t for r in group if r.role == a.role
                         for m in r.marks if 0 <= m - t <= 8}))


def strict(members):
    a, *bs = members
    return (all(g >= MIN_GAP for r in members for g in r.gaps)
            and not any(abs(am - bm) <= EPS for am in a.marks
                        for b in bs for bm in b.marks))


def links(rows19, rows01):
    """Unique mutual tolerance links; no analysis eligibility screening here."""
    buckets = defaultdict(list)
    for r in rows01.values():
        if r.onset is not None and len(r.gaps) >= 2:
            buckets[r.tag].append((r.onset, r.line))
    for values in buckets.values():
        values.sort()
    forward, reverse = defaultdict(list), defaultdict(list)
    for a in rows19.values():
        if a.onset is None or len(a.gaps) < 2:
            continue
        values = buckets[a.tag]
        lo = bisect.bisect_left(values, (a.onset - EPS, -1))
        hi = bisect.bisect_right(values, (a.onset + EPS, float('inf')))
        for _, line in values[lo:hi]:
            b = rows01[line]
            if all(abs(x - y) <= EPS for x, y in zip(a.gaps[:2], b.gaps[:2])):
                forward[a.line].append(line)
                reverse[line].append(a.line)
    return {a: bs[0] for a, bs in forward.items()
            if len(bs) == 1 and len(reverse[bs[0]]) == 1}


def roster(retag_file, dialogue_file):
    rows19 = read_rows(retag_file, True)
    rows01 = read_rows(dialogue_file, False)
    rows19 = {i:r for i,r in rows19.items() if usable(r)}
    rows01 = {i:r for i,r in rows01.items() if usable(r, False)}
    link = links(rows19, rows01)
    back = {b: a for a, b in link.items()}
    groups19, raw19 = defaultdict(list), defaultdict(list)
    groups01, recs01 = defaultdict(list), defaultdict(list)
    for r in rows19.values():
        raw19[r.group].append(r)
        if usable(r):
            groups19[r.group].append(r)
    for r in rows01.values():
        recs01[r.rec].append(r)
        if r.line in back and usable(r, False):
            original = rows19[back[r.line]]
            if usable(original):
                groups01[(original.group, r.rec)].append(r)
    candidates19 = candidate_roster(groups19)
    allrows, matched = {}, {}
    for line, (a, prior, recent, target, t) in candidates19.items():
        members = (a, prior, recent, target)
        allrows[line] = (prior.line, recent.line, target.line if target else None,
                         relative_marks(groups19[a.group], a, t),
                         target.onset - t if target else None)
        if touches(raw19[a.group], BAD19, members, t):
            continue
        if target is None or any(r.line not in link for r in members):
            continue
        aline = link[a.line]
        aa = rows01[aline]
        selection = select(aa, groups01[(a.group, aa.rec)])
        if not selection:
            continue
        pp, rr, tt, tick01 = selection
        if tt is None or (pp.line, rr.line, tt.line) != tuple(link[r.line] for r in members[1:]):
            continue
        fullrec = recs01[aa.rec]
        if any(r.line not in back and r.onset is not None and t - 40 <= r.onset <= t + 10
               for r in fullrec):
            continue
        members01 = (aa, pp, rr, tt)
        if touches(fullrec, BAD01, members01, t):
            continue
        group01 = groups01[(a.group, aa.rec)]
        matched[line] = (aa.line, pp.line, rr.line, tt.line,
                         relative_marks(group01, aa, tick01), tt.onset - tick01,
                         strict(members) and strict(members01))
    return allrows, matched
