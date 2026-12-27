"""T-2686 retrospective signature forecast. No inference of silence or identity."""
import csv
import gzip
import hashlib
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from math import cos, isfinite, log, radians, sin
from pathlib import Path

for lib in ('OMP', 'OPENBLAS', 'MKL'):
    os.environ[lib+'_NUM_THREADS'] = '1'

import numpy as np

HASH = {'files.txt': '3216b30247de470efa39c63064b3147a08bade19614d6f66ec40e17e9cb4c092',
        'noise.csv.gz': '4d6c47da0ab54b8783d00b22ead0843c916bbb42a3973ca256a93842360679ee',
        'voices.csv.gz': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1'}


def night(t):
    return (t+4*3600)//86400-1


def clock(root):
    for name, digest in HASH.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest() == digest
    files = (root/'files.txt').read_text(encoding='utf8').split()
    expected = {}
    for i, name in enumerate(files):
        start = int(datetime.strptime(name[:20], '%Y-%m-%d--%H-%M-%S').replace(
            tzinfo=timezone.utc).timestamp())
        for m in range(10):
            t = start + 60*m + 30
            if t in expected:
                raise ValueError('minute belongs to multiple files')
            expected[t] = i
    with gzip.open(root/'noise.csv.gz', 'rt') as f:
        seen = Counter(int(r['time']) for r in csv.DictReader(f))
    print('files / expected minutes / observed / missing / extra / duplicates',
          len(files), len(expected), len(seen), len(expected.keys()-seen.keys()),
          len(seen.keys()-expected.keys()), sum(seen.values())-len(seen))
    assert expected.keys() == seen.keys() and max(seen.values()) == 1
    return expected


def take(root, clock):
    total = Counter()
    clear = defaultdict(list)
    with gzip.open(root/'voices.csv.gz', 'rt') as f:
        for idx, raw in enumerate(csv.DictReader(f)):
            t, site = int(raw['time']), raw['site']
            assert t in clock and site in ('A', 'B')
            total[t, site] += 1
            v = {k: float(raw[k]) for k in ('voice', 'quality', 'share', 'way', 'gap',
                                             'level', 'clicks', 'channels')}
            if (v['quality'] >= 2 and v['voice'] > 5.75 and v['share'] < .30
                    and isfinite(v['way']) and isfinite(v['gap'])):
                v['idx'] = idx
                for k in ('voice', 'way', 'gap'):
                    v[k+'_exact'] = Decimal(raw[k])
                clear[t, site].append(v)
    print('train rows / clear rows / nights', sum(total.values()), sum(map(len, clear.values())),
          len({night(t) for t in clock}))
    return total, clear


def angle(a, b):
    d = abs(a['way_exact']-b['way_exact']) % 360
    return min(d, 360-d)


def distance(a, b):
    return abs(a['voice_exact']-b['voice_exact'])


def matches(a, rows):
    return [z for z in rows if distance(a, z) <= Decimal('.1') and angle(a, z) <= 10]


def design(a, b, history, size, site):
    own = matches(a, history)
    prev = own[0] if len(own) == 1 else a
    theta = radians(a['way'])
    return [int(site == 'B'), log(a['gap']), a['voice'], a['quality'], log(a['clicks']),
            a['level'], a['channels'], cos(theta), sin(theta), int(len(own) == 1),
            log(prev['gap']), size, log(b['clicks']), b['level'], b['voice'], b['quality'],
            b['channels'], float(angle(a, b)), log(b['gap'])]


def outcome(a, future):
    same = matches(a, future)
    if len(same) != 1:
        return 0, int(len(same) > 1)
    later, now = same[0]['gap_exact'], a['gap_exact']
    return (1 if 10*later < 9*now else 3 if 10*later > 11*now else 2), 0


def cohort(root):
    file = clock(root)
    total, clear = take(root, file)
    flow = Counter()
    data = []
    for (t, site), block in sorted(clear.items()):
        if len(block) != 2:
            continue
        flow['two'] += 1
        if distance(*block) < Decimal('.30') or angle(*block) < 10:
            continue
        flow['separated'] += 1
        if file.get(t+120) != file[t] or night(t) != night(t+120):
            continue
        flow['eligible'] += 1
        history = clear.get((t-60, site), []) if file.get(t-60) == file[t] and night(t-60) == night(t) else []
        for a, b in (block, block[::-1]):
            x = design(a, b, history, total[t, site], site)
            y, ambiguous = outcome(a, clear.get((t+120, site), []))
            flow['ambiguous'] += ambiguous
            data.append((night(t), site, t, a['idx'], x, y))
    data.sort()
    counts = Counter(r[0] for r in data)
    support = sum(c >= 5 for c in counts.values())
    labels = Counter(r[-1] for r in data)
    print('two clear / separated / eligible site-minutes', flow['two'], flow['separated'], flow['eligible'])
    print('directed rows / nights / nights with >=5 / largest night', len(data), len(counts),
          support, max(counts.values(), default=0))
    print('not unique / shorter / similar / longer / ambiguous within not unique',
          *(labels[k] for k in range(4)), flow['ambiguous'])
    assert len(data) == 2*flow['eligible']
    if flow['eligible'] < 100 or support < 10 or len(data)-labels[0] < 50:
        print('STOP insufficient support before model fitting')
        return None
    n, site, _, _, x, y = zip(*data)
    x = np.asarray(x, dtype=float)
    assert np.isfinite(x).all() and x.shape[1] == 19
    return np.asarray(n), np.asarray(site), x, np.asarray(y)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    data = cohort(Path(sys.argv[1]))
