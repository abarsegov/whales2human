"""Independent DN-01 roster construction from the source tables."""

import csv
import gzip
import math
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path


def _number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def _angle(value):
    try:
        result = Decimal(value)
        return result if result.is_finite() else None
    except (ValueError, TypeError, ArithmeticError):
        return None


def _apart(a, b):
    if a is None or b is None:
        return False
    distance = abs(a - b) % Decimal(360)
    return min(distance, Decimal(360) - distance) >= Decimal(15)


def _mean(values):
    return sum(values) / len(values) if values else None


def reference(root, season):
    """Return matched pre-outcome target keys and their independent roster summaries."""
    if season not in ('2017-2018', '2019-2020'):
        raise ValueError('unsupported season')
    root = Path(root)
    edges = defaultdict(set)
    pair_file = 'season-pairs.csv' if season == '2017-2018' else 'heading-pairs.csv'
    with (root / 'adeon' / pair_file).open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            rec = row['recording'].removesuffix('.flac')
            a, b = int(row['whale_a']), int(row['whale_b'])
            edges[rec].add(frozenset((a, b)))

    tracks = defaultdict(list)
    by_key = {}
    recordings = {}
    with gzip.open(root / 'forecast' / (season + '.csv.gz'), 'rt', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            rec = row['recording']
            whale, minute = int(row['whale']), int(row['minute'])
            recorder, stamp = rec.rsplit('.', 1)
            info = (recorder, row['site'], datetime.strptime(stamp, '%Y%m%dT%H%M%SZ'))
            if rec in recordings and recordings[rec] != info:
                raise ValueError('inconsistent recording metadata')
            recordings[rec] = info
            item = (whale, _angle(row['bearing']), _number(row['range']),
                    _number(row['depth']), _number(row['rate']))
            key = (rec, whale, minute)
            if key in by_key:
                raise ValueError('duplicate track-minute')
            by_key[key] = item
            tracks[(rec, minute)].append(item)

    groups = defaultdict(list)
    for rec, (recorder, site, start) in recordings.items():
        groups[(recorder, site)].append((rec, start))

    def eligible(track):
        return track[1] is not None and track[2] is not None and 250 < track[2] <= 3500 and track[3] is not None

    def comparisons(rec, minute, bearing, direction):
        recorder, site, start = recordings[rec]
        means = []
        for other_rec, other_start in groups[(recorder, site)]:
            delta = (start - other_start).total_seconds() / 60 * direction
            if 20 <= delta <= 90:
                depths = [t[3] for t in tracks[(other_rec, minute)]
                          if eligible(t) and _apart(bearing, t[1])]
                if depths:
                    means.append(_mean(depths))
        return means

    result = {}
    for (rec, whale, minute), focal in by_key.items():
        if not eligible(focal) or focal[4] is None:
            continue
        current = [t[3] for t in tracks[(rec, minute)]
                   if t[0] != whale and eligible(t)
                   and frozenset((whale, t[0])) in edges[rec]
                   and _apart(focal[1], t[1])]
        if not current:
            continue
        earlier = comparisons(rec, minute, focal[1], 1)
        if not earlier:
            continue
        later = comparisons(rec, minute, focal[1], -1)
        future = []
        for offset in (2, 3):
            t = by_key.get((rec, whale, minute + offset))
            if t is not None and t[3] is not None:
                future.append(t[3])
        result[(rec, whale, minute)] = (len(current), _mean(current), len(earlier),
                                         _mean(earlier), len(later), _mean(later),
                                         focal[3], _mean(future), len(future))
    return result
