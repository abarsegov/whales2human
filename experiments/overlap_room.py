"""OO-05. Exact interval audit conditional on the two annotated return times."""
from contextlib import redirect_stdout
from io import StringIO
import math
from pathlib import Path
import runpy
import sys

# Validate source hashes and the complete baseline split as before.
base = Path(__file__).resolve().parent
sys.argv[1] = 'baseline'
with redirect_stdout(StringIO()):
    audit = runpy.run_path(str(base / 'overlap_offset.py'))
sys.path.insert(0, str(base))
from oo_verify import recount

EPS = 1e-9


def remaining(lo, hi, centers):
    cursor, width = lo, 0.
    for center in sorted(centers):
        l, r = center-.001, center+.001
        if l >= hi:
            break
        width += max(0., l-cursor)
        cursor = max(cursor, r)
    return width + max(0., hi-cursor)


def classify(a, b, c):
    # Another calculation on the original clock, at the midpoint of every piece.
    lo = max(a['s'], c['s'] - (b['e'] - b['s']) - 3)
    hi = min(a['e'], c['s'])
    offsets = [float(t) - b['s'] for t in b['clicks']]
    neighbors = [float(t) for z in (a, c) for t in z['clicks']]
    cuts = {lo, hi, c['s'] - offsets[-1]}
    cuts.update(t - v + margin for t in neighbors for v in offsets for margin in (-.001, .001))
    cuts = sorted(x for x in cuts if lo <= x <= hi)
    length = overlap = 0.
    for l, r in zip(cuts, cuts[1:]):
        mid = (l + r)/2
        if any(abs((mid+v)-t) < .001 for v in offsets for t in neighbors):
            continue
        length += r-l
        if mid + offsets[-1] > c['s']:
            overlap += r-l
    return length, overlap


def room(a, b, c, y):
    start = a['s']
    d, length, interval = a['e']-start, b['e']-b['s'], c['s']-start
    assert a['s'] < b['s'] < min(a['e'], c['s'])
    assert int(c['s'] < b['e']) == y
    slack = d + length - interval
    hi = min(d, interval)
    raw = hi - max(0., interval-length)
    assert abs(raw - (min(d, interval, length, slack))) < 1e-8
    assert not (y and slack <= -EPS)
    low = max(0., interval-length-3.)
    centers = [float(s) - start - (float(t) - b['s'])
               for v in (a, c) for s in v['clicks'] for t in b['clicks']]
    den = remaining(low, hi, centers)
    num = remaining(max(low, interval-length), hi, centers)
    den2, num2 = classify(a, b, c)
    assert abs(den-den2) < 1e-8 and abs(num-num2) < 1e-8
    assert 0 <= num <= den+EPS
    return dict(zero=slack < -EPS, tie=abs(slack) <= EPS,
                narrow=EPS < raw <= .010+EPS, wide=raw > .010+EPS,
                positive=num > EPS, empty=den <= EPS, y=y, self_overlap=interval < d-EPS,
                q=num/den if den > EPS else 0., miss=y and num <= EPS)


def show(label, group):
    if not group:
        print(label, 'n=0')
        return
    print(label, len(group), *(sum(int(r[k]) for r in group) for k in
          ('zero','tie','narrow','wide','positive','empty','y','self_overlap','miss')),
          f"{math.fsum(r['q'] for r in group):.5f}")


print('OO-05 n negative tie (0,10ms] wider feasible empty observed same-role-overlap contradictions uniform-sum')
for label, data in audit['panel'].items():
    records = []
    for k, v in data.items():
        idx = sorted(range(len(v)), key=lambda i: (v[i]['s'], v[i]['e']))
        offsets = {c['voice']: 0. for c in v}
        for j, prev, x, y, touching, aba in recount(v, offsets):
            if not (x and touching and aba):
                continue
            pos = idx.index(j)
            assert pos >= 2 and prev == idx[pos-1]
            a, b, c = [v[i] for i in idx[pos-2:pos+1]]
            assert a['voice'] == c['voice'] != b['voice']
            records.append(dict(room(a, b, c, y), day=audit['dates'][k], unit=k))
    assert len(records) == {'dev':191, 'may':34, 'later':21}[label]
    show(label, records)
    show(label+' no simultaneous same role', [r for r in records if not r['self_overlap']])
    if label == 'may':
        show('may omit 15+16', [r for r in records if r['unit'] not in audit['bad']])
    for day in sorted(set(audit['dates'][k] for k in data)):
        show(day, [r for r in records if r['day'] == day])
