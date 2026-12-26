"""Summarize DQ-03 shards without selecting or changing a model."""
from math import ceil
from pathlib import Path
from statistics import median
import sys


def summary(paths):
    runs = {}
    for path in paths:
        for row in Path(path).read_text().splitlines():
            kind, seed, gain, wins, pooled, omit = row.split()
            key = (kind, int(seed))
            assert key not in runs
            runs[key] = float(gain), int(wins), int(pooled), float(omit)
    assert set(runs) == {(kind, 205600+i) for kind, n in [('null', 20), ('planted', 10)] for i in range(n)}
    null = sorted(x[0] for (kind, seed), x in runs.items() if kind == 'null')
    cut = null[ceil(.95*len(null))-1]
    print('null 95th percentile', cut)
    for kind in ('null', 'planted'):
        group = [v for (k, _), v in runs.items() if k == kind]
        gains = [v[0] for v in group]
        print(kind, len(gains), 'min median max', min(gains), round(median(gains), 8), max(gains),
              'pass', sum(g > max(0., cut) and w >= 7 for g, w, _, _ in group))


if __name__ == '__main__':
    summary(sys.argv[1:])
