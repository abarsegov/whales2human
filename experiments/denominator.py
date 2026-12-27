"""Independent support audit of the #2331 clock count. Standard library only."""
from collections import defaultdict, Counter
import csv, gzip, sys
from datetime import datetime
from pathlib import Path
from math import isfinite, log

def rows(kind):
    with gzip.open(Path(sys.argv[1]) / f'{kind}-northeast-{year}.csv.gz', 'rt') as f:
        yield from csv.DictReader(f)

def key(r):
    return r['recording'], int(float(r['whale']))

def fmt(t):
    return ' '.join(f'{t[level, True]}/{t[level, True]+t[level, False]}' for level in range(3))

groups = defaultdict(Counter)
grand = Counter()
for year in (2022, 2023, 2024):
    cells = defaultdict(dict)
    for r in rows('series'):
        if int(r['n']) >= 5 and int(r['bin']) < 60:
            cells[key(r)][int(r['bin'])] = isfinite(log(float(r['interval'])))
    data = defaultdict(lambda: defaultdict(dict))
    for r in rows('whales'):
        name, number = key(r)
        sensor, date = name.split('.')[:2]
        sec = int((datetime.strptime(date[:15], '%Y%m%dT%H%M%S') - datetime(2017,1,1)).total_seconds())
        data[r['station_day'][:-8], sensor][sec, name][number] = {b//2 for b, ok in cells[name, number].items() if ok}
    this = Counter()
    for place, files in data.items():
        found = Counter()
        previous = Counter()
        level = {}
        for t, name in sorted(files):
            tracks = [b for b in files[t, name].values() if b]
            ref = sum(n for s,n in previous.items() if t/3600-720 <= s/3600 < t/3600-1e-6)
            previous[t] += len(tracks)
            usable = bool(tracks) and ref >= 5
            forecast = usable and any(
                bins.intersection({m-1,m-2}) and bins.intersection({m+1,m+2})
                for bins in tracks for m in range(1,28))
            level[t, name] = 2 if forecast else int(usable)
            for early in (k for k in files if k[0] == t - 1200):
                lost = t/3600 - early[0]/3600 < 20/60
                for stage in range(3):
                    if stage == 0 or (level[early] >= 1 and level[t,name] >= stage):
                        found[stage,lost] += 1
        this.update(found)
        groups[place].update(found)
    grand.update(this)
    print(year, fmt(this))
for place,c in sorted(groups.items()):
    if sum(c.values()):
        print(*place, fmt(c))
print("total", fmt(grand))
assert fmt(grand) == '542/1867 539/1853 532/1827'
