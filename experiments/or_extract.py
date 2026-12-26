"""Independent, annotation-only S19A opener window extraction.

Times are in seconds. The caller must verify the CSV schema and output against
the pinned reference before using these exploratory windows.
"""
import csv
import datetime as dt
import math
import re
from collections import Counter, defaultdict

TYPES = ('1+1+3', '5R1', '4R2', '10i', '5R2', '6i', '5R3', '8R',
         '3D', '9i', '7D2', '7i', '10R', '2+3', '6R', '9R', '4R1',
         '7D1', '8D', '7C', '1+31', '3R', '4D')
DATES = set('2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 2016-05-12 2016-05-13'.split())


def _number(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (ValueError, TypeError):
        return None


def _date(value, tag):
    # Tag is expected to contain the deployment ordinal day (swDDD...).
    m = re.search(r'(?i)sw(\d{3})', tag)
    year = re.search(r'(\d{4})\s*$', value)
    if not m or not year:
        return None
    try:
        day = int(m.group(1))
        d = dt.date(int(year.group(1)), 1, 1) + dt.timedelta(days=day - 1)
        if day < 1 or d.year != int(year.group(1)):
            return None
        # Numeric date, if supplied, must agree with tag-derived date.
        numeric = re.fullmatch(r'\s*(\d{1,2})-(\d{1,2})-(\d{4})\s*', value)
        if numeric and dt.date(int(numeric[3]), int(numeric[2]), int(numeric[1])) != d:
            return None
        return d.isoformat()
    except ValueError:
        return None


def _columns(fieldnames):
    normalized = {re.sub(r'[^a-z0-9]', '', s.lower()): s for s in fieldnames}
    def choose(*names):
        for name in names:
            if name in normalized:
                return normalized[name]
        raise ValueError('missing required CSV column: ' + '/'.join(names))
    cols = {k: choose(*v) for k, v in {
        'date': ('date',), 'tag': ('tag', 'tagid', 'deployment'),
        'rec': ('rec', 'recording'), 'bout': ('bout',), 'start': ('tsto',),
        'focal': ('focal',), 'whale': ('whale',), 'n': ('nclicks',),
        'duration': ('duration', 'dur'), 'type': ('guycodatype', 'type', 'codatype')}.items()}
    gaps = {}
    for key, original in normalized.items():
        m = re.fullmatch(r'(?:ici|gap|interval|ic)(\d+)', key)
        if m:
            gaps[int(m.group(1))] = original
    if not gaps:
        raise ValueError('no numbered ICI/gap columns found')
    cols['gaps'] = gaps
    return cols


def _shape(row):
    if row is None:
        return [0.0] * 28
    gaps = row['gaps']
    return [1.0, float(row['n']), math.log(row['duration']), math.log(gaps[0]),
            math.log(max(gaps) / min(gaps))] + [float(row['type'] == t) for t in TYPES]


def _parse(raw, index, c):
    tag = raw[c['tag']].strip()
    date = _date(raw[c['date']].strip(), tag)
    start = _number(raw[c['start']])
    n = _number(raw[c['n']])
    focal = _number(raw[c['focal']])
    whale = _number(raw[c['whale']])
    duration = _number(raw[c['duration']])
    typ = raw[c['type']].strip()
    valid = (n is not None and n.is_integer() and 2 <= n <= 41 and
             focal in (0, 1) and whale is not None and
             ((focal == 1) == (whale == 1)) and duration is not None and
             duration > 0 and typ in TYPES and start is not None)
    gaps = []
    if valid:
        for i in range(1, int(n)):
            x = _number(raw.get(c['gaps'].get(i, ''), ''))
            if x is None or x <= 0:
                valid = False
                break
            gaps.append(x)
        valid = valid and abs(sum(gaps) - duration) <= .01
    return dict(id=index, tag=tag, date=date, rec=raw[c['rec']].strip(),
                bout=raw[c['bout']].strip(), start=start, focal=focal,
                whale=whale, n=int(n) if n is not None and n.is_integer() else None,
                duration=sum(gaps) if valid else None, type=typ, gaps=gaps, valid=bool(valid),
                end=start + sum(gaps) if valid else None)


def _features(anchor, history, previous, clock):
    focal = next((r for r in reversed(history) if r['focal'] == 1), None)
    nonfocal = next((r for r in reversed(history) if r['focal'] == 0), None)
    same = next((r for r in reversed(history) if r['focal'] == anchor['focal']
                 and (r['focal'] == 1 or r['whale'] == anchor['whale'])), None)
    lag = lambda r: clock - r['end'] if r is not None else 60.0
    recent = history[-5:]
    switches = sum(a['focal'] != b['focal'] for a, b in zip(recent, recent[1:]))
    head = [float(anchor['focal']), math.log1p(len(history)),
            math.log1p(anchor['start'] - previous['end'])]
    head += [math.log1p(lag(r)) for r in (focal, nonfocal, same)]
    head += [math.log1p(sum(r['focal'] == f and 0 <= clock-r['end'] <= 10
                            for r in history)) for f in (1, 0)]
    head.append(switches / max(1, len(recent)-1))
    base = head + _shape(focal) + _shape(same) + _shape(nonfocal)
    extra = _shape(anchor) + [float(same is not None),
        float(anchor['type'] != same['type']) if same else 0.0,
        float(anchor['n'] - same['n']) if same else 0.0,
        math.log(anchor['duration'] / same['duration']) if same else 0.0]
    return base, extra


def _runs(rows):
    """Return run ids after invalid/close-pair exclusions, or None."""
    marked = set()
    valid = [r for r in rows if r['valid']]
    for i, a in enumerate(valid):
        for b in valid[i+1:]:
            if b['start'] - a['end'] >= .05:
                break
            if b['start'] - a['end'] < .05:
                marked.update((a['id'], b['id']))
    result, run, prev = {}, -1, None
    for r in rows:
        if not r['valid'] or r['id'] in marked:
            result[r['id']] = None
            prev = None
            continue
        if prev is None or r['start'] - prev['end'] > 60:
            run += 1
        result[r['id']] = run
        prev = r
    return result


def extract(path):
    """Read a CSV and return candidate windows in original-anchor order."""
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        c = _columns(reader.fieldnames or [])
        rows = [_parse(raw, i, c) for i, raw in enumerate(reader)]
    counts = Counter((r['date'], r['tag']) for r in rows
                     if r['date'] in DATES and r['tag'].lower() not in ('sw106a', 'sw133b'))
    primary = {}
    for date, tag in counts:
        if date not in primary or (-counts[date, tag], tag) < (-counts[date, primary[date]], primary[date]):
            primary[date] = tag
    groups = defaultdict(list)
    for r in rows:
        if (r['date'] in primary and r['tag'] == primary[r['date']]
                and r['rec'] and r['bout']):
            groups[(r['date'], r['tag'], r['rec'], r['bout'])].append(r)
    output = []
    for group in groups.values():
        if any(r['start'] is None for r in group):
            continue
        group.sort(key=lambda r: (r['start'], r['id']))
        full_runs = _runs(group)
        for i, a in enumerate(group):
            if not a['valid'] or a['focal'] != 0:
                continue
            # The issue-time prefix includes every row already started.
            j = i + 1
            while j < len(group) and group[j]['start'] <= a['end']:
                j += 1
            if j != i + 1:
                continue
            prefix = group[:i+1]
            runs = _runs(prefix)
            run = runs[a['id']]
            if run is None or i == 0:
                continue
            prev = group[i-1]
            if runs[prev['id']] != run or a['start'] - prev['end'] < 5:
                continue
            history = [r for r in prefix[:-1] if runs[r['id']] is not None and
                       (runs[r['id']] == run or r['end'] <= a['start'] - .05)]
            if not any(r['focal'] == 1 for r in history):
                continue
            base, extra = _features(a, history, prev, a['start'])
            issue, _ = _features(a, history, prev, a['end'])
            nxt = group[i+1] if i+1 < len(group) else None
            target = None
            y = None
            if nxt is None:
                status = 'no_future_row'
            elif not nxt['valid']:
                status = 'invalid_future_row'
            elif not (0 < nxt['start'] - a['end'] <= 60):
                status = 'late_future_row'
            else:
                target = nxt['id']
                y = int(nxt['focal'] == 1 and nxt['start'] - a['end'] <= 5)
                status = ('retained' if full_runs[a['id']] is not None and
                          full_runs[a['id']] == full_runs[nxt['id']] else 'excluded_recorded')
            output.append(dict(anchor=a['id'], date=a['date'], status=status, y=y,
                               target=target, base=base, extra=extra, issue=issue))
    return sorted(output, key=lambda r: r['anchor'])
