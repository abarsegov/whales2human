"""PH-04. Restrict day classification, with and without rebuilding encounters."""
import csv
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from shore_check import Pairs, tracks, compare

root = Path(sys.argv[1])
data = tracks(root)
with open(root/'days.csv') as f:
    status = {(x['recorder'], x['day']): x['kind'] for x in csv.DictReader(f)}
labels = np.array([status.get((r[2], r[3][:8]), 'absent') for r in data])
print('Tracks by label', Counter(labels.tolist()))
with open(root/'recorders.csv') as f:
    rates = {r['recorder']: r['samples_per_s'] for r in csv.DictReader(f)}
for d in sorted({x[2] for x in data}):
    print(d, rates[d], 'Hz', dict(Counter(kind for row, kind in zip(data, labels.tolist()) if row[2] == d)))
original = Pairs(data)
changed = (original.literal & original.clock) ^ (original.other & original.hour)
print('Changed A pairs', Counter(zip(original.dep[original.i[changed]].tolist(),
                                    original.dep[original.j[changed]].tolist())))
print('Changed B pairs', np.count_nonzero(original.hat & (original.literal ^ original.other)))
print('Changed clock decisions on literal deployment pairs',
      np.count_nonzero((original.clock ^ original.hour) & original.literal))
keep = labels == 'sperm'
print('Rebuilt encounters')
restricted = Pairs([r for r, yes in zip(data, keep) if yes])
compare(restricted, False)
print('Original encounters, selected pairs')
restricted.unit = original.unit[keep]
restricted.n = original.n
both = keep[original.i] & keep[original.j]
assert np.array_equal(restricted.prod, original.prod[both])
restricted.near = original.near[both]
compare(restricted, False)
