"""Post-count display of support and undefined resamples for the locked contrasts."""
from collections import Counter
from pathlib import Path
import runpy

pd = runpy.run_path(str(Path(__file__).with_name('pace_distance.py')))
ts, start, end, x, y, files, names, together, excluded = pd['load']()


def totals(edges, t, s, joint=False):
    return Counter(int(t[i]//86400) for i, j in edges if not joint or t[i]//86400 == s[j]//86400)


for seconds in (3600, 30):
    cross = pd['between'](ts, start, end, files, names, excluded, seconds)
    comparisons = [(cross, ts, start)]
    if seconds == 3600:
        comparisons.extend([(list(pd['local'](ts, ts, 3660)), ts, ts),
                            (list(pd['local'](start, end, 3600)), start, start)])
    else:
        comparisons.append((together, start, start))
    raw = [totals(*q) for q in comparisons]
    rn = pd['group'](list(raw[0]))
    n = max(rn.values())+1
    present = [{rn[d] for d in col if d in rn} for col in raw]
    m = set(range(n))
    missing = [m-s for s in present]
    counts, mass = pd['boot'](n)
    undefined = sum(int(w) for c, w in zip(counts, mass) if any(
        {i for i, v in enumerate(c) if v} <= absent for absent in missing))
    print('seconds', seconds, 'runs missing each comparison',
          [sorted(i+1 for i in q) for q in missing], 'undefined from no pairs', undefined)
    if seconds == 3600:
        shared = [totals(*q, joint=True) for q in comparisons]
        common = set.intersection(*(set(x) for x in shared))
        print('run common_days between S6 array')
        for k in range(n):
            dates = [d for d in common if rn[d] == k]
            print(k+1, len(dates), *(sum(q[d] for d in dates) for q in shared))
