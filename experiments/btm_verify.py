import csv
import gzip
import itertools
import math
from pathlib import Path

SEASONS = {
    '2023': ('', 'aeon1-nec'), '2024': ('last-', 'aeon1-nec'),
    'georges2022': ('inner-', 'aeon2'), 'georges2023': ('sides-', 'aeon2-ecs'),
    'georges2024': ('inner-', 'aeon2-ecs'), 'jordan2023': ('inner-', 'aeon4-job'),
    'wilkinson2024': ('inner-', 'aeon5-wib'), 'basin2023': ('inner-', 'aeon3-geb'),
}


def rows(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f)


def angle(a, b):
    return abs((a - b + 180) % 360 - 180)


def peak(s):
    candidates = []
    for token in s.split():
        ms, prominence = map(float, token.split('/'))
        if 4.3 < ms < 9:
            candidates.append((ms, prominence))
    if not candidates or candidates[0][1] < 12:
        return None
    if len(candidates) > 1 and candidates[0][1] < 2 * candidates[1][1]:
        return None
    return round(candidates[0][0] * 1000)


def credit(values):
    if any(v is None for v in values):
        return None
    a, b, c, d = values
    own = (a-c)**2 + (b-d)**2
    swapped = (a-d)**2 + (b-c)**2
    return 1.0 if own < swapped else 0.0 if own > swapped else 0.5


def pace_gain(a, b, c, d):
    try:
        a, b, c, d = [math.log(float(x)) for x in (a, b, c, d)]
    except (TypeError, ValueError):
        return None
    if not all(math.isfinite(x) for x in (a, b, c, d)):
        return None
    return ((a-c)**2 + (b-d)**2 - (.8*a+.2*b-c)**2 - (.8*b+.2*a-d)**2) / 2


def bounds(changes, budget):
    """Extreme additive change from at most budget swaps."""
    ordered = sorted(changes)
    return sum(x for x in ordered[:budget] if x < 0), sum(x for x in ordered[-budget:] if x > 0) if budget else 0


def separated(x, y):
    common = sorted(t for t in x.keys() & y.keys() if angle(x[t], y[t]) > 25)
    times = set(common)
    return any(t + 30 in times and t + 60 in times for t in common)


def overlap(a, b):
    return min(float(a['to']), float(b['to'])) - max(float(a['from']), float(b['from'])) >= 1


def verify(root):
    root = Path(root)
    parts = {}
    for r in rows(root / 'turned' / 'parts.csv.gz'):
        if r['season'] in SEASONS and r['split'] == 'time' and r['part'] in ('0', '1'):
            key = (r['season'], r['recording'], int(r['whale']))
            parts.setdefault(key, {})[int(r['part'])] = r
    clicks = {(r['season'], r['recording'], int(r['whale'])): int(r['clicks'])
              for r in rows(root / 'turned' / 'gaps.csv') if r['season'] in SEASONS}
    result = {}
    for season, (prefix, station) in SEASONS.items():
        paces = {}
        for r in rows(root / 'aeon' / (prefix + 'pace.csv')):
            if r['station_day'][:-8] == station:
                paces[(r['recording'], int(r['whale']))] = r
        tracks = {}
        for r in rows(root / 'aeon' / (prefix + 'tracks.csv.gz')):
            if r['station_day'][:-8] == station and r['tilt'] == '0':
                key = (r['recording'], int(r['whale']))
                tracks.setdefault(key, {})[float(r['second'])] = float(r['bearing'])
        by_recording = {}
        for (s, rec, whale), p in parts.items():
            if s != season or set(p) != {0, 1} or clicks.get((s, rec, whale), 0) < 150:
                continue
            if (rec, whale) in paces and (rec, whale) in tracks:
                by_recording.setdefault(rec, []).append(whale)
        for rec, ids in by_recording.items():
            for a, b in itertools.combinations(sorted(set(ids)), 2):
                pa, pb = parts[(season, rec, a)], parts[(season, rec, b)]
                ra, rb = paces[(rec, a)], paces[(rec, b)]
                if angle(float(ra['bearing']), float(rb['bearing'])) <= 25:
                    continue
                if not separated(tracks[(rec, a)], tracks[(rec, b)]):
                    continue
                if not overlap(pa[0], pb[0]) or not overlap(pa[1], pb[1]):
                    continue
                if max(float(pa[0]['to']), float(pb[0]['to'])) >= min(float(pa[1]['from']), float(pb[1]['from'])):
                    continue
                score = credit([peak(pa[0]['peaks']), peak(pb[0]['peaks']), peak(pa[1]['peaks']), peak(pb[1]['peaks'])])
                raw = pace_gain(ra['early'], rb['early'], ra['late'], rb['late'])
                exchanged = pace_gain(ra['early'], rb['early'], rb['late'], ra['late'])
                result[(season, rec, a, b)] = (score, raw, exchanged)
                break
    return result


def selftest():
    assert credit([5000, 6000, 5100, 6100]) == 1
    assert credit([5000, 6000, 6100, 5100]) == 0
    assert credit([5000, 5000, 5100, 6100]) == .5
    assert credit([5000, None, 5100, 6100]) is None
    assert peak('5.0/12 6.0/6') == 5000
    assert peak('5.0/12 6.0/7') is None
    assert peak('4.3/99 9/99') is None
    assert separated({0: 0, 30: 0, 60: 0}, {0: 26, 30: 26, 60: 26})
    assert not separated({0: 0, 30: 0, 60: 0}, {0: 25, 30: 26, 60: 26})
    for n in range(6):
        for changes in itertools.product((-2, -1, 0, 1, 2), repeat=n):
            for k in range(n + 1):
                sums = [sum(changes[i] for i in subset) for j in range(k + 1) for subset in itertools.combinations(range(n), j)]
                assert bounds(changes, k) == (min(sums), max(sums))
    print('btm_verify: synthetic tests passed')


if __name__ == '__main__':
    selftest()
