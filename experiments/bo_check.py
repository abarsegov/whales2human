"""Independent scalar recount of the strict linear bearing eligibility."""
import cmath
import csv
import gzip
import math
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path


def mean(values):
    return sum(values) / len(values) if values else None


def circular(values):
    if not values:
        return None
    if len(values) == 1:
        return values[0] * 2
    a, b = values
    if (a - b) % 36000 == 18000:
        return None
    z = sum(cmath.rect(1, math.radians(x / 100)) for x in values)
    return round(math.degrees(cmath.phase(z)) * 200) % 72000


def separation(a, b, period):
    return abs((a - b + period // 2) % period - period // 2)


def check(folder: Path, name: str, kind: str):
    if kind not in ('side', 'rate', 'depth'):
        raise ValueError(kind)
    tracks = {}
    with gzip.open(folder / (name + '.csv.gz'), 'rt', newline='') as f:
        for row in csv.DictReader(f):
            key = (row['recording'], row['whale'])
            track = tracks.setdefault(key, {'site': row['site'] + key[0].split('.')[0],
                                             'v': {}, 'b': {}, 'r': {}})
            m = int(row['minute'])
            if m >= 30:
                continue
            track['r'][m] = float(row['range']) if row['range'] else math.nan
            if row[kind]:
                track['v'][m] = float(row[kind])
                track['b'][m] = int(Decimal(row['bearing']) * 100)
    for (rec, _), t in tracks.items():
        t['start'] = datetime.strptime(rec.split('.')[1], '%Y%m%dT%H%M%SZ')
        t['end'] = t['start'] + timedelta(minutes=max(t['v']) + 1) if t['v'] else t['start'] + timedelta(hours=99)
    byrec = defaultdict(list)
    for (rec, _), t in tracks.items():
        byrec[rec].append(t)
    if kind == 'depth':
        for (rec, _), t in tracks.items():
            prior = [mean(list(o['v'].values())) for (r, _), o in tracks.items()
                     if o['site'] == t['site'] and r != rec and o['v']
                     and o['end'] <= t['start'] + timedelta(seconds=.0036)
                     and o['start'] >= t['start'] - timedelta(hours=720)]
            t['usable'] = len(prior) >= 5
    else:
        for t in tracks.values():
            t['usable'] = True
    counts = [0] * 6
    for group in byrec.values():
        for focal in group:
            if not focal['usable']:
                continue
            for m in range(30):
                past = (m - 2, m - 1)
                if not any(x in focal['v'] for x in past) or not any(x in focal['v'] for x in (m + 1, m + 2)):
                    continue
                ranges = [focal['r'][x] for x in past if x in focal['r'] and math.isfinite(focal['r'][x])]
                if not ranges or mean(ranges) > 3500:
                    continue
                for other in group:
                    if other is focal or not other['usable'] or not any(x in other['v'] for x in past):
                        continue
                    ranges = [other['r'][x] for x in past if x in other['r'] and math.isfinite(other['r'][x])]
                    if not ranges or mean(ranges) > 3500:
                        continue
                    counts[0] += 1
                    aa = [focal['b'][x] for x in past if x in focal['b']]
                    bb = [other['b'][x] for x in past if x in other['b']]
                    # Centidegree inputs; arithmetic mean in half-centidegree ticks.
                    an, bn = sum(aa) * 2 // len(aa), sum(bb) * 2 // len(bb)
                    ac, bc = circular(aa), circular(bb)
                    dn = separation(an, bn, 72000)
                    native = dn >= 3000
                    dc = separation(ac, bc, 72000) if ac is not None and bc is not None else None
                    circ = dc is not None and dc >= 3000
                    counts[1] += native
                    counts[2] += circ
                    counts[3] += native and not circ
                    counts[4] += circ and not native
                    counts[5] += native and circ and ((dn < 18000 and dc > 18000) or (dn > 18000 and dc < 18000))
    return tuple(counts)


if __name__ == '__main__':
    folder = Path(__file__).parent / 'forecast'
    for name in ('2017-2018', '2018-2019', '2019-2020'):
        for kind in ('side', 'rate', 'depth'):
            print(name, kind, check(folder, name, kind), flush=True)
