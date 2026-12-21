import sys, runpy, itertools, bisect, collections
from pathlib import Path
p, e, d = map(Path, sys.argv[1:])
m = runpy.run_path(str(p / 'own_tag_reply.py'))
tags = m['load_s19a'](e)
A, B = ('sw091a', 'sw091b')
import scipy.io as sio

def depth(tag):
    x = sio.loadmat(str(d / m['S06'][tag]), variable_names=['p', 'fs'])
    return (x['p'].ravel(), float(x['fs'].ravel()[0]))
da, db = (depth(A), depth(B))

def build(t):
    return m['build_pair'](t[A], t[B], da, db)
base = build(tags)
conf = [(a['id'], b['id']) for a, b, l in base['matches'] if l == 'conflict']
assert len(conf) == 6 and (not base.get('failed'))

def score(pair, t):
    O = 0
    E = 0.0
    n = 0
    for is_a in (True, False):
        x, y = (A, B) if is_a else (B, A)
        starts = sorted((r['start'] for r in t[y] if r['focal'] == 1))
        spans = list(m['rec_spans'](t[y]).values())

        def age(v):
            k = bisect.bisect_right(starts, v)
            return None if k == 0 or v - starts[k - 1] > 30 else v - starts[k - 1]

        def hit(v):
            k = bisect.bisect_right(starts, v + 0.25)
            return int(k < len(starts) and starts[k] <= v + 2)
        for c in t[x]:
            if c['focal'] != 1:
                continue
            a0, b0 = pair['clock']
            ta = c['start'] if is_a else (c['start'] - a0) / (1 + b0)
            if not is_a:
                ca, cb = pair['clock_at'](ta)
                ta = (c['start'] - ca) / (1 + cb)
            tr = m['travel_at'](pair['fixes'], ta)
            if tr is None:
                continue
            ca, cb = pair['clock_at'](ta)
            arrival = (ta + ca + cb * ta if is_a else ta) + tr
            span = next(((lo, hi) for lo, hi in sorted(spans) if lo <= arrival and arrival + 5 <= hi), None)
            if span is None:
                continue
            u = age(arrival)
            vals = []
            for s in m['SHIFTS2']:
                v = arrival + s
                if not (span[0] <= v and v + 5 <= span[1]):
                    continue
                z = age(v)
                if u is None and z is None or (u is not None and z is not None and (abs(u - z) <= 0.5)):
                    vals.append(hit(v))
            if len(vals) < 5:
                continue
            O += hit(arrival)
            E += sum(vals) / len(vals)
            n += 1
    return (O, E, n, O / E if E else None)
results = {'fixed': [], 'rebuilt': []}
failures = collections.Counter()
for bits in itertools.product((0, 1), repeat=6):
    ids = {A: {a: 1 - b for (a, _), b in zip(conf, bits)}, B: {b: v for (_, b), v in zip(conf, bits)}}
    t = {k: [dict(r, focal=ids[k].get(r['id'], r['focal'])) for r in tags[k]] for k in (A, B)}
    state = ''.join(map(str, bits))
    results['fixed'].append((state, score(base, t)))
    q = build(t)
    if q.get('failed'):
        failures[q['failed']] += 1
    else:
        results['rebuilt'].append((state, score(q, t)))
for mode, rows in results.items():
    print(mode, 'valid', len(rows), 'below', sum((v[3] is not None and v[3] < 1 for _, v in rows)), 'undefined', sum((v[3] is None for _, v in rows)))
    for i, label in enumerate(('O', 'E', 'n', 'ratio')):
        vals = [(v[i], s) for s, v in rows if v[i] is not None]
        print(label, 'min', min(vals), 'max', max(vals))
print('failures', dict(failures))
