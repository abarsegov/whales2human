import sys, runpy, pathlib, math, hashlib, itertools
p = pathlib.Path(sys.argv[1]) / 'sync_buildup.py'
assert hashlib.sha256(p.read_bytes()).hexdigest() == 'f0472e5376d2252b05f99d93033406940678a043c16cb5cc14e828b5f99f1f80'
m = runpy.run_path(str(p))
data = m['load'](pathlib.Path(sys.argv[2]), True)

def intervals(t, lo, L):
    out = []
    for a, b in ((-10, -2), (2, 10)):
        a = t - lo + a
        b = t - lo + b
        while a < b - 1e-12:
            k = math.floor(a / L)
            end = min(b, (k + 1) * L)
            out.append((a - k * L, end - k * L))
            a = end
    return out

def prob(t, u, lo, L):
    total = 0
    for a, b in intervals(t, lo, L):
        for c, d in intervals(u, lo, L):
            pts = sorted(set([a, b] + [x for x in (c - 0.5, c + 0.5, d - 0.5, d + 0.5) if a < x < b]))

            def width(x):
                return max(0, min(d, x + 0.5) - max(c, x - 0.5))
            total += sum(((y - x) * (width(x) + width(y)) / 2 for x, y in zip(pts, pts[1:])))
    return total / 256
rows = []
for key, (date, codas) in sorted(data.items()):
    if len({r for r, t in codas}) < 2:
        continue
    halves = m['split'](codas)
    if any((m['ineligible'](h) for h in halves)):
        continue
    vals = []
    for h in halves:
        streams = m['keep_active'](h)
        times = [t for v in streams.values() for t in v]
        lo = min(times)
        L = max(times) - lo
        pairs = [(t, u) for a, b in itertools.combinations(sorted(streams), 2) for t in streams[a] for u in streams[b]]
        vals.append([(sum((abs(t - u) <= 0.5 for t, u in pairs if not trim or min(t, u) > codas[0][1] + 0.5)), sum((prob(t, u, lo, L) for t, u in pairs if not trim or min(t, u) > codas[0][1] + 0.5))) for trim in (False, True)])
    rows.append((key, date, vals))
assert len(rows) == 39
for trim in (0, 1):
    obs = [sum((r[2][h][trim][0] for r in rows)) for h in (0, 1)]
    exp = [sum((r[2][h][trim][1] for r in rows)) for h in (0, 1)]
    ds = [math.log((v[1][trim][0] + 0.5) / (v[1][trim][1] + 0.5)) - math.log((v[0][trim][0] + 0.5) / (v[0][trim][1] + 0.5)) for _, _, v in rows]
    print('trim', trim, 'observed', obs, 'expected', exp, 'mean D', sum(ds) / len(ds))
print('touched observed exchanges', sum((r[2][0][0][0] != r[2][0][1][0] for r in rows)), 'expected exchanges', sum((abs(r[2][0][0][1] - r[2][0][1][1]) > 1e-10 for r in rows)))
