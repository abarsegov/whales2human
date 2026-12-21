"""Separate count with shared censoring bounds. Same arguments as first_coda_end.py."""
from pathlib import Path
from bisect import bisect_right
from collections import defaultdict, Counter
import runpy, sys
m = runpy.run_path(str(Path(__file__).with_name('first_coda_end.py')))
cu, oc, ivs, tags = m['cohort'](*map(Path, sys.argv[1:]))
U = oc.U
for local in (True, False):
    matched = []
    for i, v in enumerate(ivs):
        ends = tags[v['tag']].ends
        k = bisect_right(ends, v['E'])
        if k == len(ends):
            continue
        age = ends[k] - v['E'] + U // 4
        if v['L'] <= age:
            continue
        js = []
        for j, w in enumerate(ivs):
            if i == j or w['tag'] != v['tag'] or (local and w['cl'] != v['cl']) or (w['L'] <= age):
                continue
            es = tags[w['tag']].ends
            q = bisect_right(es, w['E'])
            if q < len(es) and es[q] <= w['E'] + age:
                continue
            js.append(j)
        if js:
            matched.append((i, js))

    def calc(indices):
        u = defaultdict(list)
        for i, js in indices:
            age = tags[ivs[i]['tag']].ends[bisect_right(tags[ivs[i]['tag']].ends, ivs[i]['E'])] - ivs[i]['E']
            assert all((ivs[k]['L'] > age + U // 4 for k in [i, *js]))
            u[i].append((age, 1.0))
            for j in js:
                u[j].append((age, -1 / len(js)))
        obs = [0.0] * 4
        lo = [0.0] * 4
        hi = [0.0] * 4

        def val(t, entries):
            a = b = 0.0
            for age, w in entries:
                delta = t - age
                if U // 4 < delta <= 2 * U:
                    a -= w
                if 2 * U < delta <= 4 * U:
                    b += w
            return [a, b, b - a / 2, b - a]
        assert val(U // 4, [(0, 1.0)]) == [0, 0, 0, 0]
        assert val(U // 4 + 1, [(0, 1.0)]) == [-1, 0, 0.5, 1]
        assert val(2 * U, [(0, 1.0)]) == [-1, 0, 0.5, 1]
        assert val(2 * U + 1, [(0, 1.0)]) == [0, 1, 1, 1]
        assert val(4 * U + 1, [(0, 1.0)]) == [0, 0, 0, 0]
        for j, entries in u.items():
            v = ivs[j]
            o = val(v['L'], entries) if v['event'] else [0.0] * 4
            for z in range(4):
                obs[z] += o[z]
            if v['event']:
                opts = [o]
            else:
                c = v['L']
                points = {c}
                for age, w in entries:
                    for edge in (U // 4, 2 * U, 4 * U):
                        t = age + edge
                        if t >= c:
                            points.add(t)
                        if t + 1 >= c:
                            points.add(t + 1)
                opts = [val(t, entries) for t in points] + [[0.0] * 4]
            for z in range(4):
                lo[z] += min((x[z] for x in opts))
                hi[z] += max((x[z] for x in opts))
        n = len(indices)
        return [[round(x * 100 / n, 3) for x in a] for a in (obs, lo, hi)] if n else []
    print('LOCAL' if local else 'TAG', 'matched', len(matched), 'cohorts', dict(Counter((ivs[i]['cohort'] for i, _ in matched))), 'dates', len(set((ivs[i]['date'] for i, _ in matched))), 'control uses', sum((len(js) for _, js in matched)), 'unique controls', len(set((j for _, js in matched for j in js))))
    print('D X M net: observed, lower, upper', calc(matched))
    for cohort in ('S19A', 'S04'):
        subset = [(i, js) for i, js in matched if ivs[i]['cohort'] == cohort]
        print(cohort, len(subset), calc(subset))
