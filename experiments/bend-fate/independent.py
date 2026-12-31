"""Independent roster and probability cross-check from the FL226 plan.

Separate Codex worker. This checks the actual table, not a generic loader.
Run joint.py first for the hashes of all ten data files.
"""

import csv, io, gzip, subprocess, hashlib, math, datetime, collections, re
G = '78a081996c67239df27178f3bed317eab64bed8d:'

def load(p):
    b = subprocess.check_output(['git', 'show', G + p])
    b = gzip.decompress(b) if p.endswith('.gz') else b
    return list(csv.DictReader(io.StringIO(b.decode())))

def day(s):
    return datetime.datetime.strptime(s[:8], '%Y%m%d').date()

def num(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return float('nan')

def mean(x):
    return sum(x) / len(x)
base = 'experiments/whale-minutes/'
held = {day(re.search('AMAR\\d+\\.(\\d{8}T\\d{6}Z)', r['path']).group(1)) for r in load('experiments/adeon-coupling-files.csv') if r['site'] == 'BLE' and r['split'] == 'held' and re.search('AMAR\\d+\\.(\\d{8}T\\d{6}Z)', r['path'])}
days = {(r['recorder'], r['day']): r['kind'] for r in load(base + 'days.csv')}
beats = {(r['recorder'], r['recording'], r['whale']): num(r['power']) for r in load(base + 'beats.csv.gz')}
recs = {}
tracks = {}
mins = {}
for rec in ['BLE2018-508', 'BLE2019-705']:
    for r in load(base + 'recordings/' + rec + '.csv.gz'):
        stamp = r['recording']
        n = int(r['seconds'])
        start = day(stamp)
        end = (datetime.datetime.strptime(stamp, '%Y%m%dT%H%M%SZ') + datetime.timedelta(seconds=n) - datetime.timedelta(microseconds=1)).date()
        touched = {start + datetime.timedelta(days=i) for i in range((end - start).days + 1)}
        if num(r['fit']) >= 70 and num(r['whales']) >= 2 and (days.get((rec, stamp[:8]), 'other') != 'other') and (not any((abs((d - h).days) <= 1 for d in touched for h in held))):
            recs[rec, stamp] = (n, touched)
    for r in load(base + 'whales/' + rec + '.csv.gz'):
        key = (rec, r['recording'], r['whale'])
        u = num(r['uneven'])
        p = beats.get(key, float('nan'))
        if (rec, r['recording']) in recs and num(r['steady']) >= 60 and (0.5 <= u < 10) and (not (u >= 8 and p >= 6)):
            tracks[key] = r
    for r in load(base + 'minutes/' + rec + '.csv.gz'):
        key = (rec, r['recording'], r['whale'])
        m = int(r['minute'])
        bearing = num(r['bearing'])
        radius = num(r['range'])
        if key in tracks and (m + 1) * 60 <= recs[key[:2]][0] and (num(r['clicks']) >= 10) and math.isfinite(bearing) and (200 <= radius <= 4000):
            a = math.radians(bearing)
            mins[key + (m,)] = (radius * math.cos(a), radius * math.sin(a), bearing)
raw = {}
for rec in ['BLE2018-508', 'BLE2019-705']:
    for r in load(base + 'minutes/' + rec + '.csv.gz'):
        key = (rec, r['recording'])
        m = int(r['minute'])
        if key in recs and (m + 1) * 60 <= recs[key][0] and (num(r['clicks']) >= 10) and math.isfinite(num(r['bearing'])) and math.isfinite(num(r['range'])):
            raw.setdefault(key, {}).setdefault(r['whale'], set()).add(m)
elig = []
for key, ws in raw.items():
    counts = collections.Counter((m for ms in ws.values() for m in ms if all((m - j in ms for j in range(4)))))
    if any((c >= 2 for c in counts.values())):
        elig.append(key)
parent = {x: x for x in elig}

def root(x):
    while parent[x] != x:
        x = parent[x]
    return x
for i, x in enumerate(elig):
    for y in elig[i + 1:]:
        if min((abs((a - b).days) for a in recs[x][1] for b in recs[y][1])) <= 2:
            parent[root(x)] = root(y)
groups = collections.defaultdict(list)
for x in elig:
    groups[root(x)].append(x)
block = {x: min((d for y in xs for d in recs[y][1])).isoformat() for xs in groups.values() for x in xs}

def seg(key, m):
    a = mins.get(key + (m - 1,))
    b = mins.get(key + (m,))
    if not a or not b:
        return None
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    sp = math.hypot(dx, dy) / 60
    return (dx / (sp * 60), dy / (sp * 60), sp) if 0.4 <= sp <= 3 else None

def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]

def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])
issues = []
for rec, stamp in sorted(elig):
    ids = sorted((k for k in tracks if k[:2] == (rec, stamp)), key=lambda k: int(k[2]))
    for b in ids:
        for k in range(3, recs[rec, stamp][0] // 60 - 2):
            e = seg(b, k - 2)
            q = seg(b, k)
            if not e or not q:
                continue
            ang = math.degrees(math.acos(max(-1, min(1, dot(e, q)))))
            if not 25 <= ang <= 120:
                continue
            for a in ids:
                if a == b:
                    continue
                ae = seg(a, k - 2)
                aq = seg(a, k)
                if not ae or not aq:
                    continue
                separation = lambda m: abs((mins[a + (m,)][2] - mins[b + (m,)][2] + 180) % 360 - 180)
                if separation(k - 1) < 15 or separation(k) < 15:
                    continue
                if not 300 <= math.dist(mins[a + (k,)][:2], mins[b + (k,)][:2]) <= 4000:
                    continue
                diff = sub(q, e)
                norm = math.hypot(*diff)
                diff = (diff[0] / norm, diff[1] / norm)
                future = seg(b, k + 2)
                y = None if future is None else 0.5 if abs(dot(future, diff)) <= 1e-12 else float(dot(future, diff) > 0)
                issues.append(dict(rec=rec, stamp=stamp, b=int(b[2]), a=int(a[2]), k=k, block=block[rec, stamp], stratum=(ang >= 60, q[2] >= e[2]), y=y, pr=dot(aq, diff), ps=dot(ae, diff)))
                break
            else:
                continue
            break

def hierarchical(rows):
    blocks = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        blocks[r['block']][r['rec'], r['stamp']].append(r['y'])
    return mean([mean([mean(v) for v in rs.values()]) for rs in blocks.values()]) if blocks else 0.5

def clip(x):
    return max(0.05, min(0.95, x))
for r in issues:
    train = [s for s in issues if s['block'] != r['block'] and s['y'] is not None]
    g = hierarchical(train)
    subset = [s for s in train if s['stratum'] == r['stratum']]
    bs = collections.defaultdict(list)
    for s in subset:
        bs[s['block']].append(s)
    f = clip((sum((hierarchical(v) for v in bs.values())) + 2 * g) / (len(bs) + 2))
    r['f'] = f
    r['recent'] = clip(f + 0.2 * r['pr'])
    r['stale'] = clip(f + 0.2 * r['ps'])
lines = []
for r in issues:
    out = 'NA' if r['y'] is None else str(r['y'])
    lines.append('|'.join(map(str, [r['rec'], r['stamp'], r['b'], r['a'], r['k'], r['block'], out])) + '|' + '|'.join((format(r[n], '.9f') for n in ['f', 'recent', 'stale'])))
obs = [r for r in issues if r['y'] is not None]
print('issues', len(issues), 'observed', len(obs), 'blocks', len(set((r['block'] for r in issues))), 'losses', [hierarchical([dict(r, y=(r[n] - r['y']) ** 2) for r in obs]) for n in ['f', 'recent', 'stale']])
print('sha256', hashlib.sha256('\n'.join(sorted(lines)).encode()).hexdigest())
