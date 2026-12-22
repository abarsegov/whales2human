"""Read-only TB-02 consistency check. Python 3.12 standard library."""
import csv
import sys
from collections import Counter

with open(sys.argv[1], newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 18432
keys = set()
groups = Counter()
lost = {}
primary = []
joint = set(range(1, 14))
for r in rows:
    a, b = int(r['separate_mask']), int(r['continued_mask'])
    assert (a,b) not in keys
    keys.add((a,b))
    ids = {i for i in range(1,26) if (a >> (i-1)) % 2}
    ext = {i for i in range(1,26) if (b >> (i-1)) % 2}
    assert 19 not in ids|ext and not ids.intersection(ext)
    assert ext <= {8,21}
    name = r['set']
    groups[name] += 1
    x, y = float(r['original']), float(r['blocked'])
    if ext == {21} and len(ids & joint) == 12:
        primary.append((x, y, a))
    if x <= 0 and y <= 0:
        lost.setdefault(name,set()).add(a)
assert set(groups.values()) == {1024}
assert len(primary) == 13312
print('primary',len(primary),'min original, corresponding blocked and mask',min(primary))
print('shared',sum(max(x,y) <= 0 for x,y,_ in primary),
      'negative or tied blocked',sum(y <= 0 for _,y,_ in primary))
print('lost', {n:len(k) for n,k in lost.items()})
print('surviving separate masks', sorted(lost.get('extend8-start21', set())))
assert lost.get('extend8-start21',set()) <= lost['repeat-omit8']
print('equal-fold shared', sum(max(float(r['original_equal']), float(r['blocked_equal'])) <= 0 for r in rows))
