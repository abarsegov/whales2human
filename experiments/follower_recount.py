# Independent aggregate recount of the first-mark roster.
import csv, hashlib, sys
from decimal import Decimal
from collections import defaultdict, Counter
from pathlib import Path
p = Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
dev = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
rep = 'sw091b sw097a sw100b sw103a sw115b sw133b sw134a'.split()
groups = defaultdict(list)
with p.open(encoding='utf-8-sig', newline='') as f:
    for n, r in enumerate(csv.DictReader(f), 2):
        if r['Tag'] in dev + rep:
            t, g, h = [round(Decimal(r[k]) * 1000000) for k in ('TsTo', 'ICI1', 'ICI2')]
            groups[r['Tag'], r['REC'], r['Bout']].append((t, n, int(r['Whale']), g, h))
for v in groups.values():
    v.sort()

def valid(a):
    return 15000 <= min(a[3:]) and max(a[3:]) <= 600000

def outcome(v, j, issue, a, rec, old):
    future = v[j + 1:]
    if not future or future[0][0] > issue + 4000000:
        return 'missing'
    m = future[0]
    if len(future) > 1 and future[1][0] == m[0]:
        return 'tie'
    if m[0] < issue + 100000:
        return 'early'
    if m[2] == a[2]:
        return 'same'
    if m[2] not in (rec, old):
        return 'outside'
    return m[2]
for label, tags in [('dev', dev), ('replay', rep)]:
    stats = defaultdict(Counter)

    def add(stage, y, f, r, o):
        c = stats[stage]
        c['issued'] += 1
        if isinstance(y, int):
            c['unique choices'] += 1
            c['F'] += y == f
            c['recent'] += y == r
            c['order'] += y == o
        else:
            c[y] += 1
    for key, v in groups.items():
        if key[0] not in tags:
            continue
        for j, a in enumerate(v):
            hist = [m for m in v[:j] if m[0] >= a[0] - 30000000]
            if len({m[0] for m in hist + [a]}) != len(hist) + 1:
                continue
            others = {}
            for m in reversed(hist):
                if m[2] != a[2]:
                    others.setdefault(m[2], m)
            if len(others) < 2:
                continue
            rec, old = list(others)[:2]
            xs = [i for i, m in enumerate(hist) if m[2] == a[2]]
            if not xs:
                continue
            ix = xs[-1]
            x = hist[ix]
            if not valid(x) or ix + 1 >= len(hist):
                continue
            f = hist[ix + 1]
            if f[2] not in (rec, old) or not 100000 <= f[0] - (x[0] + x[3] + x[4]) <= 4000000:
                continue
            order = rec if len(hist) - ix - 1 == 1 else old
            y = outcome(v, j, a[0], a, rec, old)
            add('onset', y, f[2], rec, order)
            third = a[0] + a[3] + a[4]
            window = [m for m in v if a[0] - 30000000 <= m[0] <= third]
            reason = 'invalid A' if not valid(a) else 'tied' if len({m[0] for m in window}) != len(window) else 'early onset' if window[-1] != a else None
            if reason:
                add('dropped ' + reason, y, f[2], rec, order)
            else:
                add('retained onset target', y, f[2], rec, order)
                add('retained third target', outcome(v, j, third, a, rec, old), f[2], rec, order)
            timer = a[0] + x[3] + x[4]
            if j + 1 < len(v) and v[j + 1][0] <= timer:
                add('timer abstained', y, f[2], rec, order)
            else:
                add('timer target', outcome(v, j, timer, a, rec, old), f[2], rec, order)
    print(label)
    for k, c in stats.items():
        print(k, dict(c))
