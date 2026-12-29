"""Independent Hatteras point estimate checker for T-3007 roster variants."""
import collections
import csv
import datetime
import gzip
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'whale-minutes'
NORTH = {'HAT2017-509': -177.8, 'HAT2018-381': 6.4,
         'HAT2018-501': -128.8, 'HAT2019-378': -176.7}
VERSIONS = ('whole', 'loud', 'first', 'second')


def rows(path):
    with (gzip.open(path, 'rt', newline='') if path.suffix == '.gz'
          else path.open(newline='')) as f:
        yield from csv.DictReader(f)


def number(value, default):
    return float(value) if value else default


def good(row):
    return number(row.get('steady'), 0) >= 60 and 0.5 <= number(row.get('uneven'), 99) < 10


def roster(version):
    if version not in VERSIONS:
        raise ValueError(version)
    days = {(r['recorder'], r['day']): r['kind'] for r in rows(DATA / 'days.csv')}
    halves = {(r['recorder'], r['recording'], r['whale'], r['half']): r
              for r in rows(DATA / 'halved.csv.gz')} if version in ('first', 'second') else {}
    tracks = []
    for recorder, north in NORTH.items():
        originals = {(r['recording'], r['whale']): r for r in
                     rows(DATA / 'whales' / (recorder + '.csv.gz'))}
        fits = {r['recording']: r['fit'] for r in
                rows(DATA / 'recordings' / (recorder + '.csv.gz'))}
        grouped = collections.defaultdict(list)
        for r in rows(DATA / 'minutes' / (recorder + '.csv.gz')):
            rec, whale = r['recording'], r['whale']
            original = originals.get((rec, whale))
            if not original or not r['bearing'] or days.get((recorder, rec[:8])) == 'other':
                continue
            fit = fits.get(rec)
            if fit and float(fit) < 70:
                continue
            if version == 'loud' and number(original['loud'], 0) < 20:
                continue
            if version in ('first', 'second') and original['interval'] and float(original['interval']) <= 0.66:
                half = halves.get((recorder, rec, whale, '1' if version == 'first' else '2'))
                if not half or half['found'].lower() != 'yes' or (good(original) and not good(half)):
                    continue
            grouped[(rec, whale)].append((int(r['minute']), float(r['bearing'])))
        for (rec, whale), points in grouped.items():
            if len(points) < 4:
                continue
            bearing = [points[0][1]]
            for (_, prev), (_, current) in zip(points, points[1:]):
                delta = current - prev
                wrapped = (delta + 180) % 360 - 180
                if wrapped == -180 and delta > 0:
                    wrapped = 180
                bearing.append(bearing[-1] + wrapped)
            mean_t = sum(t for t, _ in points) / len(points)
            mean_b = sum(bearing) / len(bearing)
            denom = sum((t - mean_t) ** 2 for t, _ in points)
            slope = sum((t - mean_t) * (b - mean_b) for (t, _), b in zip(points, bearing)) / denom
            stamp = datetime.datetime.strptime(rec[:15], '%Y%m%dT%H%M%S') - datetime.datetime(2018, 1, 1)
            sorted_b = sorted(bearing)
            n = len(sorted_b)
            median = (sorted_b[(n - 1) // 2] + sorted_b[n // 2]) / 2
            tracks.append([recorder, rec, stamp.total_seconds() / 3600, stamp.days, median - north, slope, whale])
    tracks.sort(key=lambda x: x[2])
    return tracks


def check(version):
    tracks = [x[:6] for x in roster(version)]
    counts = collections.Counter(x[1] for x in tracks)
    unit = -1
    previous = None
    for x in tracks:
        if previous is None or x[3] - previous > 2:
            unit += 1
        x.extend((unit, 1 / math.sqrt(counts[x[1]])))
        previous = x[3]
    test_sum = test_abs = near_sum = near_abs = 0.0
    pairs = 0
    contributing = set()
    for i, a in enumerate(tracks):
        for b in tracks[i + 1:]:
            gap = abs(a[2] - b[2])
            test = a[0] != b[0] and gap > 24 * 30
            near = a[6] == b[6] and 0.05 < gap <= 1.6
            if not (test or near):
                continue
            value = math.cos(math.radians(a[4] - b[4])) * a[5] * b[5] * a[7] * b[7]
            if test:
                pairs += 1
                test_sum += value
                test_abs += abs(value)
                if value:
                    contributing.update((a[6], b[6]))
            if near:
                near_sum += value
                near_abs += abs(value)
    return len(tracks), pairs, len(contributing), test_sum / test_abs, near_sum / near_abs


if __name__ == '__main__':
    for version in VERSIONS:
        print(version, check(version))
